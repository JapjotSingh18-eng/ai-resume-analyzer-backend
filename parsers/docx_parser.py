"""Utilities for extracting plain text from DOCX files."""

from pathlib import Path

from docx import Document


def read_docx(file_path: Path) -> str:
    """Return the non-empty paragraph and table text from a DOCX file."""
    document = Document(str(file_path))
    lines: list[str] = []

    for paragraph in document.paragraphs:
        value = paragraph.text.strip()
        if value:
            lines.append(value)

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                value = cell.text.strip()
                if value:
                    lines.append(value)

    return "\n".join(lines)