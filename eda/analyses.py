"""The analyses. Each returns a Section with text, an optional table and an optional chart."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure

from eda.plan import CategoryCounts, Correlation, GroupComparison, Histogram, Outliers, numeric_columns

BLUE, RED, INK, MUTED, GRID = "#257de0", "#ec4647", "#191919", "#666666", "#e6e6e6"
DIVERGING = LinearSegmentedColormap.from_list("diverging", [RED, "#f2f2f2", BLUE])
TOP_CATEGORIES = 10


@dataclass
class Section:
    title: str
    text: str = ""
    table: pd.DataFrame | None = None
    chart: Figure | None = None


def new_chart(title, height=3.6):
    figure = Figure(figsize=(7, height), layout="constrained")
    axes = figure.add_subplot()
    axes.set_title(title, loc="left", fontsize=11, color=INK)
    axes.tick_params(colors=MUTED, labelsize=9, length=0)
    axes.spines[:].set_visible(False)
    axes.set_axisbelow(True)
    return figure, axes


def bars(title, labels, values, formatter):
    """A horizontal bar for each label, with its value at the end."""
    figure, axes = new_chart(title, height=1.1 + 0.32 * len(labels))
    drawn = axes.barh([str(label)[:40] for label in labels], values, color=BLUE, height=0.65)
    axes.bar_label(drawn, labels=[formatter(value) for value in values], padding=4, fontsize=9, color=INK)
    axes.invert_yaxis()
    axes.set_xticks([])
    axes.margins(x=0.12)
    return figure


def overview(data):
    table = pd.DataFrame(
        {
            "column": data.columns,
            "type": [str(kind) for kind in data.dtypes],
            "different values": [data[name].nunique() for name in data.columns],
        }
    )
    copies = int(data.duplicated().sum())
    text = f"{len(data):,} rows and {data.shape[1]} columns. "
    text += f"{copies:,} rows repeat an earlier row." if copies else "No repeated rows."
    return Section("Overview", text, table)


def number_summary(data):
    numbers = data[numeric_columns(data)]
    if numbers.empty:
        return Section("Numbers", "There are no numeric columns that vary.")
    table = numbers.describe().T[["count", "mean", "std", "min", "50%", "max"]]
    table = table.rename(columns={"50%": "median"}).rename_axis("column").reset_index()
    return Section("Numbers", "", table)


def missing_values(data):
    """Measured on the data as loaded. No rows are dropped."""
    share = data.isna().mean().mul(100)
    share = share[share > 0].sort_values(ascending=False)
    if share.empty:
        return Section("Missing values", "No values are missing.")
    incomplete = data.isna().any(axis=1).mean() * 100
    text = (
        f"{len(share)} of {data.shape[1]} columns have gaps, and {incomplete:.1f}% of rows have at least one."
    )
    table = pd.DataFrame(
        {
            "column": share.index,
            "missing": data.isna().sum()[share.index].to_numpy(),
            "percent": share.to_numpy(),
        }
    )
    return Section("Missing values", text, table)


def correlation(data, step):
    matrix = data[numeric_columns(data)].corr()
    pairs = matrix.where(np.triu(np.ones(matrix.shape, dtype=bool), k=1)).stack().dropna()
    if pairs.empty:
        return Section("Correlation", "No two columns have enough rows in common.")
    first, second = pairs.abs().idxmax()
    text = (
        f"The strongest linear relationship is between {first} and {second} "
        f"(Pearson r = {pairs[first, second]:.2f}). Correlation does not show cause."
    )
    names = [str(name)[:24] for name in matrix.columns]
    figure, axes = new_chart("Pearson correlation", height=1.8 + 0.42 * len(names))
    image = axes.imshow(matrix, cmap=DIVERGING, vmin=-1, vmax=1, aspect="auto")
    axes.set_xticks(range(len(names)), names, rotation=35, ha="right")
    axes.set_yticks(range(len(names)), names)
    if len(names) <= 10:
        for row, column in np.ndindex(matrix.shape):
            value = matrix.iat[row, column]
            color = "white" if abs(value) > 0.75 else INK
            axes.text(column, row, f"{value:.2f}", ha="center", va="center", fontsize=9, color=color)
    figure.colorbar(image, ax=axes, shrink=0.8).outline.set_visible(False)
    return Section("Correlation", text, chart=figure)


def outliers(data, step):
    rows = []
    for name in numeric_columns(data):
        values = data[name].dropna()
        low, high = values.quantile([0.25, 0.75])
        reach = 1.5 * (high - low)
        outside = int(((values < low - reach) | (values > high + reach)).sum())
        rows.append((name, low - reach, high + reach, outside, outside / len(values) * 100))
    table = pd.DataFrame(rows, columns=["column", "lower limit", "upper limit", "outside", "percent"])
    text = (
        "Values more than 1.5 times the interquartile range beyond the middle half of the column. "
        "They are unusual, not necessarily wrong."
    )
    return Section("Outliers", text, table.sort_values("percent", ascending=False))


def histogram(data, step):
    values = data[step.column].dropna()
    figure, axes = new_chart(f"Distribution of {step.column}")
    axes.hist(
        values, bins=min(30, max(5, int(len(values) ** 0.5))), color=BLUE, edgecolor="white", linewidth=1
    )
    axes.grid(axis="y", color=GRID)
    axes.set_xlabel(step.column, color=MUTED, fontsize=9)
    axes.set_ylabel("rows", color=MUTED, fontsize=9)
    text = f"Median {values.median():,.4g}. The middle half lies between {values.quantile(0.25):,.4g} "
    text += f"and {values.quantile(0.75):,.4g}."
    return Section(f"Distribution of {step.column}", text, chart=figure)


def category_counts(data, step):
    counts = data[step.column].value_counts()
    top = counts.head(TOP_CATEGORIES)
    text = f"{len(counts):,} different values."
    if len(counts) > len(top):
        text += f" The chart shows the {len(top)} most common."
    chart = None if top.empty else bars(f"Rows by {step.column}", top.index, top.to_numpy(), "{:,.0f}".format)
    return Section(f"Counts of {step.column}", text, chart=chart)


def group_comparison(data, step):
    groups = data.groupby(step.by)[step.column].agg(["count", "median", "mean", "std"])
    groups = groups[groups["count"] > 0].sort_values("median", ascending=False)
    chart = bars(f"Median {step.column} by {step.by}", groups.index, groups["median"], "{:,.4g}".format)
    title = f"{step.column} by {step.by}"
    return Section(title, "", groups.rename(columns={"count": "rows"}).reset_index(), chart)


RUN = {
    Correlation: correlation,
    Outliers: outliers,
    Histogram: histogram,
    CategoryCounts: category_counts,
    GroupComparison: group_comparison,
}


def run(step, data):
    return RUN[type(step)](data, step)
