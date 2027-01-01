"""Write the report as Markdown, with charts next to it."""

import re

import pandas as pd


def escape(value):
    """Text that cannot break a table or be read as HTML."""
    text = re.sub(r"\s+", " ", str(value)).replace("&", "&amp;").replace("<", "&lt;")
    return text.replace("|", "\\|").strip()


def cell(value):
    if isinstance(value, float):
        return "" if pd.isna(value) else f"{value:,.4g}"
    return escape(value)


def markdown_table(table):
    lines = [" | ".join(escape(name) for name in table.columns), " | ".join("---" for _ in table.columns)]
    lines += [" | ".join(cell(value) for value in row) for row in table.itertuples(index=False)]
    return "\n".join(f"| {line} |" for line in lines)


def write_report(folder, name, sections, notes):
    folder.mkdir(parents=True, exist_ok=True)
    parts = [f"# Report on {escape(name)}", *(escape(note) for note in notes)]
    for number, (section, reason) in enumerate(sections, start=1):
        parts.append(f"## {escape(section.title)}")
        if reason:
            parts.append(f"Why it was chosen: {escape(reason)}")
        if section.text:
            parts.append(escape(section.text))
        if section.chart is not None:
            slug = re.sub(r"[^a-z0-9]+", "-", section.title.lower()).strip("-")[:50]
            file = f"{number:02}-{slug or 'chart'}.png"
            section.chart.savefig(folder / file, dpi=130)
            parts.append(f"![{escape(section.title)}]({file})")
        if section.table is not None:
            parts.append(markdown_table(section.table))
    path = folder / "report.md"
    path.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    return path
