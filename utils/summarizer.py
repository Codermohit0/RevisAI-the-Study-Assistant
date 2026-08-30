from langchain_groq import ChatGroq 
from dotenv import load_dotenv
import os 

load_dotenv()
MODEL_NAME ="openai/gpt-oss-20b"
llm = ChatGroq(model=MODEL_NAME,api_key=os.getenv("GROQ_API_KEY"))

def summarize_chunk (chunk):
    try:
        prompt = f"Summarize the following text in 3-4 bullet points for student revision:\n\n{chunk}"

        response = llm.invoke(prompt)
        return response.content
    except Exception as ex:
            return f"[Error summarizing chunk: {str(ex)}]"

def summarize_full_text (chunks):
    summarires = []

    for chunk in chunks:
         summary = summarize_chunk(chunk)
         summarires.append(summary)

    combined_summary = "\n".join(summarires)
    return combined_summary

if __name__ == "__main__":
    from utils.pdf_extractor import extract_text_from_pdf
    from utils.chunker import chunk_text
    
    pdf_data = extract_text_from_pdf("data/research_paper.pdf")
    chunks = chunk_text(pdf_data["text"])
    
    print("Total chunks:", len(chunks))
    print("Original chunk:\n", chunks[0])
    
    summary = summarize_chunk (chunks[0])
    print("\nSummary:\n", summary)

    full_summary = summarize_full_text(chunks[:5])
    print("\n--- Combined Summary (first 5 chunks) ---\n")
    print(full_summary)