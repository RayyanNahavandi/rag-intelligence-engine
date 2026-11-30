import pytest

from rag_engine.documents import extract_pages


def test_text_file_preserves_contents():
    pages = extract_pages("notes.txt", b"first line\nsecond line")
    assert pages == [(None, "first line\nsecond line")]


def test_markdown_file_is_supported():
    pages = extract_pages("guide.md", b"# Heading\n\nSome guidance.")
    assert pages == [(None, "# Heading\n\nSome guidance.")]


def test_unsupported_extension_is_rejected():
    with pytest.raises(ValueError, match="Unsupported file type"):
        extract_pages("payload.bin", b"not a document")
