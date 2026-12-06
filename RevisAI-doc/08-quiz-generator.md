# 🧪 08 — Quiz Generator (Day 13)

**Date:** October 1, 2026  
**Commit:** `3873ea6` — *Day 13: Quiz generator with structured parsing and validation*

---

## What This Module Does

Takes any text (or a summary) and generates **Multiple Choice Questions (MCQs)** with 4 options and a correct answer. Perfect for self-testing during revision.

## What I Built

**File:** `utils/quiz_generator.py`

This module has two functions — one to generate quizzes using the LLM, and one to parse the raw output into structured data.

### Part 1: Quiz Generation — `generate_quiz()`

This function sends the text to the Groq LLM with a carefully structured prompt. The prompt tells the model exactly how many questions to generate (capped at 10 maximum to prevent overly long responses) and specifies the exact format — question text, four options labeled A through D, and the correct answer letter.

The key insight here is **prompt engineering** — by giving the LLM a precise format template, the output becomes much easier to parse programmatically. Same Groq + LangChain setup as the summarizer.

### Part 2: Quiz Parser — `parse_quiz()`

This is the more interesting part. The LLM returns raw text, and I need to turn it into structured data that the UI can display properly.

The parser works by:
1. **Splitting the raw text by question markers** — looking for patterns like "Q1:", "Q2.", "Q3:" etc.
2. **For each question block**, it identifies the question text (first line), the four options (lines starting with A, B, C, or D followed by a bracket, dot, or colon), and the correct answer (line starting with "Correct")
3. **Returns a list of dictionaries** — each containing the question, its options, and the correct answer

### Why Parsing Is Tricky

LLMs don't always follow the exact format you ask for. Sometimes they use `A)`, other times `A.` or `A:`. The "Correct" line might say "Correct: B" or "Correct Answer: B" or even "correct - b" in lowercase. My regex patterns are flexible enough to handle all these variations — this robustness is important because you can't fully control how the LLM formats its response.

## The Full Pipeline

Here's how quiz generation fits into RevisAI's complete flow:

1. Extract text from PDF or URL
2. Chunk the text into smaller pieces
3. Summarize the chunks using map-reduce
4. **Generate a quiz from the summary** ← This module
5. **Parse the raw quiz into structured MCQs**
6. Display in the UI

An important design choice: I generate quizzes from the **summary** rather than the raw text. This gives better, more focused questions because the summary already contains the distilled key points.

## Testing

I ran the full pipeline end-to-end — extracted text from a research paper PDF, chunked it, summarized the first chunk, generated 5 quiz questions from the summary, then parsed them into structured format. Each parsed question showed the question text, all four options, and the correct answer with a checkmark. It worked cleanly.

## Design Decisions

- **Cap at 10 questions** — More than 10 and the LLM response becomes unreliable and harder to parse
- **Structured prompt format** — Explicit formatting instructions in the prompt dramatically reduce parsing errors
- **Regex-based parsing** — More reliable than simple string splitting for handling all the format variations LLMs produce
- **Quiz from summary, not raw text** — Summaries are already distilled to key concepts, which makes for better, more relevant questions

---

**Next:** [09-architecture.md](./09-architecture.md) — How all the pieces fit together
