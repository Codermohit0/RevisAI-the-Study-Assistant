import pytest
from unittest.mock import MagicMock
from utils.summarizer import summarize_full_text, summarize_chunk

def test_empty_chunk_list():
    res = summarize_full_text([], length="medium")
    # If chunks list is empty, joining gives "", consolidation might still run or fail depending on LLM mock.
    # Let's mock llm so it doesn't make real API calls.
    assert isinstance(res, dict)
    assert "combined_chars" in res
    assert "consolidation_ok" in res
    assert "num_errors" in res

def test_summarize_full_text_mocked(monkeypatch):
    mock_llm = MagicMock()
    mock_llm.invoke.return_value.content = "Mocked summary"
    monkeypatch.setattr("utils.summarizer.llm", mock_llm)

    # 1. Empty chunk list
    res = summarize_full_text([], length="medium")
    assert res["num_errors"] == 0

    # 2. One failing chunk (simulate chunk failure or exception in summarize_chunk)
    # Let's mock summarize_chunk or llm behavior per call if needed, or raise exception on invoke
    def side_effect(prompt):
        if "FAIL" in prompt:
            raise Exception("Rate limit or API error")
        res_mock = MagicMock()
        res_mock.content = "Summary content"
        return res_mock

    mock_llm.invoke.side_effect = side_effect

    # One failing chunk
    chunks = ["Normal chunk", "FAIL chunk"]
    # Wait, "FAIL" in chunk text? Let's check how summarize_chunk uses chunk
    # prompt = f"Summarize the following text in {instruction} for student revision:\n\n{chunk}"
    # So if chunk is "FAIL", prompt contains "FAIL".
    res = summarize_full_text(["Normal chunk", "FAIL"], length="medium")
    assert res["num_errors"] >= 1

    # 3. All chunks failing
    res_all_fail = summarize_full_text(["FAIL1", "FAIL2"], length="medium")
    assert res_all_fail["num_errors"] >= 2

    # 4. Whitespace-only chunk
    res_ws = summarize_full_text(["   ", "\t\n  "], length="medium")
    assert isinstance(res_ws, dict)
