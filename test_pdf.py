import pdfplumber
import re

def test_pdf():
    path = '/Users/pritamkalita/Documents/Google_AntiGravity/Indian_Oil_medicalbill/media/medical_bills/2026/01/05/Apollo_Bill_7HGV1OK.pdf'
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                print(f"--- Page {page.page_number} ---")
                print(text[:500])

if __name__ == "__main__":
    test_pdf()
