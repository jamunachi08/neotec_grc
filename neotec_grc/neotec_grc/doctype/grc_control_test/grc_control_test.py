import frappe
from frappe.model.document import Document


class GRCControlTest(Document):
    def validate(self):
        if self.reviewed_by:
            if self.reviewed_by != frappe.session.user or self.reviewed_by == self.tester:
                frappe.throw("The reviewer must sign off personally and cannot be the tester.")

    def on_update(self):
        if self.reviewed_by:
            frappe.db.set_value("GRC Control", self.control, "status", self.operating_result)
