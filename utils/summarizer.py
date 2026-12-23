import os
import time
from dotenv import load_dotenv
from typing import List, Optional, Callable
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv()

SKIP_MARKER = "SKIP"

def get_llm(model_name: str = "openai/gpt-oss-20b", api_key: Optional[str] = None) -> ChatGroq:
    api_key = api_key or os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set")
    return ChatGroq(model=model_name, api_key=api_key, temperature=0.3)

# Size of each chunk summary (map step)
LENGTH_INSTRUCTIONS = {
    "short": "3-4 structured bullet points covering key ideas and arguments",
    "medium": "5-7 detailed bullet points with explanatory context and examples",
    "detailed": "10-12 detailed bullet points with explanatory context and examples"
}

# Size of the final merged notes (reduce step)
CONSOLIDATION_LENGTH = {
    "short": "3-4 headings with 1-2 bullet points each",
    "medium": "4-6 headings with 2-4 bullet points each",
    "detailed": "6-8 headings with 3-5 bullet points each"
}

CHUNK_SYSTEM = """You are an academic study assistant. Summarize the text in {size_instruction} for student revision.

Rules:
- Keep only subject matter: concepts, definitions, methods, comparisons, examples and results.
- Ignore everything about the document itself: preface, author, publisher, contact details, websites, social links, acknowledgements, reviewers, errata, copyright, table of contents, and how the book is organized or who it is for.
- If the text contains only that kind of material and no subject matter, reply with exactly: SKIP
- Use only information from the text. Do not invent facts or add outside knowledge.
- Output only the bullet points, with no introduction."""

CONSOLIDATION_SYSTEM = """You are an academic study assistant. You will receive partial summaries of one document, written chunk by chunk. Merge them into one set of revision notes.

Rules:
- Keep only subject matter: concepts, definitions, methods, comparisons and examples that help a student learn the topic.
- Remove everything about the document itself: preface, author, publisher, contact details, websites and social links, acknowledgements, reviewers, errata, how the book is organized, who it is for.
- Merge duplicates. If the same idea appears in several partial summaries, write it once.
- Group related points under short headings (## Heading) in a logical order, with bullet points under each heading.
- Use only information from the partial summaries. Do not add outside knowledge or invent facts.
- Size: {size_instruction}
- Output only the notes, with no introduction and no closing remarks."""


def _is_rate_limit(error_text: str) -> bool:
    text = str(error_text).lower()
    return "429" in text or "rate_limit" in text


def _is_invalid_api_key(error_text: str) -> bool:
    text = str(error_text).lower()
    return "invalid_api_key" in text or "error code: 401" in text or "401" in text


def summarize_chunk(chunk: str, length: str = "medium", llm: Optional[ChatGroq] = None) -> dict:
    if not chunk.strip():
        return {"summary": "", "error": None}

    length_clean = length.lower().strip()
    instruction = LENGTH_INSTRUCTIONS.get(length_clean, LENGTH_INSTRUCTIONS["medium"])

    if llm is None:
        try:
            llm = get_llm()
        except Exception as e:
            return {"summary": "", "error": str(e)}

    messages = [
        SystemMessage(content=CHUNK_SYSTEM.format(size_instruction=instruction)),
        HumanMessage(content=chunk)
    ]

    try:
        response = llm.invoke(messages)
        summary = response.content.strip()
        # Chunk had only boilerplate (preface, publisher, contact...), so drop it
        if summary.upper().strip(" .") == SKIP_MARKER:
            return {"summary": "", "error": None}
        return {"summary": summary, "error": None}
    except Exception as ex:
        return {"summary": "", "error": f"LLM error:{str(ex)}"}


def consolidate_summaries(combined: str, length: str = "medium", llm: Optional[ChatGroq] = None) -> dict:
    length_clean = length.lower().strip()
    size = CONSOLIDATION_LENGTH.get(length_clean, CONSOLIDATION_LENGTH["medium"])

    if llm is None:
        try:
            llm = get_llm()
        except Exception as e:
            return {"summary": "", "error": str(e)}

    messages = [
        SystemMessage(content=CONSOLIDATION_SYSTEM.format(size_instruction=size)),
        HumanMessage(content=combined)
    ]

    try:
        response = llm.invoke(messages)
        return {"summary": response.content.strip(), "error": None}
    except Exception as ex:
        return {"summary": "", "error": f"LLM error:{str(ex)}"}


def summarize_full_text(
    chunks: List[str],
    length: str = "medium",
    progress_callback: Optional[Callable[[int, int], None]] = None,
    api_key: Optional[str] = None
) -> dict:
    if not chunks:
        return {"summary": "", "error": "No chunks provided"}

    try:
        llm = get_llm(api_key=api_key)
    except Exception as e:
        return {"summary": "", "error": str(e)}

    valid_summaries = []
    errors = []

    for i, chunk in enumerate(chunks):
        if i > 0:
            time.sleep(6)

        res = summarize_chunk(chunk, length=length, llm=llm)

        if progress_callback:
            try:
                progress_callback(i + 1, len(chunks))
            except Exception:
                pass

        if res["error"]:
            errors.append(f"Chunk{i+1}:{res['error']}")
            if _is_rate_limit(res["error"]):
                return {
                    "summary": "",
                    "error": "Daily or per-minute API limit reached (429/rate_limit). Please try again later.",
                    "chunk_errors": errors
                }
            if _is_invalid_api_key(res["error"]):
                return {
                    "summary": "",
                    "error": res["error"],
                    "chunk_errors": errors
                }
        elif res["summary"]:
            valid_summaries.append(res["summary"])

    if not valid_summaries:
        if errors:
            return {"summary": "", "error": f"All chunk summarizations failed:{'; '.join(errors)}"}
        return {"summary": "", "error": "No study content found in this document."}

    combined = "\n\n".join(valid_summaries)

    # Single summary: nothing to merge
    if len(valid_summaries) == 1:
        return {"summary": valid_summaries[0], "error": None, "chunk_errors": errors if errors else None}

    # Merge all chunk summaries into one set of revision notes
    time.sleep(6)
    consolidation_res = consolidate_summaries(combined, length=length, llm=llm)
    if consolidation_res["error"] and _is_rate_limit(consolidation_res["error"]):
        return {
            "summary": "",
            "error": "Daily or per-minute API limit reached (429/rate_limit). Please try again later.",
            "chunk_errors": errors if errors else [consolidation_res["error"]]
        }
    return {
        "summary": consolidation_res["summary"] or combined,
        "error": consolidation_res["error"],
        "chunk_errors": errors if errors else None
    }


if __name__ == "__main__":
    from utils.chunker import chunk_text
    from utils.web_scraper import extract_text_from_url

    url_data = extract_text_from_url("https://en.wikipedia.org/wiki/Artificial_intelligence")
    print("Scraper error:", url_data.get("error"))
    print("Title:", url_data.get("title"))
    print("Total characters:", len(url_data["text"]))
    print("First 300 characters:", url_data["text"][:300])
    chunks = chunk_text(url_data["text"])
    print("Total chunks from URL:", len(chunks))

    summary = summarize_full_text(chunks, length="medium")
    print(summary["summary"])