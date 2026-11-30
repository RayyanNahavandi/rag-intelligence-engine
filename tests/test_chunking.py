import pytest

from rag_engine.chunking import chunk_words


def test_chunk_words_preserves_page_number_and_overlap():
    text = "one two three four five six seven eight nine"
    chunks = chunk_words(
        text,
        page_number=4,
        chunk_size_words=4,
        overlap_words=1,
    )

    assert [chunk.text for chunk in chunks] == [
        "one two three four",
        "four five six seven",
        "seven eight nine",
    ]
    assert all(chunk.page_number == 4 for chunk in chunks)


def test_chunk_words_returns_empty_for_blank_text():
    assert chunk_words(
        "   ",
        page_number=None,
        chunk_size_words=100,
        overlap_words=10,
    ) == []


@pytest.mark.parametrize(
    ("size", "overlap"),
    [(0, 0), (5, -1), (5, 5)],
)
def test_chunk_words_rejects_invalid_window(size, overlap):
    with pytest.raises(ValueError):
        chunk_words(
            "some words",
            page_number=None,
            chunk_size_words=size,
            overlap_words=overlap,
        )
