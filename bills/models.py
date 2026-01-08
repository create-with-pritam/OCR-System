from django.db import models
from django.conf import settings

class MedicalBill(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    )
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bills')
    file = models.FileField(upload_to='medical_bills/%Y/%m/%d/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    hospital_name = models.CharField(max_length=255, blank=True, null=True)
    bill_date = models.DateField(blank=True, null=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    reimbursable_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    rejected_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Bill {self.id} - {self.employee.username}"

class BillItem(models.Model):
    STATUS_CHOICES = (
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    )
    bill = models.ForeignKey(MedicalBill, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=255)
    quantity = models.FloatField(default=1.0)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='accepted')
    rejection_reason = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.status})"

class PolicyRule(models.Model):
    keyword = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.keyword

class AuditDecision(models.Model):
    bill = models.OneToOneField(MedicalBill, on_delete=models.CASCADE, related_name='decision')
    auditor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    final_amount = models.DecimalField(max_digits=12, decimal_places=2)
    decision_date = models.DateTimeField(auto_now_add=True)
    comments = models.TextField(blank=True)

class AuditLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=255)
    bill = models.ForeignKey(MedicalBill, on_delete=models.SET_NULL, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user} - {self.action} at {self.timestamp}"

class ReimbursementSummary(models.Model):
    bill = models.OneToOneField(MedicalBill, on_delete=models.CASCADE, related_name='summary')
    computation_logic = models.TextField()
    policy_reference = models.TextField()
    disclaimer = models.TextField(default="Audit performed by AI Policy Engine.")

class Report(models.Model):
    bill = models.ForeignKey(MedicalBill, on_delete=models.CASCADE, related_name='reports')
    file = models.FileField(upload_to='reports/%Y/%m/%d/')
    generated_at = models.DateTimeField(auto_now_add=True)
    report_type = models.CharField(max_length=10, default='DOCX')
