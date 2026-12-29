import frappe
from frappe.model.document import Document


class GRCFinding(Document):
    def validate(self):
        if self.status == "Closed" and not self.closure_evidence:
            frappe.throw("Closure evidence is required to close a finding.")
