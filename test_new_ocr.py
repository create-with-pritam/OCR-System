import os
import sys
import re

# Add project to path
sys.path.append(os.getcwd())

from bills.ocr_paddle import PaddleOCRService

def test_extraction():
    ocr = PaddleOCRService()
    path = '/Users/pritamkalita/Documents/Google_AntiGravity/Indian_Oil_medicalbill/media/medical_bills/2026/01/05/Apollo_Bill_7HGV1OK.pdf'
    print(f"--- Testing extraction on {path} ---")
    results = ocr.extract_text(path)
    for r in results:
        print(f"Item: {r['name']} | Price: {r['total_price']}")

if __name__ == "__main__":
    test_extraction()
