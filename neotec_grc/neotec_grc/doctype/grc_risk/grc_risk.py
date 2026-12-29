import frappe
from frappe.model.document import Document
from frappe.utils import cint

class GRCRisk(Document):
    def validate(self):
        self.inherent_score = cint(self.inherent_likelihood) * cint(self.inherent_impact)
        self.residual_score = cint(self.residual_likelihood) * cint(self.residual_impact)
        s = frappe.get_cached_doc("GRC Settings")
        high, critical = s.high_threshold or 12, s.critical_threshold or 20
        x = self.residual_score
        self.residual_band = "Critical" if x >= critical else "High" if x >= high else "Medium" if x >= 6 else "Low"
        if self.status == "Accepted" and x >= high and "GRC Manager" not in frappe.get_roles():
            frappe.throw("Only a GRC Manager can accept a High or Critical risk.")
