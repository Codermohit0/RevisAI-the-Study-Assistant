# 🔑 07 — Key Term Extractor (Day 12)

**Date:** September 26, 2026  
**Commit:** `239d876` — *Day 12: Key term extraction with spaCy NER, regex-based cleaning for citations and trailing digits*

---

## What This Module Does

Automatically extracts **important terms** from text — names, concepts, organizations, technologies — using Named Entity Recognition (NER). When you're revising, knowing the key terms is half the battle.

## What I Built

**File:** `utils/term_extractor.py`

A function called `extract_key_terms()` that takes a text string and returns a list of unique, cleaned key terms.

## How It Works — Step by Step

### Step 1: Load spaCy Model

I load spaCy's small English model (`en_core_web_sm`) which can recognize entities like people names, organizations, countries, dates, and products.

### Step 2: Extract Named Entities

spaCy processes the text and identifies all named entities — things like "Machine Learning", "Python", "TensorFlow", "Google", etc. Each entity has a label telling you what kind of entity it is (person, organization, location, etc.).

### Step 3: Clean Up the Results

This is where I spent most of my time. Raw NER output is messy — I had to fix two main problems:

**Problem 1: Pure numbers detected as entities**

Things like "2024", "42.5%", and "100,000" were being picked up as entities. These aren't useful key terms for revision! I wrote a regex pattern that matches strings made up entirely of digits, spaces, and math symbols, and filtered those out.

**Problem 2: Citation numbers stuck to terms**

PDF text extraction often picks up footnote/citation numbers at the end of terms — so you get "Machine Learning42" or "Neural Networks17" instead of the clean term. I wrote another regex pattern that detects and strips trailing digits from the end of terms.

### Step 4: Deduplicate

The same term might appear multiple times in the text. I convert the list to a set and back to remove duplicates, so each key term appears only once in the output.

## Testing

I tested it on the first 2000 characters of a research paper PDF. The extractor found around 23 unique key terms — technical concepts, author names, and framework names. After the regex cleaning, the results were much cleaner than the raw spaCy output.

## Why spaCy Instead of an LLM?

| Approach | Pros | Cons |
|----------|------|------|
| LLM (Groq) | Can understand context deeply | Slower, costs tokens, inconsistent output |
| spaCy NER | Fast, free, deterministic | Misses some domain-specific terms |
| KeyBERT | Good keyword extraction | Heavier dependency, less entity-focused |

For key term extraction, **spaCy wins** because:
- It's **fast** — processes text locally, no API calls needed
- It's **deterministic** — same input always produces the same output (unlike LLMs which vary)
- It's **free** — no token costs at all
- The results are **good enough** for revision flashcards and term lists

---

**Next:** [08-quiz-generator.md](./08-quiz-generator.md) — Auto-generating MCQ quizzes
