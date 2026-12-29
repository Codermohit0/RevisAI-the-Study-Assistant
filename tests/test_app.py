import streamlit.testing.v1 as st
from unittest.mock import patch

def test_demo_mode():
    at = st.AppTest.from_file("app.py").run()

    # Click "Try the sample"
    # Assuming it is the first button in the app
    at.button[0].click().run()

    # Check if demo content is visible
    assert at.session_state.show_demo == True

    # Check that we see the summary (st.markdown) and dataframe
    assert len(at.markdown) > 0
    assert len(at.dataframe) > 0

    # Check if close button works
    at.button(key="Close sample").click().run()
    assert at.session_state.show_demo == False

@patch("utils.summarizer.get_llm")
def test_no_api_calls(mock_get_llm):
    # This proves no API call by ensuring mock_get_llm is never called
    # while running the demo mode.
    at = st.AppTest.from_file("app.py").run()
    at.button[0].click().run()

    mock_get_llm.assert_not_called()

if __name__ == "__main__":
    test_demo_mode()
    print("Test passed: Demo mode shows content and closes.")
    test_no_api_calls()
    print("Test passed: No API call attempted in demo mode.")
