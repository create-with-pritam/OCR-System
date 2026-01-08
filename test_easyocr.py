import pypdfium2 as pdfium
import easyocr
import numpy as np
from PIL import Image
import re

def test_extraction(pdf_path):
    print(f"Testing extraction on: {pdf_path}")
    reader = easyocr.Reader(['en'])
    pdf = pdfium.PdfDocument(pdf_path)
    
    all_extracted_items = []
    
    for page_index in range(len(pdf)):
        print(f"Processing Page {page_index + 1}...")
        page = pdf[page_index]
        bitmap = page.render(scale=2) # Higher scale for better OCR
        pil_image = bitmap.to_pil()
        
        # Convert to numpy for EasyOCR
        img_np = np.array(pil_image)
        results = reader.readtext(img_np)
        
        # results is a list of [bbox, text, confidence]
        # Sort by Y-coordinate predominantly, then X
        results.sort(key=lambda x: (x[0][0][1], x[0][0][0]))
        
        # Group into rows (Tolerence for Y difference)
        rows = []
        if not results:
            continue
            
        current_row = [results[0]]
        for i in range(1, len(results)):
            prev_y = current_row[-1][0][0][1]
            curr_y = results[i][0][0][1]
            
            if abs(curr_y - prev_y) < 15: # 15 pixels tolerance
                current_row.append(results[i])
            else:
                rows.append(current_row)
                current_row = [results[i]]
        rows.append(current_row)
        
        print(f"Found {len(rows)} logical rows on page {page_index + 1}")
        
        # Basic print of rows to check structure
        for r in rows:
            line_text = " | ".join([item[1] for item in r])
            if re.search(r'\d+\.\d{2}', line_text):
                print(f"VAL: {line_text}")

if __name__ == "__main__":
    test_extraction("/Users/pritamkalita/Documents/Google_AntiGravity/Indian_Oil_medicalbill/Apollo Bill copy.pdf")
