from typing import List, Optional
from utils.pdf_extractor import extract_text_from_pdf
from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_text(text: Optional[str], chunk_size: int = 2000, chunk_overlap: int = 250) -> List[str]:
    if not isinstance(text, str) or not text.strip():
        return []

    if chunk_overlap >= chunk_size:
        chunk_overlap = max(0, chunk_size // 4)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    return splitter.split_text(text)

if __name__ == "__main__":
    pdf_data = extract_text_from_pdf("data/NIST.AI.100-1.pdf")
    result = chunk_text(pdf_data["text"])
    print("Number of chunks:", len(result))
    print("First chunk:", result[0])
    print("Second chunk:", result[1])