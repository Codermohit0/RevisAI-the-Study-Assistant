# RevisAI 📚 – The Study Assistant

RevisAI turns a PDF into study material: structured revision notes, a ranked list of key concepts, and an interactive multiple-choice quiz. Upload a document, and revise it faster.

<!-- Add the live demo link here after deploying, e.g. [Live demo](https://<your-app>.streamlit.app) -->

<!-- Add screenshots here: summary tab, key terms table, quiz -->

## Why I built it

Students revise from long PDFs: lecture notes, textbook chapters, research papers. Re-reading everything before an exam takes hours, and most summarizers are built for news articles, not for revision. RevisAI aims to give a student the core ideas, the key terms and a self-test in a few minutes.

## Features

- **PDF text extraction** with `pdfplumber`, with safe handling of blank or image-only pages
- **Adjustable chunking** (chunk size and overlap) with LangChain's `RecursiveCharacterTextSplitter`
- **Map-reduce summarization** with the Groq API: each chunk is summarized, then all partial summaries are merged into one set of revision notes with headings and bullets (short, medium or detailed)
- **Boilerplate filtering**: preface, publisher, contact details and acknowledgements are dropped from the notes
- **Key concept extraction** with spaCy (named entities and noun chunks), cleaned and ranked by frequency, shown in a table
- **Interactive quiz**: the app generates MCQs from the summary, you pick answers, then check them and see your score
- **Try the sample**: a pre-generated result you can open without uploading anything or using an API key
- **Bring your own key**: enter your free Groq API key in the sidebar
- **Friendly errors** for an invalid key and for API rate limits

## How it works

```
PDF -> extract text -> chunk -> summarize each chunk -> merge into one summary -> quiz
                  \
                   -> strip references -> key terms (spaCy)
```

1. `pdf_extractor.py` reads the PDF page by page and returns text, pages and page count.
2. `pipelinev2.py` runs extraction and chunking in one call and returns the page count and chunks.
3. `summarizer.py` summarizes each chunk (map step), skips chunks that contain only boilerplate, then merges the partial summaries (reduce step).
4. `term_extractor.py` removes the references section, finds candidate terms with spaCy, cleans footnote digits and articles, and ranks terms by frequency.
5. `quiz_generator.py` asks the LLM for MCQs based on the summary and parses them into structured questions, dropping any that are malformed.

## Tech stack

| Part | Tool |
|---|---|
| UI | Streamlit |
| PDF extraction | pdfplumber |
| Chunking and LLM client | LangChain (core, text splitters, Groq) |
| LLM | Groq API (`openai/gpt-oss-20b`) |
| Key terms | spaCy (`en_core_web_sm`), pandas |
| Packaging and deployment | Docker, Streamlit Community Cloud |

## Project structure

```
RevisAI/
├── app.py                  # Streamlit app
├── utils/
│   ├── pdf_extractor.py    # PDF -> text
│   ├── web_scraper.py      # URL -> text (newspaper3k, not in the UI yet)
│   ├── chunker.py          # text -> chunks
│   ├── pipelinev2.py       # extraction + chunking in one call
│   ├── summarizer.py       # map-reduce summaries
│   ├── term_extractor.py   # key terms
│   └── quiz_generator.py   # quiz generation and parsing
├── demo/
│   └── sample.json         # pre-generated sample result
├── tests/                  # tests that use mocks, no real API calls
├── Dockerfile
├── .dockerignore
└── requirements.txt
```

## Run it

You need a free Groq API key from [console.groq.com](https://console.groq.com). Enter it in the app's sidebar, or put it in a `.env` file for local runs.

**With Docker**

```bash
docker build -t revisai .
docker run --rm -p 8501:8501 revisai
```

Open `http://localhost:8501`.

**Without Docker (Windows PowerShell)**

```bash
git clone https://github.com/Codermohit0/RevisAI-the-Study-Assistant.git
cd RevisAI-the-Study-Assistant

python -m venv revisai_env
revisai_env\Scripts\activate

pip install -r requirements.txt
python -m streamlit run app.py
```

The spaCy model is installed through `requirements.txt`, so there is no separate download step. For local runs you can create a `.env` file with `GROQ_API_KEY=your_key_here`, which is used when the sidebar field is empty.

To run a single module on its own, use the module form from the project root, for example `python -m utils.summarizer`.

## Design decisions and challenges

- **Free-tier limits shaped the design.** The Groq free tier allows around 100 requests per day, 10 per minute and 8K tokens per minute for this model. Every chunk costs one request, so the app uses large chunks, a 20-page limit, a pause between requests, and it stops at the first rate-limit error instead of failing on every remaining chunk.
- **Quiz from the summary, not the full text.** Sending the whole document gave a "request too large" error, so the quiz is built from the much shorter summary.
- **Do not trust LLM output.** The quiz parser drops malformed questions, and the quiz prompt forbids "which is NOT" questions that can have no correct answer.
- **Noisy PDF text.** Reference lists and figure labels produced garbage terms such as reversed words, so the references section is stripped and word spacing is tuned during extraction.
- **Streamlit reruns the script on every click.** Summary, key terms and quiz are kept in `st.session_state`, and repeated clicks do not call the API again.
- **Bring your own key.** On the public demo each visitor uses their own key, so one visitor cannot use up the owner's quota.

## Known limitations

- Two-column PDFs can produce text with the columns mixed together.
- Scanned or image-only PDFs return no text (no OCR).
- PDFs are limited to 20 pages.
- Key terms can still include generic words such as "example" or "figure", and singular and plural forms may appear separately.
- The quiz is only as good as the summary: if the summary misses or distorts a detail, the quiz can too.
- Free API tiers limit how many documents can be processed per day.

## Privacy

The text of your PDF is sent to the Groq API to create the summary and quiz. Do not upload documents you are not allowed to share. Your API key is used only for the current session and is not stored by the app.

## Roadmap

- [x] PDF extraction, chunking, map-reduce summary, key terms, interactive quiz
- [x] Streamlit app with page limit, progress bar, sample result and bring-your-own-key
- [x] Docker image
- [ ] Deployment on Streamlit Community Cloud
- [ ] Retry on per-minute rate limits using the wait time from the error message
- [ ] Add the quiz to the sample result
- [ ] URL input in the UI
- [ ] Hybrid search (BM25 + embeddings with Reciprocal Rank Fusion) for an "Ask your PDF" feature

## Author

Mohit Borse – [GitHub](https://github.com/Codermohit0) · [LinkedIn](https://www.linkedin.com/in/mohit-borse)