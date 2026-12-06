# 🧰 10 — Tech Stack Deep Dive

## Every Library & Why I Chose It

### 🐍 Python 3.12
The entire project is in Python. It's the standard for NLP/AI work, has the best library ecosystem, and I'm most comfortable with it.

---

### 📄 pdfplumber — PDF Text Extraction
**What it does:** Opens PDF files and extracts text from each page.

**Why pdfplumber over alternatives:**
| Library | Handles Tables | Text Quality | Position Data | Ease of Use |
|---------|:-:|:-:|:-:|:-:|
| PyPDF2 | ❌ | Medium | ❌ | Easy |
| pdfplumber | ✅ | High | ✅ | Easy |
| PyMuPDF (fitz) | ❌ | High | ✅ | Medium |
| Tabula | ✅ | Medium | ❌ | Medium |

**pdfplumber** gives the best text quality and can also extract tables, which could be useful for future features.

---

### 🌐 newspaper3k — Web Article Extraction
**What it does:** Downloads a URL and extracts just the article content — strips ads, navigation, footers, and all the junk HTML.

**Why newspaper3k:**
- Just a few lines to extract an entire article
- Auto-detects article title, text, images, and authors
- Built-in NLP features (optional) for keyword extraction
- Handles most news sites, blogs, and Wikipedia pages well

Note: Requires `lxml_html_clean` as a companion package to fix a broken import in newer versions of lxml.

---

### 🔗 LangChain — LLM Orchestration
**What it does:** Provides tools for text splitting, LLM integration, prompt management, and more.

**I use it for two things:**
1. **RecursiveCharacterTextSplitter** — Smart text chunking that respects paragraph and sentence boundaries
2. **ChatGroq** — Clean integration with Groq's LLM API

**Why LangChain:**
- Industry standard for LLM-powered applications
- Great text splitting utilities out of the box
- Clean abstraction over different LLM providers (easy to switch later)
- Well-documented with a massive active community

---

### 🚀 Groq API — LLM Inference
**What it does:** Runs LLM inference in the cloud, extremely fast (uses custom LPU hardware).

**Model used:** `openai/gpt-oss-20b`

**Why Groq over other providers:**
| Provider | Speed | Free Tier | Quality |
|----------|:-----:|:---------:|:-------:|
| OpenAI | Fast | ❌ Paid | ⭐⭐⭐⭐⭐ |
| Groq | ⚡ Very Fast | ✅ Free | ⭐⭐⭐⭐ |
| Hugging Face (local) | 🐌 Slow | ✅ Free | ⭐⭐⭐ |
| Ollama (local) | Medium | ✅ Free | ⭐⭐⭐ |

**Groq** is perfect for a student project — free tier, fast responses, and the quality is more than good enough for summarization and quiz generation.

---

### 🧠 spaCy — NLP / Named Entity Recognition
**What it does:** Processes text and identifies named entities (people, organizations, locations, etc.).

**Model used:** `en_core_web_sm` (small English model)

**Why spaCy over LLM-based extraction:**
- **Fast** — runs locally, no API calls needed
- **Deterministic** — same input always gives same output
- **Free** — no token costs
- **Good enough** — for key term identification in study material, it does the job well

---

### 🔐 python-dotenv — Environment Variable Management
**What it does:** Loads variables from a `.env` file into the environment so API keys stay out of the source code.

**Why:** Never hardcode API keys. The `.env` file is git-ignored, so keys never end up in the repository.

---

### 🖥️ Streamlit — Web UI (Coming Soon)
**What it does:** Turns Python scripts into interactive web apps with minimal code.

**Why Streamlit:**
- Dead simple — text inputs, buttons, file uploaders, and tabs with almost no boilerplate
- No HTML/CSS/JS knowledge needed
- Built-in file upload, progress bars, and tabbed layouts
- Free deployment on Streamlit Community Cloud and Hugging Face Spaces

---

## Full Dependencies List

The project requires: streamlit, pdfplumber, newspaper3k, langchain, langchain-groq, spacy, python-dotenv, and lxml_html_clean. Plus spaCy's `en_core_web_sm` English model downloaded separately.

---

**Next:** [11-lessons-learned.md](./11-lessons-learned.md) — Bugs, mistakes, and what I learned
