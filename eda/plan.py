"""The analyses a plan can contain. A model can only choose from these, never supply code."""

from typing import Annotated, Literal

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

MAX_STEPS = 12
MAX_GROUPS = 12


class Step(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: str = Field(default="", max_length=300)


class Correlation(Step):
    analysis: Literal["correlation"]


class Outliers(Step):
    analysis: Literal["outliers"]


class Histogram(Step):
    analysis: Literal["histogram"]
    column: str


class CategoryCounts(Step):
    analysis: Literal["category_counts"]
    column: str


class GroupComparison(Step):
    analysis: Literal["group_comparison"]
    column: str
    by: str


AnyStep = Annotated[
    Correlation | Outliers | Histogram | CategoryCounts | GroupComparison, Field(discriminator="analysis")
]


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    steps: list[AnyStep] = Field(min_length=1, max_length=MAX_STEPS)


def numeric_columns(data):
    """Columns with numbers that vary."""
    numbers = data.select_dtypes("number")
    return [name for name in numbers.columns if numbers[name].nunique() > 1]


def group_columns(data):
    """Columns that split the rows into a few groups."""
    return [
        name
        for name in data.columns
        if not pd.api.types.is_float_dtype(data[name]) and 2 <= data[name].nunique() <= MAX_GROUPS
    ]


def problem_with(step, data):
    """Why a step cannot run on this data, or None."""
    numbers = numeric_columns(data)
    if isinstance(step, Correlation) and len(numbers) < 2:
        return "it needs two numeric columns"
    if isinstance(step, Outliers) and not numbers:
        return "it needs a numeric column"
    if isinstance(step, Histogram | GroupComparison) and step.column not in numbers:
        return f"{step.column!r} is not a numeric column that varies"
    if isinstance(step, CategoryCounts) and step.column not in data.columns:
        return f"there is no column {step.column!r}"
    if isinstance(step, GroupComparison) and (step.by not in group_columns(data) or step.by == step.column):
        return f"{step.by!r} does not split the rows into 2 to {MAX_GROUPS} groups"
    return None


def default_plan(data):
    """A plan that works without a model."""
    numbers = numeric_columns(data)
    groups = [name for name in group_columns(data) if name not in numbers]
    steps = []
    if len(numbers) >= 2:
        steps.append(Correlation(analysis="correlation"))
    if numbers:
        steps.append(Outliers(analysis="outliers"))
    steps += [Histogram(analysis="histogram", column=name) for name in numbers[:4]]
    steps += [CategoryCounts(analysis="category_counts", column=name) for name in groups[:3]]
    if groups:
        steps += [
            GroupComparison(analysis="group_comparison", column=name, by=groups[0]) for name in numbers[:3]
        ]
    return steps
