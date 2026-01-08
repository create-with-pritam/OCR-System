import os
import sys

# Add project to path
sys.path.append(os.path.join(os.getcwd(), 'config'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

from bills.ocr_paddle import PaddleOCRService

def test_extraction():
    ocr = PaddleOCRService()
    bill_path = 'media/medical_bills/2026/01/05/Apollo_Bill.pdf'
    
    if not os.path.exists(bill_path):
        # Fallback to absolute path if relative fails
        bill_path = '/Users/pritamkalita/Documents/Google_AntiGravity/Indian_Oil_medicalbill/media/medical_bills/2026/01/05/Apollo_Bill.pdf'
        
    print(f"--- Running OCR Test on: {bill_path} ---")
    results = ocr.extract_text(bill_path)
    
    print("\n[EXTRACTED ITEMS]")
    for item in results:
        print(f"Item: {item['name']} | Total: {item['total_price']}")

if __name__ == "__main__":
    test_extraction()
