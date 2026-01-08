from fuzzywuzzy import fuzz
from fuzzywuzzy import process
from bills.models import PolicyRule

class PolicyEngine:
    DEFAULT_ITEMS = [
        "Handrub", "Sanitizer", "Glass", "Gargle", "Betadine Gargle",
        "Cotton", "Betadine Ointment", "Underpads", "Gloves",
        "Body Cleansing Wipes", "Surgiwear", "Pads", "Mask",
        "Plain Sheet", "Surgical Blades", "ECG Electrodes"
    ]

    REJECTION_REASON = "Non-reimbursable item as per company medical policy"

    @classmethod
    def get_keywords(cls):
        try:
            db_rules = list(PolicyRule.objects.filter(is_active=True).values_list('keyword', flat=True))
            return db_rules if db_rules else cls.DEFAULT_ITEMS
        except:
            return cls.DEFAULT_ITEMS

    @classmethod
    def check_item(cls, item_name):
        """
        Returns (is_rejected, reason)
        """
        item_name_lower = item_name.lower().strip()
        keywords = cls.get_keywords()
        
        # 1. Exact/Partial matching
        for non_rem in keywords:
            non_rem_lower = non_rem.lower()
            if non_rem_lower in item_name_lower or item_name_lower in non_rem_lower:
                return True, cls.REJECTION_REASON

        # 2. Fuzzy matching
        highest = process.extractOne(item_name_lower, [x.lower() for x in keywords], scorer=fuzz.partial_ratio)
        if highest and highest[1] > 85:  # Threshold for fuzzy matching
            return True, cls.REJECTION_REASON

        return False, None
