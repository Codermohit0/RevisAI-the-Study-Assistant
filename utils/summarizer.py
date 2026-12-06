from langchain_groq import ChatGroq 
from dotenv import load_dotenv
import os 

load_dotenv()
MODEL_NAME ="openai/gpt-oss-20b"
llm = ChatGroq(model=MODEL_NAME,api_key=os.getenv("GROQ_API_KEY"))

def summarize_chunk (chunk,length="medium"):
    try:
        if length == "short":

            instruction = "1-2 bullet points , only core idea"
        elif length =="detailed" :
            instruction ="6-7 bullet points with same extra information"
        else :
            instruction = "3-4 bullet points "
        prompt = f"Summarize the following text in {instruction} for student revision:\n\n{chunk}"

        response = llm.invoke(prompt)
        return response.content
    except Exception as ex:
            return f"[Error summarizing chunk: {str(ex)}]"

def summarize_full_text (chunks, length="medium"):
    summarires = []

    for chunk in chunks:
         summary = summarize_chunk(chunk,length)
         summarires.append(summary)

    combined_summary = "\n".join(summarires)
    combined_summary = summarize_chunk(combined_summary,length)
    return combined_summary     

if __name__ == "__main__":
    from utils.pdf_extractor import extract_text_from_pdf
    from utils.chunker import chunk_text
   
    from utils.web_scraper import extract_text_from_url
    from utils.chunker import chunk_text
    from utils.summarizer import summarize_full_text

    url_data = extract_text_from_url("https://www.tableau.com/learn/articles/blogs-about-machine-learning-artificial-intelligence")
    chunks = chunk_text(url_data["text"])
    print("Total chunks from URL:", len(chunks))

    summary = summarize_full_text(chunks, length="medium")
    print(summary)
    
    """pdf_data = extract_text_from_pdf("data/research_paper.pdf")
    chunks = chunk_text(pdf_data["text"])
    
    print("Total chunks:", len(chunks))
    print("Original chunk:\n", chunks[0])
    
    summary = summarize_chunk (chunks[0])
    print("\nSummary:\n", summary)

    full_summary = summarize_full_text(chunks[:5])
    print("\n--- Combined Summary (first 5 chunks) ---\n")
    print(full_summary)

    print("\n--- Short Summary ---\n")
    print(summarize_chunk(chunks[0], length="short"))
    
    print("\n--- Detailed Summary ---\n")
    print(summarize_chunk(chunks[0], length="detailed"))
    
    print("\n---  medium Summary (Full Text, first 5 chunks) ---")
    result = summarize_full_text(chunks[:5], length="medium")
    print(result)"""