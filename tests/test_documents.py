from io import BytesIO

import pytest
from docx import Document as WordDocument

from rag_engine.documents import extract_pages


def test_text_files_decode_utf8_and_remove_bom():
    pages = extract_pages("notes.txt", b"\xef\xbb\xbfFirst line\nSecond line")
    assert pages == [(None, "First line\nSecond line")]


def test_docx_extraction_keeps_paragraph_text():
    document = WordDocument()
    document.add_paragraph("System design notes")
    document.add_paragraph("The service uses a retrieval layer.")

    buffer = BytesIO()
    document.save(buffer)

    pages = extract_pages("notes.docx", buffer.getvalue())
    assert pages == [(None, "System design notes\nThe service uses a retrieval layer.")]


def test_unsupported_extensions_are_rejected():
    with pytest.raises(ValueError, match="Unsupported file type"):
        extract_pages("notes.exe", b"not a supported document")
