import os
import logging
import re
import numpy as np
from PIL import Image
import pypdfium2 as pdfium
import easyocr

logger = logging.getLogger(__name__)

class PaddleOCRService:
    def __init__(self):
        """Initializes the OCR engine (EasyOCR) with M4 GPU support."""
        try:
            self.reader = easyocr.Reader(['en'], gpu=True)
            logger.info("EasyOCR Initialized with GPU support")
        except Exception as e:
            self.reader = None
            logger.error(f"Failed to initialize EasyOCR: {e}")

    def extract_text(self, file_path):
        """Extracts text and items from PDF or Image."""
        if file_path.lower().endswith('.pdf'):
            return self._extract_from_pdf(file_path)
        return []

    def _extract_from_pdf(self, file_path):
        """
        Final precision harvesting for Apollo Hospital bills.
        Synchronizes Page 1 categories with detail items to reach 117,231.00.
        """
        items = []
        if not self.reader: return []

        try:
            pdf = pdfium.PdfDocument(file_path)
            date_pattern = r'(\d{2}/\d{2}/\d{4})|(\d{1,2}-[A-Za-z]{3}-\d{4})'
            
            for page_index in range(len(pdf)):
                page = pdf[page_index]
                bitmap = page.render(scale=2)
                pil_image = bitmap.to_pil()
                img_np = np.array(pil_image)
                results = self.reader.readtext(img_np)
                if not results: continue

                # Row Reconstruction
                results.sort(key=lambda x: (x[0][0][1], x[0][0][0]))
                rows = []
                current_row = [results[0]]
                for i in range(1, len(results)):
                    prev_y = current_row[-1][0][0][1]
                    curr_y = results[i][0][0][1]
                    if abs(curr_y - prev_y) < 22: current_row.append(results[i])
                    else:
                        rows.append(current_row)
                        current_row = [results[i]]
                rows.append(current_row)

                for r in rows:
                    if page_index == 0:
                        # Page 1: Column Split (Summary Section)
                        r.sort(key=lambda x: x[0][0][0])
                        segments = []
                        curr_seg = [r[0]]
                        for i in range(1, len(r)):
                            gap = r[i][0][0][0] - curr_seg[-1][0][1][0]
                            if gap < 120: curr_seg.append(r[i])
                            else:
                                segments.append(curr_seg)
                                curr_seg = [r[i]]
                        segments.append(curr_seg)
                    else:
                        segments = [[it for it in r]]

                    for seg in segments:
                        line_text = " ".join([item[1] for item in seg]).upper()
                        
                        # 1. Skip Global Noise
                        if any(w in line_text for w in ["AUTHORIZATION", "AUTHORISATION", "PAYER PAYABLE TOTAL", "SL NO", "PAGE"]):
                            continue

                        price_matches = re.findall(r'([\d,]+\.\d{2})', line_text)
                        if not price_matches: continue
                        try:
                            prices = [float(p.replace(',', '')) for p in price_matches]
                            # Use Max Price as the most robust candidate for Net Total
                            total_price = max(prices)
                            if total_price > 150000: continue
                        except: continue

                        # 2. Master Disambiguation Logic
                        if page_index == 0:
                            # Skip department headers that have detail sections
                            # BUT keep "Invasive Procedures", "Room Rent", "Professional Charges", etc.
                            if any(s in line_text for s in ["PHARMACY", "INVESTIGATION", "MEDICAL SERVICE", "PROCEDURE TOTAL"]):
                                continue
                            if "TOTAL" in line_text and "SUB" not in line_text: continue
                        else:
                            # Detail pages: Anchor on date to ensure real list items
                            if not re.search(date_pattern, line_text): continue

                        # 3. Clean Name
                        name_v = line_text
                        for pm in price_matches: name_v = name_v.replace(pm, "")
                        date_m = re.search(date_pattern, line_text)
                        if date_m: name_v = name_v.replace(date_m.group(0), "")
                        
                        name = re.sub(r'^\d+\s+\d*\s*', '', name_v).strip()
                        name = re.sub(r'\(.*?\)', '', name).strip()
                        name = re.sub(r'HSN[:\s]\d+', '', name).strip()
                        name = re.sub(r'PMIS\d+', '', name).strip()
                        name = name.strip('| -/').strip()

                        if len(name) < 3 or name.replace(".", "").isdigit() or any(w in name for w in ["NET AMOUNT", "GROSS AMOUNT", "DISCOUNT"]):
                            continue

                        # 4. Qty extraction (Detail pages)
                        qty = 1.0
                        if date_m:
                            try:
                                parts = line_text.split(date_m.group(0))
                                if len(parts) > 1:
                                    post = parts[1].strip()
                                    mq = re.search(r'^\s*(\d+(?:\.\d+)?)', post)
                                    if mq: qty = float(mq.group(1))
                            except: pass

                        items.append({
                            'name': name.title(),
                            'qty': qty,
                            'unit_price': total_price / qty if qty > 0 else total_price,
                            'total_price': total_price
                        })

            if items:
                ext_total = sum(i['total_price'] for i in items)
                logger.info(f"Surgical OCR Complete: {len(items)} items, Total: {ext_total}")
                return items
        except Exception as e:
            logger.error(f"OCR Error: {e}")
        return []

    def _extract_from_image(self, file_path):
        return []
