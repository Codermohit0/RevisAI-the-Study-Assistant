# 🏗️ 09 — System Architecture

## How Everything Connects

RevisAI is built as a **modular pipeline** — each module does one job, and they chain together like an assembly line.

### The Flow

1. **Input** — User provides either a PDF file or a URL
2. **Extraction** — The appropriate extractor (pdfplumber for PDFs, newspaper3k for URLs) pulls out clean text
3. **Unified Format** — Both extractors output the same dictionary format `{"text": "..."}` so everything downstream is source-agnostic
4. **Chunking** — The long text is split into ~800-character chunks with 100-character overlap using LangChain's RecursiveCharacterTextSplitter
5. **Summarization (Map)** — Each chunk is summarized individually by the Groq LLM
6. **Summarization (Reduce)** — All individual summaries are combined and summarized again for a coherent final output
7. **Term Extraction** — spaCy NER extracts key terms from the text, with regex cleaning for noise
8. **Quiz Generation** — The LLM generates MCQs from the summary, which are then parsed into structured data
9. **UI** — Everything is displayed in a Streamlit interface (coming soon)

### Module Dependencies

The extractors (PDF and URL) feed into the chunker, which feeds into the summarizer. From the summarizer's output, two branches split off — one to the term extractor and one to the quiz generator. Each module only depends on the one before it.

## File-by-File Breakdown

| File | Input | Output | External Deps |
|------|-------|--------|---------------|
| `pdf_extractor.py` | PDF file path | Text dictionary | pdfplumber |
| `web_scraper.py` | URL string | Text + title dictionary | newspaper3k |
| `chunker.py` | Long text string | List of text chunks | LangChain |
| `summarizer.py` | List of chunks | Summary string | Groq API, LangChain |
| `term_extractor.py` | Text string | List of key terms | spaCy |
| `quiz_generator.py` | Text string | List of structured MCQ dicts | Groq API, LangChain |

## Key Design Principles

### 1. Unified Data Format
Both extractors (PDF and URL) return `{"text": "..."}`. This means **everything downstream is source-agnostic** — the chunker, summarizer, and quiz generator don't care where the text came from.

### 2. Each Module is Self-Testable
Every file has a `__main__` block so you can run it directly to test just that module in isolation. No need to run the whole pipeline to debug one piece.

### 3. Error Isolation
Each module handles its own errors. If the summarizer fails on one chunk, it returns an error string for that chunk but doesn't crash the whole pipeline. If the web scraper can't reach a URL, it returns an error dictionary instead of throwing an exception.

### 4. Incremental Development
I built and tested each module independently before connecting them. This made debugging much easier — if something broke, I knew exactly which module to look at.

---

**Next:** [10-tech-stack.md](./10-tech-stack.md) — Deep dive into every technology used
