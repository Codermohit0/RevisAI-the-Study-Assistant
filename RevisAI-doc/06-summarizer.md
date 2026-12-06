# 📝 06 — Summarizer (Days 10-11)

**Dates:** August 30 – September 6, 2026  
**Commits:**
- `1d6f514` — *Map-reduce summarization pipeline complete*
- `41907c9` — *Day 11: Added length control (short/medium/detailed) and two-pass summarization for final consolidation*

---

## The Big Picture: Map-Reduce Summarization

This is the heart of RevisAI. The strategy works like this:

1. **Split** the full text into smaller chunks
2. **MAP** — Summarize each chunk independently using the LLM
3. **Join** — Combine all individual summaries into one text block
4. **REDUCE** — Run the combined text through the LLM again for a coherent final summary

This is called **two-pass summarization**. Without the second pass, you'd just get a disconnected list of bullet points from different chunks. The second pass finds the common themes and produces a unified, readable summary.

## What I Built

**File:** `utils/summarizer.py`

This module has two main functions:

### LLM Setup

I'm using **Groq's LLM API** through LangChain with the `openai/gpt-oss-20b` model. Groq gives free access and runs inference extremely fast thanks to their custom LPU hardware. The API key is loaded from the `.env` file using `python-dotenv`.

### Single Chunk Summarizer — `summarize_chunk()`

Takes one chunk of text and a length setting, then asks the LLM to summarize it in bullet-point format for student revision. The prompt is tailored to the chosen length:

| Setting | What the LLM is told | Use Case |
|---------|---------------------|----------|
| `short` | 1-2 bullet points, only core idea | Quick revision, last-minute review |
| `medium` | 3-4 bullet points | Standard study session |
| `detailed` | 6-7 bullet points with extra information | Deep understanding, first-time reading |

The function also has error handling — if the LLM call fails for any reason, it returns an error message string instead of crashing the entire pipeline.

### Full Text Summarizer — `summarize_full_text()`

Takes a list of chunks and runs the two-pass map-reduce process:
1. Loops through all chunks and summarizes each one individually (first pass)
2. Joins all summaries together into one combined text
3. Runs the combined text through the summarizer again (second pass) to produce the final coherent summary

## Testing: PDF + URL Sources

I tested the summarizer with both PDF and URL inputs to verify the full pipeline works end-to-end. I extracted text from a web article about machine learning, chunked it, and ran it through the summarizer at different length settings. Then I did the same with a research paper PDF.

Both sources produced clean, readable summaries — which proves the modular design works. The summarizer doesn't care whether the text came from a PDF or a URL because both extractors return the same dictionary format.

## Why Groq + LangChain?

| Option | Pros | Cons |
|--------|------|------|
| OpenAI API | Best quality | Costs money |
| Hugging Face BART (local) | Free, runs locally | Slower, lower quality for long text |
| Groq API | Free, extremely fast | Limited model selection |
| Groq + LangChain | Free, fast, clean integration | Depends on external API |

For a student project, **Groq is perfect** — free tier, fast responses, and LangChain makes the integration clean and maintainable.

---

**Next:** [07-term-extractor.md](./07-term-extractor.md) — Extracting key terms with spaCy NER
