from io import BytesIO
from pathlib import Path

import pdfplumber
from docx import Document


def extract_text(file_bytes: bytes, filename: str) -> str:
    """Extract readable text from a PDF or DOCX file."""
    extension = Path(filename).suffix.lower()

    try:
        if extension == ".pdf":
            with pdfplumber.open(BytesIO(file_bytes)) as pdf:
                return "\n".join(page.extract_text() or "" for page in pdf.pages)

        if extension == ".docx":
            document = Document(BytesIO(file_bytes))
            paragraphs = [p.text for p in document.paragraphs]
            for table in document.tables:
                for row in table.rows:
                    paragraphs.append(" ".join(cell.text for cell in row.cells))
            return "\n".join(paragraphs)

    except Exception as exc:
        raise ValueError("The file could not be read. Please check that it is a valid PDF or DOCX.") from exc

    raise ValueError("Unsupported file type. Please upload a PDF or DOCX file.")
