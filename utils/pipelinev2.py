import os
import sys
from typing import List, Dict, Any, Optional

# Ensure project root is in sys.path if needed
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.pdf_extractor import extract_text_from_pdf
from utils.chunker import chunk_text

def process_pdf_to_chunks(
    pdf_path: str,
    chunk_size: int = 2000,
    chunk_overlap: int = 250
) -> Dict[str, Any]:
    """
    Extracts text from a given PDF path using pdf_extractor.py,
    then chunks the extracted text using chunker.py.

    Args:
        pdf_path (str): Path to the PDF file.
        chunk_size (int): Maximum size of each chunk.
        chunk_overlap (int): Overlap between consecutive chunks.

    Returns:
        dict: A dictionary containing extraction metadata, full text, and the generated chunks.
    """
    print(f"[*] Extracting text from PDF: {pdf_path}")
    extraction_result = extract_text_from_pdf(pdf_path)

    if "error" in extraction_result and extraction_result["error"]:
        print(f"[!] Error during extraction: {extraction_result['error']}")
        return {
            "success": False,
            "error": extraction_result["error"],
            "file_name": os.path.basename(pdf_path),
            "page_count": extraction_result.get("page_count", 0),
            "chunks": []
        }

    full_text = extraction_result.get("text", "")
    page_count = extraction_result.get("page_count", 0)

    print(f"[+] Successfully extracted text from {page_count} pages ({len(full_text)} characters).")
    print(f"[*] Chunking text (chunk_size={chunk_size}, chunk_overlap={chunk_overlap})...")

    chunks = chunk_text(full_text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    print(f"[+] Generated {len(chunks)} chunks.")

    return {
        "success": True,
        "file_name": os.path.basename(pdf_path),
        "page_count": page_count,
        "total_characters": len(full_text),
        "total_chunks": len(chunks),
        "chunks": chunks,
        "pages": extraction_result.get("pages", [])
    }

if __name__ == "__main__":
    # Example usage: Run via command line with a PDF path or default test file
    sample_pdf = sys.argv[1] if len(sys.argv) > 1 else "data/NIST.AI.100-1.pdf"

    if not os.path.exists(sample_pdf):
        print(f"[!] Sample PDF not found at '{sample_pdf}'. Please provide a valid path as an argument.")
        sys.exit(1)

    result = process_pdf_to_chunks(sample_pdf)

    if result["success"]:
        print("\n--- Pipeline Summary ---")
        print(f"File Name: {result['file_name']}")
        print(f"Total Pages: {result['page_count']}")
        print(f"Total Chunks: {result['total_chunks']}")
        if result["chunks"]:
            print(f"\nFirst Chunk Preview:\n{result['chunks'][0][:300]}...")
    else:
        print(f"\n[!] Pipeline failed: {result['error']}")