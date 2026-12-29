import frappe
from frappe.model.document import Document
from frappe.utils import add_months

class GRCDataRequest(Document):
    def validate(self):
        self.due_date = add_months(self.received_on, 1)
