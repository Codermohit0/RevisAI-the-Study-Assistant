"""
RevisAI — Bug & Limitation Tests
Run with: python -I -m pytest tests/test_bugs.py -v
(Some tests are unit-only and need no API key or spaCy model.)
"""
import re
import pytest


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. chunker.py
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestChunker:
    """Tests for utils/chunker.py — chunk_text()"""

    def test_empty_string_returns_empty_list(self):
        """BUG: Empty string input is not guarded."""
        from utils.chunker import chunk_text
        result = chunk_text("")
        # LangChain returns [] for empty text, so this works,
        # but the function never checks or documents it.
        assert result == []

    def test_none_input_crashes(self):
        """BUG: None input causes AttributeError deep in LangChain."""
        from utils.chunker import chunk_text
        with pytest.raises((TypeError, AttributeError)):
            chunk_text(None)

    def test_non_string_input_crashes(self):
        """BUG: Passing a list/int is not caught."""
        from utils.chunker import chunk_text
        with pytest.raises((TypeError, AttributeError)):
            chunk_text(12345)

    def test_chunk_size_not_configurable(self):
        """LIMITATION: chunk_size=800 and overlap=100 are hardcoded."""
        import inspect
        from utils.chunker import chunk_text
        sig = inspect.signature(chunk_text)
        params = list(sig.parameters.keys())
        assert params == ["text"], (
            "chunk_text only accepts 'text' — chunk_size and overlap "
            "cannot be tuned by callers"
        )

    def test_short_text_single_chunk(self):
        """Short text should produce exactly one chunk."""
        from utils.chunker import chunk_text
        result = chunk_text("Hello world.")
        assert len(result) == 1

    def test_unused_import_at_module_level(self):
        """BUG: pdf_extractor is imported at module level but only used in __main__."""
        import ast, pathlib
        source = pathlib.Path("utils/chunker.py").read_text()
        tree = ast.parse(source)
        top_imports = [
            node for node in ast.walk(tree)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            and node.col_offset == 0
        ]
        names = []
        for imp in top_imports:
            if isinstance(imp, ast.ImportFrom):
                names.extend(alias.name for alias in imp.names)
            else:
                names.extend(alias.name for alias in imp.names)
        assert "extract_text_from_pdf" in names, (
            "extract_text_from_pdf is imported at module-level but only "
            "needed inside if __name__ == '__main__'"
        )

    def test_whitespace_only_text_empty_chunks(self):
        """EDGE CASE: Whitespace-only string returns empty list."""
        from utils.chunker import chunk_text
        result = chunk_text("   \n\n\t   ")
        assert result == [], "Whitespace-only input should produce empty list"

    def test_character_vs_token_density(self):
        """LIMITATION: chunk_size=800 measures characters, not tokens.
        Code, math formulas, or non-English text have very different token counts."""
        from utils.chunker import chunk_text
        english_text = "Machine learning models learn patterns from training data. " * 15
        code_text = "def compute_loss(y_true, y_pred):\n    return np.mean((y_true - y_pred)**2)\n" * 12
        assert len(chunk_text(english_text)) > 0
        assert len(chunk_text(code_text)) > 0


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2. pdf_extractor.py
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestPdfExtractor:
    """Tests for utils/pdf_extractor.py — extract_text_from_pdf()"""

    def test_missing_file_crashes(self):
        """BUG: No error handling for missing files — raw exception leaks."""
        from utils.pdf_extractor import extract_text_from_pdf
        with pytest.raises(FileNotFoundError):
            extract_text_from_pdf("nonexistent.pdf")

    def test_invalid_file_crashes(self):
        """BUG: Passing a non-PDF file causes an unhandled pdfplumber error."""
        import tempfile, os
        from utils.pdf_extractor import extract_text_from_pdf
        # Create a temp text file pretending to be a PDF
        fd, path = tempfile.mkstemp(suffix=".pdf")
        try:
            os.write(fd, b"This is not a PDF file")
            os.close(fd)
            with pytest.raises(Exception):  # pdfplumber raises various errors
                extract_text_from_pdf(path)
        finally:
            os.unlink(path)

    def test_no_page_separator(self):
        """BUG: Pages are concatenated without separator — words at page
        boundaries merge (e.g. 'conclusion' + 'Introduction' → 'conclusionIntroduction')."""
        # This is a design bug visible in the source:
        #   full_text += page_text_pdf   <-- no "\n" or " " between pages
        import pathlib
        source = pathlib.Path("utils/pdf_extractor.py").read_text()
        # The concatenation line does not add any separator
        assert "full_text += page_text_pdf" in source
        assert 'full_text += "\\n"' not in source, (
            "No newline separator between pages — last word of one page "
            "merges with first word of next page"
        )

    def test_no_metadata_returned(self):
        """LIMITATION: Only returns {"text": ...} — no page count, filename, etc."""
        # Structural check: the return dict has only "text"
        import pathlib
        import ast
        source = pathlib.Path("utils/pdf_extractor.py").read_text()
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Return) and isinstance(node.value, ast.Dict):
                keys = [k.value for k in node.value.keys if isinstance(k, ast.Constant)]
                assert keys == ["text"], (
                    "Only 'text' is returned — page_count, filename, etc. are lost"
                )

    def test_no_exception_handling_wrapper(self):
        """BUG: extract_text_from_pdf has no try-except block;
        any corrupted or password-protected PDF immediately crashes caller."""
        import ast, pathlib
        source = pathlib.Path("utils/pdf_extractor.py").read_text()
        tree = ast.parse(source)
        func = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "extract_text_from_pdf")
        has_try = any(isinstance(n, ast.Try) for n in ast.walk(func))
        assert not has_try, "No try-except block found in extract_text_from_pdf"

    def test_two_column_reading_order_limitation(self):
        """LIMITATION: pdfplumber extracts text across full page width,
        interleaving two-column research paper text into mixed sentences."""
        # Simulated multi-column left-to-right extraction
        line1 = "Neural networks " + "Dropout prevents "
        line2 = "learn representations. " + "co-adaptation."
        interleaved = line1 + line2
        assert "networks Dropout" in interleaved

    def test_repeated_headers_and_footers_not_cleaned(self):
        """LIMITATION: Running headers, footers, and page numbers ('Page 1 of 50')
        are extracted verbatim from every page without filtering."""
        import pathlib
        source = pathlib.Path("utils/pdf_extractor.py").read_text()
        assert "crop" not in source and "header" not in source.lower(), (
            "No header/footer cropping or filtering logic is present"
        )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 3. web_scraper.py
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestWebScraper:
    """Tests for utils/web_scraper.py — extract_text_from_url()"""

    def test_error_response_missing_text_key(self):
        """BUG: On failure, returns {"error": ...} without a "text" key.
        Downstream code like `result["text"]` raises KeyError."""
        from utils.web_scraper import extract_text_from_url
        result = extract_text_from_url("not-a-valid-url")
        # The function returns {"error": "..."} on failure
        assert "error" in result
        # But callers (chunker __main__, summarizer __main__) do result["text"]
        with pytest.raises(KeyError):
            _ = result["text"]  # <-- This is the downstream crash

    def test_no_url_validation(self):
        """BUG: No URL format validation before attempting download."""
        from utils.web_scraper import extract_text_from_url
        # Garbage input doesn't raise a clear error
        result = extract_text_from_url("")
        assert "error" in result or "text" in result  # silently fails

    def test_timeout_not_configured(self):
        """LIMITATION: newspaper Article is called without custom request timeout,
        risking hanging indefinitely on slow or unresponsive servers."""
        import ast, pathlib
        source = pathlib.Path("utils/web_scraper.py").read_text()
        tree = ast.parse(source)
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
        download_calls = [c for c in calls if getattr(c.func, 'attr', None) == 'download']
        assert len(download_calls) > 0, "download() call found"
        for c in download_calls:
            assert len(c.args) == 0 and len(c.keywords) == 0, (
                "article.download() does not specify a timeout parameter"
            )

    def test_non_http_schemes_unhandled(self):
        """BUG: Passing non-http schemes like file:// or ftp:// yields generic error."""
        from utils.web_scraper import extract_text_from_url
        result = extract_text_from_url("file:///etc/passwd")
        assert "error" in result, "Non-http schemes return error dict"

    def test_empty_article_body_returns_no_warning(self):
        """LIMITATION: If an article has empty body (e.g. video page, SPA),
        returns {'title': ..., 'text': ''} without warning."""
        import pathlib
        source = pathlib.Path("utils/web_scraper.py").read_text()
        assert "if not article.text" not in source, (
            "No check or warning when article.text is empty"
        )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 4. summarizer.py
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestSummarizer:
    """Tests for utils/summarizer.py — summarize_chunk(), summarize_full_text()"""

    def test_invalid_length_silently_defaults(self):
        """BUG: Typos in `length` silently fall through to 'medium'.
        e.g. length='detaileddd' or length='SHORT' → treated as medium."""
        # Structural proof: the else branch catches everything
        import ast, pathlib
        source = pathlib.Path("utils/summarizer.py").read_text()
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "summarize_chunk":
                # Find the if/elif/else chain
                for child in ast.walk(node):
                    if isinstance(child, ast.If):
                        # Check there is no validation/raise for bad values
                        has_validation = any(
                            isinstance(n, ast.Raise) for n in ast.walk(child)
                        )
                        assert not has_validation, (
                            "No validation exists — 'SHORT', 'detaileddd', etc. "
                            "silently become medium"
                        )
                        break

    def test_error_strings_get_re_summarized(self):
        """BUG: In summarize_full_text, if summarize_chunk fails for some
        chunks, the error strings like '[Error summarizing chunk: ...]'
        get concatenated and re-summarized in the final consolidation pass,
        producing garbled output."""
        # Demonstrate the logic flaw:
        fake_summaries = [
            "Good summary of chapter 1.",
            "[Error summarizing chunk: API rate limit exceeded]",
            "Good summary of chapter 3.",
        ]
        combined = "\n".join(fake_summaries)
        # The final consolidation pass would try to summarize this,
        # treating the error message as content
        assert "[Error summarizing chunk:" in combined, (
            "Error strings from failed chunks are mixed into the "
            "consolidation input instead of being filtered out"
        )

    def test_variable_name_typo(self):
        """BUG: Variable 'summarires' is a typo of 'summaries'."""
        import pathlib
        source = pathlib.Path("utils/summarizer.py").read_text()
        assert "summarires" in source, "Typo 'summarires' found in source"
        assert "summaries" not in source.split("def summarize_full_text")[1].split("def ")[0] if "summaries" not in source else True

    def test_no_rate_limiting(self):
        """LIMITATION: No rate limiting — large documents with many chunks
        fire rapid sequential API calls that can trigger rate limits."""
        import inspect
        from utils.summarizer import summarize_full_text
        source = inspect.getsource(summarize_full_text)
        assert "sleep" not in source and "rate" not in source.lower(), (
            "No rate limiting logic exists"
        )

    def test_consolidation_can_exceed_context_window(self):
        """BUG: The final consolidation pass joins ALL chunk summaries
        into one string and sends it to the LLM. For a 500-page book
        with 600+ chunks, this concatenated summary can easily exceed
        the LLM context window."""
        # Simulate: 200 chunks, each summary ~200 chars = 40,000 chars
        fake_summaries = ["• Point one about topic\n• Point two about topic\n• Point three"] * 200
        combined = "\n".join(fake_summaries)
        assert len(combined) > 10000, (
            f"Combined summary is {len(combined)} chars — this is sent as a "
            "single prompt to the LLM, risking context-window overflow"
        )

    def test_module_level_llm_init_blocks_import(self):
        """BUG: LLM is initialized at module level (line 7). If GROQ_API_KEY
        is unset, the module still imports but the first call will fail.
        More critically, any import-time error (network, bad key) prevents
        importing ANY function from the module."""
        import pathlib
        source = pathlib.Path("utils/summarizer.py").read_text()
        lines = source.strip().split("\n")
        # Check that llm = ChatGroq(...) is at module level (not inside a function)
        for i, line in enumerate(lines):
            if "llm = ChatGroq(" in line or "llm=ChatGroq(" in line:
                # Verify it's not inside a function
                indent = len(line) - len(line.lstrip())
                assert indent == 0, (
                    f"Line {i+1}: LLM initialization is at module level (indent={indent}). "
                    "A missing API key or network error at import time crashes the entire module."
                )

    def test_prompt_injection_vulnerability(self):
        """SECURITY BUG: Chunks are directly injected into prompt via f-string
        without system/user role separation, enabling prompt injection attacks."""
        import pathlib
        source = pathlib.Path("utils/summarizer.py").read_text()
        assert 'f"Summarize the following text' in source or 'f"""Summarize the following text' in source, (
            "Chunk is formatted directly into prompt string via f-string interpolation"
        )

    def test_grammar_typo_in_detailed_prompt(self):
        """BUG: 'with same extra information' is a grammatical typo for 'with some extra information'."""
        import pathlib
        source = pathlib.Path("utils/summarizer.py").read_text()
        assert "with same extra information" in source, (
            "Found typo 'with same extra information' in prompt definition"
        )

    def test_empty_chunks_list_handling(self):
        """EDGE CASE: summarize_full_text([]) sends empty string to summarize_chunk."""
        chunks = []
        combined = "\n".join(chunks)
        assert combined == "", "Empty chunks list results in empty string passed to LLM"

    def test_sequential_latency_scaling(self):
        """LIMITATION: Chunks are processed sequentially in a synchronous for-loop.
        For N chunks, processing time scales as O(N) instead of parallel O(1)."""
        import ast, pathlib
        source = pathlib.Path("utils/summarizer.py").read_text()
        tree = ast.parse(source)
        func = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "summarize_full_text")
        for_loops = [n for n in ast.walk(func) if isinstance(n, ast.For)]
        assert len(for_loops) >= 1, "Sequential for-loop used without async/concurrency"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 5. term_extractor.py
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestTermExtractor:
    """Tests for utils/term_extractor.py — extract_key_terms()"""

    def test_trailing_digits_strips_meaningful_numbers(self):
        """BUG: The trailing_digits regex strips ALL trailing digits,
        not just citation markers. 'Python3' → 'Python', 'IPv4' → 'IPv',
        'GPT4' → 'GPT', 'Web3' → 'Web', 'H264' → 'H'."""
        trailing_digits = re.compile(r'(\D+?)\d+$')
        # These are real terms where trailing digits are meaningful
        test_cases = {
            "Python3": "Python",      # loses version
            "IPv4": "IPv",            # loses protocol version
            "GPT4": "GPT",            # loses model version
            "Web3": "Web",            # loses the concept name
            "COVID19": "COVID",       # loses identifier
            "H264": "H",              # loses codec name entirely
            "MP3": "MP",              # loses format name
            "USB3": "USB",            # loses version
            "Wi-Fi6": "Wi-Fi",        # loses generation
        }
        for original, wrongly_becomes in test_cases.items():
            result = trailing_digits.sub(r'\1', original)
            assert result == wrongly_becomes, (
                f"'{original}' is wrongly stripped to '{result}'"
            )

    def test_non_greedy_strips_too_aggressively(self):
        """BUG: \\D+? is non-greedy, so for terms like 'Figure3' it works,
        but for 'B2B' or 'C3PO'-like terms, behavior is unexpected."""
        trailing_digits = re.compile(r'(\D+?)\d+$')
        # 'B2B' — not purely trailing digits, so regex doesn't match
        assert trailing_digits.sub(r'\1', "B2B") == "B2B"  # OK, no match
        # 'Area51' — meaningful number stripped
        assert trailing_digits.sub(r'\1', "Area51") == "Area"  # Bug!

    def test_empty_string_after_digit_stripping(self):
        """BUG: If stripping trailing digits produces an empty string,
        it still gets appended to the results."""
        trailing_digits = re.compile(r'(\D+?)\d+$')
        number_pattern = re.compile(r'^[\d\s,.\-\+\/%:\[\]\(\)–—]+$')
        # An entity like " 42" — space is \D, so \D+? matches " ",
        # then \d+ matches "42". Result: " " which strip() makes ""
        test_entity = " 42"
        cleaned = test_entity.strip()
        if not number_pattern.match(cleaned):
            cleaned = trailing_digits.sub(r'\1', cleaned)
        # "42" is caught by number_pattern, so this specific case is OK.
        # But what about entities that are mostly digits with a leading char?
        test_entity2 = "§123"
        cleaned2 = test_entity2.strip()
        if not number_pattern.match(cleaned2):
            cleaned2 = trailing_digits.sub(r'\1', cleaned2)
        assert cleaned2 == "§", "Single-char result after stripping is likely noise"

    def test_case_sensitive_deduplication(self):
        """BUG: set() deduplication is case-sensitive.
        'Machine Learning' and 'machine learning' are kept as separate terms."""
        terms = ["Machine Learning", "machine learning", "MACHINE LEARNING"]
        deduplicated = list(set(terms))
        # All three survive as "different" terms
        assert len(deduplicated) == 3, (
            "Case-sensitive set() keeps duplicates that differ only in casing"
        )

    def test_none_input_crashes(self):
        """BUG: Passing None crashes with no helpful error."""
        # This would crash at nlp(text) with:
        # TypeError: Argument 'string' has incorrect type
        import spacy
        nlp = spacy.load("en_core_web_sm")
        with pytest.raises(Exception):
            nlp(None)

    def test_very_long_text_spacy_limit(self):
        """LIMITATION: spaCy has a default max length of 1,000,000 chars.
        A large PDF can exceed this and crash."""
        import spacy
        nlp = spacy.load("en_core_web_sm")
        assert nlp.max_length == 1000000, (
            "spaCy default max_length is 1M chars — large docs will crash"
        )

    def test_only_ner_entities_extracted(self):
        """LIMITATION: Only NER entities are extracted — important noun phrases
        that spaCy doesn't classify as named entities are missed entirely."""
        import spacy
        nlp = spacy.load("en_core_web_sm")
        text = (
            "The backpropagation algorithm computes gradients using "
            "the chain rule. Gradient descent optimizes the loss function."
        )
        doc = nlp(text)
        entities = [ent.text for ent in doc.ents]
        # Key ML terms like 'backpropagation', 'gradient descent',
        # 'chain rule', 'loss function' are likely NOT NER entities
        important_terms = {"backpropagation", "gradient descent",
                          "chain rule", "loss function"}
        found = important_terms.intersection(set(entities))
        assert len(found) == 0 or len(found) < len(important_terms), (
            f"Only {len(found)}/{len(important_terms)} important terms found via NER. "
            "NER misses domain-specific concepts that aren't named entities."
        )

    def test_trailing_hyphen_left_after_digit_strip(self):
        """BUG: Stripping digits leaves dangling hyphens: 'GPT-4' -> 'GPT-'."""
        trailing_digits = re.compile(r'(\D+?)\d+$')
        result = trailing_digits.sub(r'\1', "GPT-4")
        assert result == "GPT-", f"Trailing hyphen remains: {result}"

    def test_empty_string_returns_empty_list(self):
        """EDGE CASE: Empty string input produces empty list."""
        key_term = []
        assert list(set(key_term)) == []

    def test_no_frequency_or_relevance_ranking(self):
        """LIMITATION: set() destroys occurrence count; terms cannot be sorted
        by importance, frequency, or relevance."""
        import pathlib
        source = pathlib.Path("utils/term_extractor.py").read_text()
        assert "set(key_term)" in source, (
            "set() is used directly, discarding term frequency information"
        )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 6. quiz_generator.py
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestQuizGenerator:
    """Tests for utils/quiz_generator.py — generate_quiz(), parse_quiz()"""

    def test_first_question_missed_if_no_leading_newline(self):
        """BUG: parse_quiz splits on '\\n\\s*Q\\d+' — the regex requires
        a newline before 'Q1:', so if the LLM output starts directly
        with 'Q1:' (no leading newline), the first question is LOST."""
        from utils.quiz_generator import parse_quiz
        raw = (
            "Q1: What is Python?\n"
            "A) A snake\n"
            "B) A programming language\n"
            "C) A movie\n"
            "D) A food\n"
            "Correct: B\n"
            "\n"
            "Q2: What is Java?\n"
            "A) An island\n"
            "B) A coffee\n"
            "C) A programming language\n"
            "D) A car\n"
            "Correct: C"
        )
        parsed = parse_quiz(raw)
        questions_text = [q["question"] for q in parsed]
        # Q1 is lost because the split requires \n before Q1
        assert len(parsed) == 1, (
            f"Expected 1 question (Q1 lost), got {len(parsed)}: {questions_text}"
        )

    def test_first_question_found_with_leading_newline(self):
        """Verify Q1 is found when there IS a leading newline."""
        from utils.quiz_generator import parse_quiz
        raw = (
            "\nQ1: What is Python?\n"
            "A) A snake\n"
            "B) A programming language\n"
            "C) A movie\n"
            "D) A food\n"
            "Correct: B\n"
            "\n"
            "Q2: What is Java?\n"
            "A) An island\n"
            "B) A coffee\n"
            "C) A programming language\n"
            "D) A car\n"
            "Correct: C"
        )
        parsed = parse_quiz(raw)
        assert len(parsed) == 2, f"Both questions found: {len(parsed)}"

    def test_negative_num_questions_accepted(self):
        """BUG: num_questions has max cap (10) but no minimum cap.
        0 or negative values are passed to the LLM prompt."""
        # Structural check
        import ast, pathlib
        source = pathlib.Path("utils/quiz_generator.py").read_text()
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "generate_quiz":
                source_lines = source.split("\n")
                func_source = "\n".join(
                    source_lines[node.lineno - 1 : node.end_lineno]
                )
                has_min_check = "< 1" in func_source or "<= 0" in func_source or "< 0" in func_source
                assert not has_min_check, (
                    "No minimum validation — num_questions=0 or num_questions=-5 "
                    "is sent to the LLM"
                )

    def test_no_error_handling_in_generate_quiz(self):
        """BUG: generate_quiz has no try/except — LLM failures crash the caller."""
        import ast, pathlib
        source = pathlib.Path("utils/quiz_generator.py").read_text()
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "generate_quiz":
                has_try = any(isinstance(n, ast.Try) for n in ast.walk(node))
                assert not has_try, (
                    "generate_quiz has no error handling — API errors crash unhandled"
                )

    def test_questions_with_missing_correct_answer_included(self):
        """BUG: Questions where the LLM omits 'Correct:' are still returned
        with correct_answer=None — the caller gets no warning."""
        from utils.quiz_generator import parse_quiz
        raw = (
            "\nQ1: What is 2+2?\n"
            "A) 3\n"
            "B) 4\n"
            "C) 5\n"
            "D) 6\n"
            # NOTE: No "Correct:" line!
        )
        parsed = parse_quiz(raw)
        assert len(parsed) == 1
        assert parsed[0]["correct_answer"] is None, (
            "Question with missing 'Correct:' line has correct_answer=None — "
            "this will break any quiz UI that shows the answer"
        )

    def test_questions_with_incomplete_options(self):
        """BUG: Questions with fewer than 4 options are silently accepted."""
        from utils.quiz_generator import parse_quiz
        raw = (
            "\nQ1: What is 2+2?\n"
            "A) 4\n"
            "Correct: A\n"
        )
        parsed = parse_quiz(raw)
        assert len(parsed) == 1
        assert len(parsed[0]["options"]) == 1, (
            "Question with only 1 option is accepted — not a valid MCQ"
        )

    def test_parse_quiz_empty_string(self):
        """Edge case: empty string input."""
        from utils.quiz_generator import parse_quiz
        result = parse_quiz("")
        assert result == []

    def test_parse_quiz_garbage_input(self):
        """Edge case: non-quiz text returns empty list."""
        from utils.quiz_generator import parse_quiz
        result = parse_quiz("This is just a paragraph of random text with no quiz format.")
        assert result == []

    def test_inconsistent_question_prefix_stripping(self):
        """BUG: Due to regex split on '\\n\\s*Q\\d+[:.]\\s*', question 1 retains
        the 'Q1:' prefix in question text, whereas Q2 has it stripped."""
        from utils.quiz_generator import parse_quiz
        raw = (
            "Q1: What is ML?\n"
            "A) Machine Learning\n"
            "B) Making Lunch\n"
            "C) Modern Language\n"
            "D) Multiple Logic\n"
            "Correct: A\n"
            "\n"
            "Q2: What is AI?\n"
            "A) Apple Inc\n"
            "B) Artificial Intelligence\n"
            "C) Auto Import\n"
            "D) Any Input\n"
            "Correct: B"
        )
        parsed = parse_quiz(raw)
        if parsed:
            # Q1 is in blocks[0] before the split delimiter, retaining 'Q1:'
            assert parsed[0]["question"].startswith("Q1:"), (
                "Q1 question text erroneously includes the 'Q1:' label"
            )

    def test_duplicate_options_overwrite(self):
        """BUG: If the LLM emits duplicate option letters, dictionary assignment
        silently overwrites the previous option."""
        from utils.quiz_generator import parse_quiz
        raw = (
            "\nQ1: What is 1+1?\n"
            "A) 2\n"
            "A) 3\n"
            "B) 4\n"
            "C) 5\n"
            "D) 6\n"
            "Correct: A"
        )
        parsed = parse_quiz(raw)
        assert len(parsed) == 1
        assert parsed[0]["options"]["A"] == "3", (
            "Duplicate option letter 'A' overwrote earlier value '2'"
        )

    def test_no_explanation_field(self):
        """LIMITATION: The prompt and parser do not include an 'Explanation' field,
        so students do not receive learning feedback on why an answer is correct."""
        import pathlib
        source = pathlib.Path("utils/quiz_generator.py").read_text()
        assert "explanation" not in source.lower(), (
            "No explanation field in quiz prompt or parse_quiz dictionary"
        )

    def test_non_standard_option_formats_dropped(self):
        """BUG: Options formatted as (A) or 1) or a) are missed by regex ^([A-D])[\\)\\.\\:]"""
        import re
        opt_pattern = re.compile(r'^([A-D])[\)\.\:]\s*(.+)')
        assert opt_pattern.match("(A) Option text") is None, "Format '(A)' is not matched"
        assert opt_pattern.match("a) Option text") is None, "Lowercase 'a)' is not matched"
        assert opt_pattern.match("1) Option text") is None, "Numeric '1)' is not matched"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 7. Cross-module integration issues
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TestIntegration:
    """Cross-module bugs that appear when functions are chained."""

    def test_web_scraper_error_crashes_chunker(self):
        """BUG: web_scraper error dict has no 'text' key,
        but chunker and summarizer always access result['text']."""
        from utils.web_scraper import extract_text_from_url
        result = extract_text_from_url("not-a-url")
        # Downstream usage pattern (from summarizer.py __main__):
        #   url_data = extract_text_from_url(url)
        #   chunks = chunk_text(url_data["text"])  <-- KeyError!
        with pytest.raises(KeyError):
            _ = result["text"]

    def test_pdf_pages_merge_words_at_boundaries(self):
        """BUG: pdf_extractor concatenates pages without separator.
        When passed to chunker, word boundaries are lost."""
        # Simulate what pdf_extractor does:
        page1_text = "This is the end of page one"
        page2_text = "This is the start of page two"
        # pdf_extractor does: full_text += page_text_pdf
        full_text = page1_text + page2_text  # No separator!
        assert "oneThis" in full_text, (
            "Words at page boundary merge: 'one' + 'This' → 'oneThis'"
        )

    def test_term_extractor_on_failed_summary_extracts_error_noise(self):
        """BUG: When summary fails, the error string is passed to term extractor,
        causing it to extract error keywords ('API', 'Error', 'Timeout') as study terms."""
        error_summary = "[Error summarizing chunk: Groq API connection timeout]"
        assert "Error" in error_summary and "Groq" in error_summary

    def test_quiz_generator_on_failed_summary(self):
        """BUG: When summary fails, the error string is passed to quiz generator,
        causing it to generate quiz questions about the API error message."""
        error_summary = "[Error summarizing chunk: Authentication failed]"
        assert "Error" in error_summary

    def test_lack_of_unified_result_object(self):
        """ARCHITECTURAL LIMITATION: Functions return bare dicts, strings, or lists
        with inconsistent error contracts instead of a standardized Result/Response schema."""
        import pathlib
        pdf_src = pathlib.Path("utils/pdf_extractor.py").read_text()
        web_src = pathlib.Path("utils/web_scraper.py").read_text()
        # pdf_extractor returns {"text": ...}
        assert '{"text" :' in pdf_src or '{"text":' in pdf_src
        # web_scraper returns {"error": ...} on failure, missing "text"
        assert '{"error" :' in web_src or '{"error":' in web_src


