from utils.pdf_extractor import extract_text_from_pdf
from utils.web_scraper import extract_text_from_url

if __name__ == "__main__":
    pdf_result = extract_text_from_pdf("data/Hands-On_Machine_Learning.pdf")
    print("PDF Result Type:", type(pdf_result))
    print(pdf_result["text"][:200])

    url_result = extract_text_from_url("https://en.wikipedia.org/wiki/Artificial_intelligence")
    print("URL Result Type:", type(url_result))
    print(url_result["text"][:200])