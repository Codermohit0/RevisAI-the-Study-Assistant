# 🛠️ 02 — Project Setup (Day 1)

**Date:** July 19, 2026  
**Commit:** `b81b79e` — *Day 1: Project setup with venv and dependencies*

---

## What I Did

This was the foundation day — setting up everything so I could start building.

### 1. Planned the Project Structure

I designed the full folder layout upfront. The main app entry point sits at the root, and every utility module lives under a `utils/` folder. I also set aside a `data/` folder for test PDFs (git-ignored) and a `.env` file for API keys (also git-ignored). Each module in `utils/` has its own file — one job per file. This keeps things clean and lets me build, test, and debug each piece independently.

### 2. Set Up Virtual Environment

I created a Python virtual environment called `revisai_env` to keep the project's dependencies isolated from my system Python. Ran into a **PowerShell execution policy** issue where Windows blocked the activation script — had to change the execution policy to `RemoteSigned` for the current user. Small hiccup, but a common Windows thing.

### 3. Installed Dependencies

Here's what I installed and why:

| Package | Purpose |
|---------|---------|
| `streamlit` | Web UI framework (for the final app) |
| `pdfplumber` | Extract text from PDF files |
| `newspaper3k` | Scrape and parse web articles |
| `langchain` | LLM orchestration framework |
| `langchain-groq` | Groq LLM API integration |
| `spacy` | NLP library for named entity recognition |
| `python-dotenv` | Load API keys from `.env` file |
| `lxml_html_clean` | Fixes an import error in newspaper3k |

I also downloaded spaCy's small English model (`en_core_web_sm`) for NER tasks later.

### 4. Set Up Git

Initialized the repo, made the first commit, and created a `.gitignore` to keep the virtual environment, API keys, cache files, and test data out of the repository.

### 5. Got Groq API Key

Signed up at Groq's console, created an API key, and saved it in the `.env` file. I use `python-dotenv` to load it in code so the key never appears in the source files.

## Key Decisions

- **Why `pdfplumber` over PyPDF2?** — Better text extraction quality, handles tables, and gives positional data for future features
- **Why `newspaper3k`?** — Automatically strips ads and boilerplate from web pages, giving clean article text in just a few lines
- **Why Groq instead of OpenAI?** — Groq offers free API access with extremely fast inference, perfect for a student project with no budget
- **Why modular `utils/` structure?** — Each module can be built, tested, and debugged independently without touching the rest of the codebase

---

**Next:** [03-pdf-extractor.md](./03-pdf-extractor.md) — Building the PDF text extractor
