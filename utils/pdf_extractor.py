import os
import pdfplumber

def extract_text_from_pdf(file_path: str) -> dict:
    if not os.path.exists(file_path):
        return {"error": f"File not found: {file_path}", "text": "", "pages": [], "page_count": 0}
    try:
        pages = []
        with pdfplumber.open(file_path) as pdf:
            page_count = len(pdf.pages)
            for i, page in enumerate(pdf.pages, start=1):
                text = (page.extract_text(x_tolerance=1) or "").strip()
                if text:
                    pages.append({"page": i, "text": text})

        if not pages:
            return {
                "error": "No selectable text found. This may be a scanned or image-only PDF.",
                "text": "", "pages": [], "page_count": page_count,
            }

        full_text = "\n\n".join(p["text"] for p in pages)
        return {
            "text": full_text,
            "pages": pages,  
            "page_count": page_count,
            "file_name": os.path.basename(file_path),
        }
    except Exception as e:
        return {"error": f"Failed to parse PDF: {e}", "text": "", "pages": [], "page_count": 0}


if __name__ == "__main__":
    result = extract_text_from_pdf("D:\\RevisAI\\data\\arXiv.pdf")
    print (result["text"][:1500])
    print(type(result))