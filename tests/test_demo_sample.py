import pytest
from unittest.mock import patch
from streamlit.testing.v1 import AppTest

def test_demo_sample_flow():
    # Patch utils.summarizer.get_llm to raise an error if called, to prove no API call happens
    with patch("utils.summarizer.get_llm", side_effect=AssertionError("get_llm should not be called")):
        at = AppTest.from_file("app.py", default_timeout=10)
        at.run()

        # 1. Click the "Try the sample (no API key needed)" button
        sample_btn = [b for b in at.button if b.label == "Try the sample (no API key needed)"][0]
        sample_btn.click().run()

        # Assert show_demo is set to True
        assert at.session_state["show_demo"] is True

        # Assert summary text (st.markdown) is visible
        markdown_texts = [m.value for m in at.markdown]
        assert any("Core Principles of Explainable AI" in txt for txt in markdown_texts)

        # Assert key terms dataframe (st.dataframe) is visible
        assert len(at.dataframe) > 0
        df_data = at.dataframe[0].value
        assert "Term" in df_data.columns
        assert "Frequency" in df_data.columns

        # Assert quiz is NOT shown
        assert "quiz" not in at.session_state or at.session_state["quiz"] is None

        # 2. Click "Close sample" button
        close_btn = [b for b in at.button if b.label == "Close sample"][0]
        close_btn.click().run()

        # Assert show_demo is False and main info message is visible again
        assert at.session_state["show_demo"] is False
        assert len(at.info) > 0
        assert "Please upload a PDF file" in at.info[0].value
