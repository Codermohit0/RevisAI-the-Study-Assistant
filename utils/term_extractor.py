import spacy
import re

nlp = spacy.load("en_core_web_sm")

def extract_key_terms(text):
    text_doc = nlp(text)
    entities = text_doc.ents

    number_pattern = re.compile(r'^[\d\s,.\-\+\/%:\[\]\(\)–—]+$')

    trailing_digits = re.compile(r'(\D+?)\d+$')

    key_term = []
    for entity in entities :
        cleaned = entity.text.strip()
        if not number_pattern.match(cleaned):
            # Remove trailing numbers from words like "learning1" -> "learning"
            cleaned = trailing_digits.sub(r'\1', cleaned)
            key_term.append(cleaned)

    key_term = list(set(key_term))

    return key_term


if __name__ == "__main__":
    from utils.pdf_extractor import extract_text_from_pdf
    
    pdf_data = extract_text_from_pdf("data/research_paper.pdf")
    terms = extract_key_terms(pdf_data["text"][:2000])
    
    print("Total terms found:", len(terms))
    print(terms)
