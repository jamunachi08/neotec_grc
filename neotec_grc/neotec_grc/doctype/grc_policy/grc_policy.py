import frappe
from frappe.model.document import Document
from frappe.utils import today

class GRCPolicy(Document):
    def validate(self):
        if self.status == "Approved" and self.has_value_changed("status"):
            if self.approver != frappe.session.user or "GRC Manager" not in frappe.get_roles():
                frappe.throw("The named approver, with the GRC Manager role, must approve.")
            self.approval_date = today()
