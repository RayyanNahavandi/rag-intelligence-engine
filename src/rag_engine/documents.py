# ruff: noqa: I001
from io import BytesIO
from pathlib import PurePath

from docx import Document as WordDocument
from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


def extract_pages(filename: str, content: bytes) -> list[tuple[int | None, str]]:
    extension = PurePath(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        allowed = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Unsupported file type. Supported extensions: {allowed}")

    if extension == ".pdf":
        reader = PdfReader(BytesIO(content))
        return [(index + 1, page.extract_text() or "") for index, page in enumerate(reader.pages)]

    if extension == ".docx":
        document = WordDocument(BytesIO(content))
        paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs]
        text = "\n".join(value for value in paragraphs if value)
        return [(None, text)]

    return [(None, content.decode("utf-8-sig"))]
