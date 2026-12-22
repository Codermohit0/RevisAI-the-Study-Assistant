import unittest
import os
from utils.pdf_extractor import extract_text_from_pdf

class TestPDFExtractor(unittest.TestCase):
    def test_extract_text(self):
        # Using a small dummy PDF if available or skipping if not
        # Since I cannot see external files easily, I will attempt to verify
        # the structure of the return

        # We need a PDF file to test. Let's see if we can find any.
        pdf_files = [f for f in os.listdir('.') if f.endswith('.pdf')]
        if not pdf_files:
            # Check a likely subdirectory if it exists
            if os.path.exists('data'):
                pdf_files = [os.path.join('data', f) for f in os.listdir('data') if f.endswith('.pdf')]

        if pdf_files:
            pdf_path = pdf_files[0]
            result = extract_text_from_pdf(pdf_path)
            self.assertIsInstance(result, dict)
            self.assertIn("text", result)
            self.assertIsInstance(result["text"], str)
        else:
            self.skipTest("No PDF files found to test.")

if __name__ == '__main__':
    unittest.main()
