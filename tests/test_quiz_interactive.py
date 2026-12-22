import pytest
from unittest.mock import MagicMock, patch
from streamlit.testing.v1 import AppTest

FAKE_QUIZ = """
Q1: What is Python?
A) A snake
B) A programming language
C) A car
D) A food
Correct: B

Q2: What is 2+2?
A) 3
B) 4
C) 5
D) 6
Correct: B
"""

@pytest.fixture
def mock_pipeline_success():
    return {
        "success": True,
        "file_name": "test.pdf",
        "page_count": 1,
        "total_chunks": 1,
        "chunks": ["Some text"],
        "pages": [{"page": 1, "text": "Some text"}]
    }

def test_interactive_quiz_flow(mock_pipeline_success):
    with patch("utils.pipeline.process_pdf_to_chunks", return_value=mock_pipeline_success), \
         patch("utils.quiz_generator.generate_quiz", return_value=FAKE_QUIZ):

        at = AppTest.from_file("app.py", default_timeout=15)
        at.run()

        at.file_uploader[0].upload("test.pdf", b"%PDF-1.4 content")
        at.run()

        at.session_state.summary = "Fake summary"
        at.run()

        # Click Generate Quiz
        quiz_btn = [b for b in at.button if b.label == "Generate Quiz"][0]
        quiz_btn.click().run()

        # Set values
        at.radio[0].set_value("B) A programming language").run()
        at.radio[1].set_value("A) 3").run()

        # Click Check Answers
        check_btn = [b for b in at.button if b.label == "Check Answers"][0]
        check_btn.click().run()

        quiz_success = [s for s in at.success if "Correct!" in s.value]
        assert len(quiz_success) == 1

        quiz_errors = [e for e in at.error if "Wrong" in e.value]
        assert len(quiz_errors) == 1

        score_info = [i for i in at.info if "Your Score: 1/2" in i.value]
        assert len(score_info) == 1

def test_interactive_quiz_unanswered(mock_pipeline_success):
    with patch("utils.pipeline.process_pdf_to_chunks", return_value=mock_pipeline_success), \
         patch("utils.quiz_generator.generate_quiz", return_value=FAKE_QUIZ):

        at = AppTest.from_file("app.py", default_timeout=15)
        at.run()

        at.file_uploader[0].upload("test.pdf", b"%PDF-1.4 content")
        at.run()

        at.session_state.summary = "Fake summary"
        at.run()

        quiz_btn = [b for b in at.button if b.label == "Generate Quiz"][0]
        quiz_btn.click().run()

        # After click, AppTest needs a run() to process the state change and render the quiz widget tree
        at.run()

        check_btn = [b for b in at.button if b.label == "Check Answers"][0]
        check_btn.click().run()

        warnings = [w for w in at.warning if "Not answered" in w.value]
        assert len(warnings) == 2
        assert any("Your Score: 0/2" in i.value for i in at.info)

def test_quiz_parsing_strips_q_prefix():
    from utils.quiz_generator import parse_quiz
    raw = "Q1: Question text\nA) Opt1\nB) Opt2\nCorrect: A"
    parsed = parse_quiz(raw)
    assert parsed[0]['question'] == "Question text"

    raw2 = "Q5. Another question\nA) Opt1\nB) Opt2\nCorrect: B"
    parsed2 = parse_quiz(raw2)
    assert parsed2[0]['question'] == "Another question"
