#!/usr/bin/env python3
# MIT License
# 
# Copyright (c) 2026 EB1A Starter contributors
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
# associated documentation files (the "Software"), to deal in the Software without restriction, including
# without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the
# following conditions:
# 
# The above copyright notice and this permission notice shall be included in all copies or substantial
# portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
# LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
# EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
# IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
# USE OR OTHER DEALINGS IN THE SOFTWARE.


import argparse
import re
import io
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt


INLINE_RE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*|\[[^\]]+\]\([^)]+\))")


def iter_inline_segments(text: str):
    last = 0
    for match in INLINE_RE.finditer(text):
        if match.start() > last:
            yield "text", text[last:match.start()]
        token = match.group(0)
        if token.startswith("**") and token.endswith("**"):
            yield "bold", token[2:-2]
        elif token.startswith("`") and token.endswith("`"):
            yield "code", token[1:-1]
        elif token.startswith("*") and token.endswith("*"):
            yield "italic", token[1:-1]
        elif token.startswith("[") and "](" in token and token.endswith(")"):
            label, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", token).groups()
            yield "link", (label, url)
        last = match.end()
    if last < len(text):
        yield "text", text[last:]


def add_formatted_runs(paragraph, text: str):
    for kind, value in iter_inline_segments(text):
        if kind == "text":
            paragraph.add_run(value)
        elif kind == "bold":
            run = paragraph.add_run(value)
            run.bold = True
        elif kind == "italic":
            run = paragraph.add_run(value)
            run.italic = True
        elif kind == "code":
            run = paragraph.add_run(value)
            run.font.name = "Menlo"
            run.font.size = Pt(9)
        elif kind == "link":
            label, url = value
            run = paragraph.add_run(f"{label} ({url})")
            run.underline = True


def is_table_separator(line: str) -> bool:
    if "|" not in line:
        return False
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)


def table_cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def normalize_row(values: list[str], column_count: int) -> list[str]:
    if len(values) == column_count:
        return values
    if len(values) < column_count:
        return values + [""] * (column_count - len(values))
    head = values[: column_count - 1]
    tail = " | ".join(values[column_count - 1 :])
    return head + [tail]


def set_default_styles(document: Document):
    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    for name, size in [("Heading 1", 18), ("Heading 2", 14), ("Heading 3", 12)]:
        style = document.styles[name]
        style.font.name = "Arial"
        style.font.size = Pt(size)


def render_table(document: Document, lines: list[str], index: int) -> int:
    header = table_cells(lines[index])
    column_count = len(header)
    rows = []
    current = index + 2
    while current < len(lines):
        line = lines[current].strip()
        if not line or "|" not in line:
            break
        rows.append(normalize_row(table_cells(line), column_count))
        current += 1

    table = document.add_table(rows=1, cols=column_count)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    for col, value in enumerate(normalize_row(header, column_count)):
        cell_p = table.rows[0].cells[col].paragraphs[0]
        run = cell_p.add_run(value)
        run.bold = True

    for row_values in rows:
        row = table.add_row().cells
        for col, value in enumerate(row_values):
            add_formatted_runs(row[col].paragraphs[0], value)

    document.add_paragraph("")
    return current


def render_list(document: Document, lines: list[str], index: int, ordered: bool) -> int:
    pattern = re.compile(r"(\d+)\.\s+(.*)") if ordered else re.compile(r"[-*]\s+(.*)")
    current = index
    while current < len(lines):
        match = pattern.match(lines[current].strip())
        if not match:
            break
        if ordered:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.left_indent = Inches(0.25)
            paragraph.paragraph_format.first_line_indent = Inches(-0.25)
            paragraph.add_run(f"{match.group(1)}. ")
            add_formatted_runs(paragraph, match.group(2))
        else:
            paragraph = document.add_paragraph(style="List Bullet")
            add_formatted_runs(paragraph, match.group(1))
        current += 1
    return current


def convert(source: Path, output: Path):
    lines = source.read_text(encoding="utf-8").splitlines()
    document = Document()
    set_default_styles(document)
    section = document.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    i = 0
    while i < len(lines):
        stripped = lines[i].strip()

        if not stripped:
            i += 1
            continue

        if i + 1 < len(lines) and "|" in lines[i] and is_table_separator(lines[i + 1]):
            i = render_table(document, lines, i)
            continue

        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            level = min(len(heading.group(1)), 3)
            paragraph = document.add_paragraph(style=f"Heading {level}")
            add_formatted_runs(paragraph, heading.group(2))
            i += 1
            continue

        if re.match(r"^\d+\.\s+", stripped):
            i = render_list(document, lines, i, ordered=True)
            continue

        if re.match(r"^[-*]\s+", stripped):
            i = render_list(document, lines, i, ordered=False)
            continue

        if stripped.startswith(">"):
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip()[1:].strip())
                i += 1
            paragraph = document.add_paragraph(style="Intense Quote")
            add_formatted_runs(paragraph, " ".join(quote_lines))
            continue

        paragraph_lines = [stripped]
        i += 1
        while i < len(lines):
            next_line = lines[i].strip()
            if not next_line:
                break
            if re.match(r"^(#{1,6})\s+", next_line):
                break
            if re.match(r"^\d+\.\s+", next_line):
                break
            if re.match(r"^[-*]\s+", next_line):
                break
            if next_line.startswith(">"):
                break
            if i + 1 < len(lines) and "|" in lines[i] and is_table_separator(lines[i + 1]):
                break
            paragraph_lines.append(next_line)
            i += 1
        paragraph = document.add_paragraph()
        add_formatted_runs(paragraph, " ".join(paragraph_lines))

    output.parent.mkdir(parents=True, exist_ok=True)
    content = io.BytesIO()
    document.save(content)
    with output.open("xb") as target:
        target.write(content.getvalue())


def main():
    parser = argparse.ArgumentParser(description="Convert a Markdown file to DOCX.")
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()

    source = args.source.resolve()
    output = args.output.absolute() if args.output else source.with_suffix(".docx")
    if output.suffix.lower() != ".docx" or output.exists() or output.is_symlink():
        parser.error("Choose a new .docx destination. Existing versions are preserved.")
    convert(source, output)
    print(output)


if __name__ == "__main__":
    main()
