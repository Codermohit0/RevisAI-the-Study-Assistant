# ✂️ 05 — Text Chunker (Day 9)

**Date:** July 31, 2026  
**Commit:** `f99a8f5` — *Day 9: Text chunker built using LangChain RecursiveCharacterTextSplitter, verified overlap*

---

## Why Chunking Is Needed

LLMs have **token limits** — you can't just dump an entire 200-page PDF into a single prompt. Even if you could, the model would lose focus and produce a poor summary.

The solution: **split the text into smaller chunks**, summarize each one individually, then combine the summaries. This is the **map-reduce** pattern.

## What I Built

**File:** `utils/chunker.py`

I wrote a function called `chunk_text()` that takes a long text string and splits it into a list of smaller chunks using LangChain's `RecursiveCharacterTextSplitter`.

### How It Works

1. Uses LangChain's `RecursiveCharacterTextSplitter` — a smart text splitter
2. Each chunk is about **800 characters** (~200 tokens, well within LLM limits)
3. There's a **100-character overlap** between adjacent chunks so context isn't lost at boundaries
4. The splitter uses a **recursive strategy** — it tries to split by paragraphs first, then sentences, then words, then characters. This keeps logical units together instead of cutting in the middle of a sentence

### Why Overlap Matters

Without overlap, sentences at chunk boundaries get cut in half — the end of one thought lands in chunk 1 and the beginning of the next thought starts chunk 2. With 100-character overlap, chunk 2 starts with the end of chunk 1, preserving the full context.

### Why 800 Characters?

| Chunk Size | Pros | Cons |
|------------|------|------|
| 200 chars | Very focused summaries | Too many chunks, slow |
| 800 chars | Good balance of context and speed | — |
| 2000 chars | Fewer chunks, faster | Less focused, might hit token limits |

I tested several sizes and 800 gave the best trade-off between summary quality and processing time.

### Testing

I tested by running the chunker on a large ML textbook PDF and verified:
- The total number of chunks was reasonable for the document size
- The overlap worked correctly by comparing the end of chunk N with the start of chunk N+1
- No chunks were empty or malformed

## Key Design Decision

I used **LangChain's splitter** instead of building my own because:
- It handles edge cases (empty splits, unicode, etc.)
- The recursive strategy preserves paragraph and sentence boundaries
- It's the industry standard for LLM text processing
- Less code means fewer bugs

---

**Next:** [06-summarizer.md](./06-summarizer.md) — Building the map-reduce summarization pipeline
