import re
from typing import List
from collections import Counter
import spacy

from utils.chunker import chunk_text

_nlp = None

def get_spacy_model():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load("en_core_web_sm")
        _nlp.max_length = 2_000_000
    return _nlp

KNOWN_TERMS_WITH_DIGITS = {"python3", "ipv4", "ipv6", "gpt4", "gpt3", "web3", "h264", "mp3", "mp4", "covid19", "area51"}

def clean_word(word: str) -> str:
    match = re.fullmatch(r"([A-Z]?[a-z]{3,})\d+", word)
    if match:
        return match.group(1)
    return word

def clean_term(term: str) -> str:
    cleaned = term.strip().strip("-–—:;,.")
    lower = cleaned.lower()
    if lower in KNOWN_TERMS_WITH_DIGITS:
        return cleaned
    cleaned = re.sub(r'\[\d+\]$', '', cleaned)
    cleaned = " ".join(clean_word(w) for w in cleaned.split())
    return cleaned.strip().strip("-–—:;,.")

def strip_references(text: str) -> str:
    pos = text.lower().rfind("references")
    if pos > len(text) // 2:
        return text[:pos]
    return text

def extract_key_terms(text: str, top_n: int = 25) -> List[dict]:
    if not isinstance(text, str) or not text.strip():
        return []
    text = strip_references(text)
    nlp = get_spacy_model()
    doc = nlp(text[:1_500_000])

    candidate_terms = []
    seen_spans = set()

    # Named Entities
    for ent in doc.ents:
        if ent.label_ in ("DATE", "TIME", "PERCENT", "MONEY", "QUANTITY", "ORDINAL", "CARDINAL"):
            continue
        cleaned = clean_term(ent.text)
        if len(cleaned) > 2 and not cleaned.isnumeric():
            candidate_terms.append(cleaned)
            seen_spans.add((ent.start, ent.end))

    # Domain Noun Chunks (Academic concepts)
    for chunk in doc.noun_chunks:
        if (chunk.start, chunk.end) in seen_spans:
            continue
        root = chunk.root
        if root.pos_ in ("NOUN", "PROPN") and not root.is_stop:
            words = [token.text_with_ws for token in chunk if token.pos_ != "DET"]
            text="".join(words)
            cleaned = clean_term(text)
            if 3 < len(cleaned) < 40 and not cleaned.isnumeric():
                candidate_terms.append(cleaned)

    term_counts = Counter()
    display_forms = {}
    for term in candidate_terms:
        key = term.lower()
        term_counts[key] += 1
        if key not in display_forms or term[0].isupper():
            display_forms[key] = term

    ranked = [
        {"term": display_forms[k], "frequency": count}
        for k, count in term_counts.most_common(top_n)
    ]
    return ranked
if __name__ == "__main__":
    from utils.pdf_extractor import extract_text_from_pdf
    pdf_data = extract_text_from_pdf("data/NIST.AI.100-1.pdf")
    result = extract_key_terms(pdf_data["text"])
    for item in result:
        print(item["term"], item["frequency"])