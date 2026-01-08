from django.db import models
from django.conf import settings
from bills.models import MedicalBill

class BillQuestion(models.Model):
    bill = models.ForeignKey(MedicalBill, on_delete=models.CASCADE, related_name='questions')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    question_text = models.TextField()
    answer_text = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"Q on Bill #{self.bill.id} by {self.user.username}"
