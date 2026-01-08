from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, authenticate
from .models import MedicalBill, BillItem
from reconciliation.auditor import Auditor
from bills.ocr_paddle import PaddleOCRService
from reports.generator import ReportGenerator
import os
from django.conf import settings
from decimal import Decimal

def is_admin(user):
    return user.is_authenticated and user.role == 'admin'

def is_employee(user):
    return user.is_authenticated and user.role == 'employee'

@login_required
def dashboard_redirect(request):
    if request.user.is_admin():
        return redirect('admin_dashboard')
    return redirect('employee_dashboard')

@login_required
@user_passes_test(is_employee)
def employee_dashboard(request):
    bills = request.user.bills.all().order_by('-uploaded_at')
    return render(request, 'employee/dashboard.html', {'bills': bills})

@login_required
@user_passes_test(is_employee)
def upload_bill(request):
    if request.method == 'POST' and request.FILES.get('bill_file'):
        file = request.FILES['bill_file']
        bill = MedicalBill.objects.create(employee=request.user, file=file)
        
        # 1. OCR Step
        ocr_service = PaddleOCRService()
        items_data = ocr_service.extract_text(bill.file.path)
        
        # 2. Save Items
        for item in items_data:
            BillItem.objects.create(
                bill=bill,
                name=item['name'],
                quantity=item['qty'],
                unit_price=item['unit_price'],
                total_price=item['total_price']
            )
        
        # 3. Audit Step
        Auditor.audit_bill(bill)

        # 4. Audit Log
        from .models import AuditLog
        AuditLog.objects.create(
            user=request.user,
            action="UPLOAD_PROCESS",
            bill=bill,
            details=f"File {file.name} uploaded and processed via OCR."
        )
        
        return redirect('employee_dashboard')
    return render(request, 'employee/upload.html')

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    bills = MedicalBill.objects.all().order_by('-uploaded_at')
    return render(request, 'admin/dashboard.html', {'bills': bills})

@login_required
def view_bill(request, bill_id):
    bill = get_object_or_404(MedicalBill, id=bill_id)
    if not request.user.is_admin() and bill.employee != request.user:
        return redirect('dashboard_redirect')
    
    return render(request, 'bills/detail.html', {'bill': bill})

@login_required
def download_report(request, bill_id):
    bill = get_object_or_404(MedicalBill, id=bill_id)
    if not request.user.is_admin() and bill.employee != request.user:
        return redirect('dashboard_redirect')
    
    report_name = f"audit_report_{bill.id}.docx"
    report_path = os.path.join(settings.MEDIA_ROOT, 'reports', report_name)
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    ReportGenerator.generate_audit_report(bill, report_path)
    
    from django.http import FileResponse
    return FileResponse(open(report_path, 'rb'), as_attachment=True, filename=report_name)

@login_required
@user_passes_test(is_admin)
def override_item(request, item_id):
    item = get_object_or_404(BillItem, id=item_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['accepted', 'rejected']:
            old_status = item.status
            item.status = new_status
            if new_status == 'accepted':
                item.rejection_reason = ""
            else:
                item.rejection_reason = "Manual override by Admin"
            item.save()
            
            # Recalculate bill totals
            Auditor.audit_bill(item.bill)
            
            # Log action
            from .models import AuditLog
            AuditLog.objects.create(
                user=request.user,
                action="MANUAL_OVERRIDE",
                bill=item.bill,
                details=f"Item {item.name} status changed from {old_status} to {new_status}."
            )
            
    return redirect('view_bill', bill_id=item.bill.id)

@login_required
def ask_question(request, bill_id):
    bill = get_object_or_404(MedicalBill, id=bill_id)
    if request.method == 'POST':
        question_text = request.POST.get('question')
        from qa.models import BillQuestion
        BillQuestion.objects.create(
            bill=bill,
            user=request.user,
            question_text=question_text
        )
    return redirect('view_bill', bill_id=bill.id)
