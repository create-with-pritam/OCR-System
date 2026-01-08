# Indian Oil Medical Bill Auditing System

A Django-powered platform for automated auditing of medical reimbursement claims.

## Tech Stack
- **Backend:** Django 6.0
- **OCR:** PaddleOCR (Integrated via Service Layer)
- **Policy Engine:** Fuzzy Matching (FuzzyWuzzy)
- **Reports:** python-docx (.docx generation)
- **Frontend:** Bootstrap 5

## Features
- **Employee Portal:** Upload bills, view audit results, download reports.
- **Admin Portal:** View all claims, verify OCR output, manage policies.
- **Policy Intelligence:** Automatically rejects non-reimbursable items (Gloves, Sanitizers, etc.).
- **Auto-Reports:** Generates professional .docx audit summaries.

## Setup Instructions
1. **Clone & Setup Venv:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Database Setup:**
   ```bash
   python manage.py migrate
   ```
3. **Run Server:**
   ```bash
   python manage.py runserver
   ```
4. **Login:**
   - Admin: `admin` / `admin123`
   - Employee: Create via Admin Panel or Shell.

## Policy Rules
The system strictly rejects: Handrub, Sanitizer, Glass, Gargle, Betadine Gargle, Cotton, Betadine Ointment, Underpads, Gloves, Body Cleansing Wipes, Surgiwear, Pads, Mask, Plain Sheet, Surgical Blades, ECG Electrodes.
