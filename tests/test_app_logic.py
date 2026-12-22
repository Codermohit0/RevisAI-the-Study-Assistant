import pytest
from unittest.mock import MagicMock, patch
from streamlit.testing.v1 import AppTest
from utils.summarizer import summarize_full_text

@pytest.fixture
def mock_pipeline_success():
    return {
        "success": True,
        "file_name": "test_document.pdf",
        "page_count": 5,
        "total_characters": 1000,
        "total_chunks": 2,
        "chunks": ["Chunk 1 text content.", "Chunk 2 text content."],
        "pages": [{"page": 1, "text": "Page 1 text"}, {"page": 2, "text": "Page 2 text"}]
    }

@pytest.fixture
def mock_pipeline_over_page_limit():
    return {
        "success": True,
        "file_name": "large_document.pdf",
        "page_count": 25,
        "total_characters": 50000,
        "total_chunks": 10,
        "chunks": ["Chunk text"] * 10,
        "pages": [{"page": i, "text": f"Page {i}"} for i in range(1, 26)]
    }


def test_quiz_with_no_summary_shows_warning(mock_pipeline_success):
    """Test that clicking 'Generate Quiz' without a summary shows warning and makes no quiz call."""
    with patch("utils.pipeline.process_pdf_to_chunks", return_value=mock_pipeline_success), \
         patch("utils.quiz_generator.generate_quiz") as mock_quiz:

        at = AppTest.from_file("app.py", default_timeout=10)
        at.run()

        # Simulate uploading a PDF file
        at.file_uploader[0].upload("test.pdf", b"%PDF-1.4 fake pdf content")
        at.run()

        # Find 'Generate Quiz' button by label
        quiz_button = [b for b in at.button if b.label == "Generate Quiz"][0]
        quiz_button.click().run()

        # Verify warning is shown
        assert len(at.warning) > 0
        assert "Generate the summary first" in at.warning[0].value
        # Verify generate_quiz was NOT called
        mock_quiz.assert_not_called()


def test_summary_remains_visible_on_rerun(mock_pipeline_success):
    """Test that summary stored in session state stays visible when another button is clicked."""
    with patch("utils.pipeline.process_pdf_to_chunks", return_value=mock_pipeline_success), \
         patch("utils.summarizer.summarize_full_text", return_value={"summary": "Fake Summary Result", "error": None, "chunk_errors": None}), \
         patch("utils.term_extractor.extract_key_terms", return_value=["Term1", "Term2"]):

        at = AppTest.from_file("app.py", default_timeout=10)
        at.run()

        # Upload file
        at.file_uploader[0].upload("test.pdf", b"%PDF-1.4 fake pdf content")
        at.run()

        # Click Generate Summary button
        summary_button = [b for b in at.button if b.label == "Generate Summary"][0]
        summary_button.click().run()

        # Verify summary is present in markdown output
        markdown_texts = [m.value for m in at.markdown]
        assert any("Fake Summary Result" in txt for txt in markdown_texts)

        # Click Extract Key Terms button
        key_terms_button = [b for b in at.button if b.label == "Extract Key Terms"][0]
        key_terms_button.click().run()

        # Verify summary STILL exists in markdown output after the rerun
        markdown_texts = [m.value for m in at.markdown]
        assert any("Fake Summary Result" in txt for txt in markdown_texts)


def test_pdf_over_max_pages_stops_with_error(mock_pipeline_over_page_limit):
    """Test that uploading a PDF exceeding MAX_PAGES displays error and halts."""
    with patch("utils.pipeline.process_pdf_to_chunks", return_value=mock_pipeline_over_page_limit):
        at = AppTest.from_file("app.py", default_timeout=10)
        at.run()

        # Upload file over 20 pages
        at.file_uploader[0].upload("large.pdf", b"%PDF-1.4 fake pdf content")
        at.run()

        # Verify error message names page count (25) and MAX_PAGES (20)
        assert len(at.error) > 0
        error_msg = at.error[0].value
        assert "25" in error_msg
        assert "20" in error_msg


def test_summarizer_rate_limit_handling():
    """Test that 429 rate limit error stops chunk loop immediately in summarizer."""
    mock_llm = MagicMock()
    # Chunk 1 succeeds, Chunk 2 raises rate limit 429 error
    with patch("utils.summarizer.get_llm", return_value=mock_llm), \
         patch("utils.summarizer.summarize_chunk") as mock_summarize_chunk, \
         patch("time.sleep"):

        mock_summarize_chunk.side_effect = [
            {"summary": "Summary 1", "error": None},
            {"summary": "", "error": "LLM error: 429 Client Error: Rate limit reached"}
        ]

        chunks = ["Chunk 1", "Chunk 2", "Chunk 3"]
        result = summarize_full_text(chunks)

        # Should return error stating daily/minute limit reached
        assert "limit" in result["error"].lower()
        # Should have stopped after chunk 2 (so summarize_chunk was called only 2 times, not 3)
        assert mock_summarize_chunk.call_count == 2


def test_summarizer_progress_callback():
    """Test that progress_callback is called with (done, total)."""
    mock_llm = MagicMock()
    callback_mock = MagicMock()

    with patch("utils.summarizer.get_llm", return_value=mock_llm), \
         patch("utils.summarizer.summarize_chunk", return_value={"summary": "Fake Summary", "error": None}), \
         patch("time.sleep"):

        chunks = ["Chunk 1", "Chunk 2"]
        summarize_full_text(chunks, progress_callback=callback_mock)

        # Progress callback should be called twice: (1, 2) and (2, 2)
        assert callback_mock.call_count == 2
        callback_mock.assert_any_call(1, 2)
        callback_mock.assert_any_call(2, 2)
