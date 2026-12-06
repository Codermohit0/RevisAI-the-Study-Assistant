from utils.pdf_extractor import extract_text_from_pdf
from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_text(text):
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100
    )
    chunks=text_splitter.split_text(text)
    return chunks

if __name__ == "__main__":
    pdf_data = extract_text_from_pdf("data/Hands-On_Machine_Learning.pdf")
    result = chunk_text(pdf_data["text"])
    print("Number of chunks:", len(result))
    print("First chunk:", result[0])
    print("Second chunk:", result[1])