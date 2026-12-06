# 📄 03 — PDF Text Extractor (Days 2-3)

**Dates:** July 20-22, 2026  
**Commits:**
- `7c0923a` — *PDF text extractor function completed*
- `38ff812` — *Remove PDF from repo, add data folder to gitignore*
- `4bafe20` — *Remove PDF from repo, add data folder to gitignore*
- `fba379e` — *Remove venv folder from repo tracking*
- `2c679a5` — *Testing is Completed*

---

## What I Built

**File:** `utils/pdf_extractor.py`

I wrote a function called `extract_text_from_pdf()` that takes a PDF file path and returns all the text from every page as a single string inside a dictionary.

### How It Works

1. Opens the PDF using `pdfplumber`
2. Loops through every page in the document
3. Extracts the text from each page
4. Handles pages that return `None` (blank or image-only pages) by replacing them with an empty string — without this check, the code would crash with a `TypeError`
5. Combines all page texts into one big string
6. Returns the result as a dictionary `{"text": full_text}` — I chose a dict format so I can easily add metadata later (page count, file name, etc.)

### Testing

I tested the extractor in `__main__` mode by printing a slice of the extracted text and checking the output type. I tested it on three different kinds of PDFs:

| PDF Type | Result |
|----------|--------|
| ✅ Normal text PDF | Extracted perfectly |
| ⚠️ 2-column research paper | Text extracted but columns are interleaved/mixed |
| ❌ Scanned/image PDF | Returns empty string (no OCR — expected behavior) |

The 2-column issue happens because `pdfplumber` reads text by raw coordinate order (left-to-right, top-to-bottom across the full page width), not by visual column order. This is a known limitation.

## Mistakes I Made (And Fixed)

### 1. Accidentally Committed the PDF to Git
I committed a large PDF file to the repo. Even after deleting it, Git kept it in history. I had to use `git filter-repo` with the `--invert-paths` flag to completely remove it from the entire Git history.

**Lesson learned:** Always set up `.gitignore` BEFORE your first commit.

### 2. Committed the Virtual Environment
Same mistake — the entire `revisai_env/` folder got committed. Fixed it the same way with `git filter-repo`, then made sure `.gitignore` included both `revisai_env/` and `data/`.

### 3. No Null Check Initially
My first version didn't handle the case where `page.extract_text()` returns `None`. When I tested on a scanned PDF, it crashed. Adding a simple `if None` check fixed the issue completely.

## Known Limitations

- **2-column layouts** — Text gets mixed between columns. Possible fix: use `pdfplumber`'s `layout=True` option or split pages by column x-coordinates
- **Scanned PDFs** — No text extraction without OCR. Planned fix: integrate `pytesseract`
- **No page tracking** — Currently combines all pages into one string. Could add page numbers for reference

---

**Next:** [04-web-scraper.md](./04-web-scraper.md) — Building the web article scraper
