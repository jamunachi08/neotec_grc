import frappe
from frappe.model.document import Document


class GRCAction(Document):
    def validate(self):
        if self.verified_by and (self.verified_by != frappe.session.user or self.verified_by == self.action_owner):
            if self.has_value_changed("verified_by"):
                frappe.throw("Verify as yourself; owners cannot verify their own action.")
        if self.status == "Completed" and not (self.evidence and self.verified_by):
            frappe.throw("Completion needs evidence and independent verification.")
