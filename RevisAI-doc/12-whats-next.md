# 🚀 12 — What's Next

## Current Status (October 2026)

### ✅ Completed
- [x] PDF text extraction with `pdfplumber`
- [x] Web article extraction with `newspaper3k`
- [x] Text chunking with LangChain `RecursiveCharacterTextSplitter`
- [x] Map-reduce summarization with Groq LLM API
- [x] Length control (short / medium / detailed summaries)
- [x] Two-pass summarization for coherent final output
- [x] Key term extraction with spaCy NER + regex cleaning
- [x] MCQ quiz generation with structured parsing and validation

### 🔲 Not Yet Built
- [ ] Streamlit UI
- [ ] Flashcard generator
- [ ] Deployment to Hugging Face Spaces

---

## Planned Features

### 🖥️ Streamlit UI (Next Priority)

The entire backend pipeline is ready — now I need a frontend. The plan is a clean, simple interface with:

- A **file uploader** for PDFs and a **text input** for URLs
- **Radio buttons** to choose summary length (short / medium / detailed)
- A **slider** for number of quiz questions
- A big **"Generate" button** to trigger the pipeline
- **Tabbed output** — separate tabs for the Summary, Key Terms, and Quiz
- A **loading spinner** while the LLM processes

Streamlit makes all of this possible with minimal code and no HTML/CSS/JS needed.

### 📇 Flashcard Generator

Similar to the quiz generator but outputs in flashcard format — a "Front" side with a question or term, and a "Back" side with the answer or definition. Could integrate with Anki's export format (`.apkg` or CSV) so students can import them directly into their flashcard app.

### 🌍 Deployment

**Option 1: Hugging Face Spaces**
- Free hosting for Streamlit apps
- Easy Git-based deployment
- Good for portfolio showcase and sharing with others

**Option 2: Streamlit Community Cloud**
- Official Streamlit hosting platform
- One-click deploy directly from a GitHub repository
- Free tier available for public apps

### 📊 Future Improvements

| Feature | Description | Difficulty |
|---------|-------------|:----------:|
| OCR support | Handle scanned PDFs with `pytesseract` | Medium |
| 2-column layout fix | Better text extraction for research papers | Hard |
| Async summarization | Process chunks in parallel for speed | Medium |
| Citation/reference extraction | Pull out bibliography entries automatically | Medium |
| Export to PDF/Word | Download revision notes as a formatted document | Easy |
| Multiple file upload | Process several PDFs at once | Easy |
| Progress bar | Show chunk-by-chunk progress during summarization | Easy |
| Caching | Don't re-process the same document twice | Medium |
| User accounts | Save past summaries and quizzes per user | Hard |

---

## The Bigger Vision

RevisAI started as a personal study tool, but it could grow into:

1. **A browser extension** — Highlight text on any webpage, get an instant summary
2. **A mobile app** — Take a photo of handwritten notes, get revision material
3. **A collaborative tool** — Share quizzes and flashcards with classmates
4. **An API** — Let other apps and services use RevisAI's processing pipeline

But for now, the immediate focus is clear: **get the Streamlit UI working and deploy it**.

---

## Thank You for Reading! 🙏

This blog documents my journey building RevisAI from Day 1 to Day 13+ and beyond. Every module was built step by step, every bug was a learning opportunity, and the project is far from finished.

If you're a student building your own AI project — start small, build incrementally, and document everything. Future you will thank you.

---

*← Back to [README.md](./README.md) for the full blog index*
