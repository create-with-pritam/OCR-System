from django.contrib import admin
from .models import MedicalBill, BillItem, PolicyRule, AuditDecision, AuditLog

@admin.register(MedicalBill)
class MedicalBillAdmin(admin.ModelAdmin):
    list_display = ('id', 'employee', 'hospital_name', 'status', 'total_amount', 'uploaded_at')
    list_filter = ('status', 'uploaded_at')
    search_fields = ('employee__username', 'hospital_name')

@admin.register(BillItem)
class BillItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'bill', 'status', 'total_price')
    list_filter = ('status',)
    search_fields = ('name',)

@admin.register(PolicyRule)
class PolicyRuleAdmin(admin.ModelAdmin):
    list_display = ('keyword', 'is_active')
    search_fields = ('keyword',)

@admin.register(AuditDecision)
class AuditDecisionAdmin(admin.ModelAdmin):
    list_display = ('bill', 'auditor', 'final_amount', 'decision_date')

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'bill', 'timestamp')
    list_filter = ('timestamp', 'action')
