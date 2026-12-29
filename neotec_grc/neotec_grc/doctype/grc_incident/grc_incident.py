import frappe
from frappe.model.document import Document
from frappe.utils import add_to_date

class GRCIncident(Document):
    def validate(self):
        self.notification_due = add_to_date(self.detected_on, hours=72) if self.incident_type == "Privacy Breach" else None
