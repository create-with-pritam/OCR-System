from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os
from django.conf import settings

class ReportGenerator:
    @staticmethod
    def generate_audit_report(bill, output_path):
        """
        Generates a professional medical reimbursement audit report in .docx format.
        """
        doc = Document()
        
        # Title
        title = doc.add_heading('Medical Reimbursement Audit Report', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Metadata Section
        doc.add_heading('Claim Information', level=1)
        table = doc.add_table(rows=4, cols=2)
        table.cell(0, 0).text = 'Employee Name:'
        table.cell(0, 1).text = bill.employee.get_full_name() or bill.employee.username
        table.cell(1, 0).text = 'Bill ID:'
        table.cell(1, 1).text = str(bill.id)
        table.cell(2, 0).text = 'Hospital Name:'
        table.cell(2, 1).text = bill.hospital_name or "N/A"
        table.cell(3, 0).text = 'Bill Date:'
        table.cell(3, 1).text = str(bill.bill_date or "N/A")

        # Summary Section
        doc.add_heading('Financial Summary', level=1)
        summary_table = doc.add_table(rows=3, cols=2)
        summary_table.cell(0, 0).text = 'Total Bill Amount:'
        summary_table.cell(0, 1).text = f"INR {bill.total_amount}"
        summary_table.cell(1, 0).text = 'Total Rejected Amount:'
        summary_table.cell(1, 1).text = f"INR {bill.rejected_amount}"
        summary_table.cell(2, 0).text = 'Total Reimbursable Amount:'
        summary_table.cell(2, 1).text = f"INR {bill.reimbursable_amount}"

        # Accepted Items
        doc.add_heading('Accepted Items', level=2)
        accepted_items = bill.items.filter(status='accepted')
        if accepted_items.exists():
            table = doc.add_table(rows=1, cols=4)
            table.style = 'Table Grid'
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = 'Item Name'
            hdr_cells[1].text = 'Qty'
            hdr_cells[2].text = 'Unit Price'
            hdr_cells[3].text = 'Total'
            
            for item in accepted_items:
                row_cells = table.add_row().cells
                row_cells[0].text = item.name
                row_cells[1].text = str(item.quantity)
                row_cells[2].text = str(item.unit_price)
                row_cells[3].text = str(item.total_price)
        else:
            doc.add_paragraph("No accepted items.")

        # Rejected Items
        doc.add_heading('Rejected Items', level=2)
        rejected_items = bill.items.filter(status='rejected')
        if rejected_items.exists():
            table = doc.add_table(rows=1, cols=3)
            table.style = 'Table Grid'
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = 'Item Name'
            hdr_cells[1].text = 'Total Price'
            hdr_cells[2].text = 'Rejection Reason'
            
            for item in rejected_items:
                row_cells = table.add_row().cells
                row_cells[0].text = item.name
                row_cells[1].text = str(item.total_price)
                row_cells[2].text = item.rejection_reason or "Policy Violation"
        else:
            doc.add_paragraph("No rejected items.")

        # Footer
        doc.add_paragraph("\n")
        footer_para = doc.add_paragraph("Disclaimer: This is an AI-generated audit report based on company policy.")
        footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        doc.save(output_path)
        return output_path
