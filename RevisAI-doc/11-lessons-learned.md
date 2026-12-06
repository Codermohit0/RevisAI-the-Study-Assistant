# 💡 11 — Lessons Learned

## Bugs, Mistakes, and What I'd Do Differently

Building RevisAI from scratch taught me a lot — not just about coding, but about project management, debugging, and thinking ahead.

---

## 🐛 Bugs I Encountered

### 1. The Git History Disaster
**What happened:** I committed a large PDF file and the entire virtual environment folder to Git before setting up `.gitignore`.

**Impact:** The repo became huge (hundreds of MBs) and contained sensitive/unnecessary files.

**Fix:** Used `git filter-repo` with `--invert-paths` to completely remove those files from the entire Git history — not just from the latest commit, but from every commit they ever appeared in.

**Lesson:** Always create `.gitignore` FIRST, before your first `git add`. Even if you delete a file later, Git keeps it in history forever unless you rewrite history.

---

### 2. `None` Page Crash in PDF Extractor
**What happened:** When processing scanned (image-only) PDFs, `pdfplumber`'s text extraction returned `None` for those pages, and trying to concatenate `None` to a string crashed with a `TypeError`.

**Fix:** Added a simple null check — if a page returns `None`, treat it as an empty string.

**Lesson:** Always check for `None` when dealing with external data. PDFs are unpredictable — blank pages, image-only pages, and corrupted pages are all common.

---

### 3. lxml Import Error in newspaper3k
**What happened:** `newspaper3k` tried to use a module from `lxml` that had been moved to a separate package in newer versions.

**Fix:** Installed the separate `lxml_html_clean` package and added it to requirements.

**Lesson:** Third-party libraries break over time due to dependency changes. Always test your imports after installing, and pin versions in production.

---

### 4. PowerShell Execution Policy
**What happened:** Couldn't activate the virtual environment on Windows PowerShell because scripts were blocked by default.

**Fix:** Changed the execution policy to `RemoteSigned` for the current user.

**Lesson:** Windows development has its own quirks. When you hit an error, Google the exact error message — someone has always had the same problem before you.

---

### 5. Citation Numbers in Key Terms
**What happened:** PDF text extraction picked up footnote numbers attached to terms, producing dirty results like "Neural Networks17" and "Machine Learning42".

**Fix:** Wrote a regex pattern to detect and strip trailing digits from entity names.

**Lesson:** Real-world text is messy. Always look at your actual output before considering a module "done." Academic PDFs are especially noisy with superscript citations, footnotes, and reference numbers.

---

### 6. LLM Format Inconsistency
**What happened:** The quiz generator's LLM sometimes formatted answers differently — using parentheses, dots, or colons after the option letter, and varying between uppercase and lowercase.

**Fix:** Made the regex parser flexible enough to handle all common variations of option formatting and correct-answer lines.

**Lesson:** When parsing LLM output, expect every possible formatting variation. Make your parsing logic defensive — handle what you can, and fail gracefully on what you can't.

---

## 🎯 What I'd Do Differently

### 1. Add Type Hints from the Start
My functions don't have type hints. Adding them from the beginning would make the code self-documenting and help catch type-related bugs early with tools like `mypy`.

### 2. Add Logging Instead of Print Statements
I used `print()` for debugging during development. A proper logging setup with Python's `logging` module would be more professional, configurable, and easier to turn off in production.

### 3. Write Unit Tests Earlier
I tested each module manually using `__main__` blocks. Real unit tests with `pytest` would be more reliable, repeatable, and would catch regressions when I change things.

### 4. Use Async for Summarization
Currently, each chunk is summarized sequentially — one API call at a time. With `asyncio`, I could send multiple chunks to the LLM simultaneously, dramatically reducing processing time for long documents.

### 5. Better Error Types
I return error strings like `"[Error: ...]"`. Custom exception classes or proper result objects with success/failure states would be cleaner and easier to handle in the UI.

---

## 📊 What I Learned — Summary Table

| Category | Lesson |
|----------|--------|
| **Git** | Set up `.gitignore` before first commit. Use `git filter-repo` if you mess up. |
| **NLP** | spaCy NER is fast but needs post-processing. Regex is your best friend for cleaning messy text. |
| **LLMs** | Always expect format variations in LLM output. Structure your prompts as precisely as possible. |
| **Architecture** | Modular design pays off hugely. Each module being independent makes debugging 10x easier. |
| **Python** | Use `try-except` everywhere when dealing with external APIs and file I/O. |
| **Debugging** | Always look at real output, not just test cases. Real-world data is always messier than you expect. |

---

**Next:** [12-whats-next.md](./12-whats-next.md) — Future roadmap and plans
