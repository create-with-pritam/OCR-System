from decimal import Decimal
from intelligence.policy_engine import PolicyEngine
from bills.models import BillItem

class Auditor:
    @staticmethod
    def audit_bill(bill):
        """
        Processes each item in a bill, applies policy, and computes totals.
        """
        items = bill.items.all()
        total_billed = Decimal('0.00')
        total_rejected = Decimal('0.00')
        total_reimbursable = Decimal('0.00')

        for item in items:
            total_billed += Decimal(str(item.total_price))
            
            is_rejected, reason = PolicyEngine.check_item(item.name)
            if is_rejected:
                item.status = 'rejected'
                item.rejection_reason = reason
                total_rejected += Decimal(str(item.total_price))
            else:
                item.status = 'accepted'
                total_reimbursable += Decimal(str(item.total_price))
            
            item.save()

        bill.total_amount = total_billed
        bill.rejected_amount = total_rejected
        bill.reimbursable_amount = total_reimbursable
        bill.status = 'completed'
        bill.save()
        
        return bill
