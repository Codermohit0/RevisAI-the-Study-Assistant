import os
import time
from dotenv import load_dotenv
from typing import List, Optional, Callable
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv()

def get_llm(model_name: str = "openai/gpt-oss-20b") -> ChatGroq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set")
    return ChatGroq(model=model_name, api_key=api_key, temperature=0.3)

LENGTH_INSTRUCTIONS = {
    "short": "3-4 structured bullet points covering key ideas and arguments",
    "medium": "5-7 detailed bullet points with explanatory context and examples",
    "detailed": "10-12 detailed bullet points with explanatory context and examples"
}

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
        SystemMessage(content=f"You are an academic study assistant. Summarize the text in {instruction} for student revision. Do not invent facts."),
        HumanMessage(content=chunk)
    ]

    try:
        response = llm.invoke(messages)
        return {"summary": response.content.strip(), "error": None}
    except Exception as ex:
        return {"summary": "", "error": f"LLM error:{str(ex)}"}

def summarize_full_text(
    chunks: List[str],
    length: str = "medium",
    progress_callback: Optional[Callable[[int, int], None]] = None
) -> dict:
    if not chunks:
        return {"summary": "", "error": "No chunks provided"}

    try:
        llm = get_llm()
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
            err_str = str(res["error"])
            errors.append(f"Chunk{i+1}:{res['error']}")
            if "429" in err_str or "rate_limit" in err_str.lower():
                return {
                    "summary": "",
                    "error": "Daily or per-minute API limit reached (429/rate_limit). Please try again later.",
                    "chunk_errors": errors
                }
        elif res["summary"]:
            valid_summaries.append(res["summary"])

    if not valid_summaries:
        return {"summary": "", "error": f"All chunk summarizations failed:{'; '.join(errors)}"}

    # Hierarchical consolidation
    combined = "\n\n".join(valid_summaries)
    if len(valid_summaries) > 1:
        time.sleep(6)
        consolidation_res = summarize_chunk(combined, length=length, llm=llm)
        if consolidation_res["error"]:
            err_str = str(consolidation_res["error"])
            if "429" in err_str or "rate_limit" in err_str.lower():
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
    return {"summary": valid_summaries[0], "error": None, "chunk_errors": errors if errors else None}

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
