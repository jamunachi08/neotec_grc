import frappe
from frappe.model.document import Document


class GRCAISystem(Document):
    def validate(self):
        if self.lifecycle == "Production" and self.risk_tier in ("Unclassified", "Prohibited"):
            frappe.throw("Unclassified or prohibited AI systems cannot be in Production.")