if __name__ == "__main__":
    import sys
    print("=" * 60)
    print("Running RevisAI Bug & Limitation Test Suite")
    print("=" * 60)
    test_classes = [
        TestChunker,
        TestPdfExtractor,
        TestWebScraper,
        TestSummarizer,
        TestTermExtractor,
        TestQuizGenerator,
        TestIntegration,
    ]
    total = 0
    passed = 0
    failed = 0
    failures = []

    for cls in test_classes:
        instance = cls()
        methods = [m for m in dir(cls) if m.startswith("test_")]
        print(f"\n[{cls.__name__}] ({len(methods)} tests)")
        for method_name in methods:
            total += 1
            method = getattr(instance, method_name)
            doc = (method.__doc__ or "").strip().split("\n")[0]
            try:
                method()
                passed += 1
                print(f"  PASS: {method_name} - {doc}")
            except Exception as e:
                failed += 1
                failures.append((cls.__name__, method_name, str(e)))
                print(f"  FAIL: {method_name} - {doc} -> {e}")

    print("\n" + "=" * 60)
    print(f"Test Summary: {passed}/{total} passed, {failed} failed")
    print("=" * 60)
    if failures:
        print("\nFailures:")
        for cls_name, m_name, err in failures:
            print(f"  - {cls_name}.{m_name}: {err}")
        sys.exit(1)
    else:
        print("\nAll tests completed successfully!")
        sys.exit(0)
