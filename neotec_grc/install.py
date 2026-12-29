import json
import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

MODULES = ['Agentic AI Evidence Vault', 'EU AI Act & Ethical AI', 'Cyber Risk & Incidents', 'Compliance & Audit', 'IT Operations & Service Risk', 'Data Governance & Privacy', 'Enterprise Risk Management', 'Vendor & Supply Chain Risk', 'AI Act Readiness', 'Control Management & Testing', 'GDPR RoPA, DSAR & Breach', 'CBAM Reporting', 'EUDR Due Diligence', 'CSDDD Due Diligence', 'Enterprise Risk Register', 'Risk Heatmap 5x5', 'Internal Audit & CAPA', 'ISO 27001 Risk & Control Log']
POLICIES = ['Enterprise Risk Management', 'Compliance Management', 'Internal Control Management', 'Information Security', 'Privacy and Data Protection', 'Third Party Risk Management', 'AI Governance and Responsible AI', 'Incident Management and Escalation', 'GRC Governance Charter', 'Risk Appetite and Tolerance Statement', 'GRC Responsibility and Approval Matrix', 'GRC Implementation Guide']
CARDS = [('Open Risks', 'GRC Risk', [['status', '!=', 'Closed']]), ('High and Critical Risks', 'GRC Risk', [['residual_band', 'in', ['High', 'Critical']], ['status', '!=', 'Closed']]), ('Open Findings', 'GRC Finding', [['status', '!=', 'Closed']]), ('Open Actions', 'GRC Action', [['status', '!=', 'Completed']]), ('Open Incidents', 'GRC Incident', [['status', 'in', ['Open', 'Contained']]])]


def before_install():
    for role in ("GRC Manager", "GRC Officer", "GRC Auditor"):
        if not frappe.db.exists("Role", role):
            frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(ignore_permissions=True)


def after_install():
    for i, name in enumerate(MODULES, 1):
        if not frappe.db.exists("GRC Module", f"M{i:02d}"):
            frappe.get_doc(doctype="GRC Module", module_code=f"M{i:02d}", module_name=name).insert()
    for title in POLICIES:
        if not frappe.db.exists("GRC Policy", {"policy_title": title}):
            frappe.get_doc(doctype="GRC Policy", policy_title=title).insert()
    s = frappe.get_doc("GRC Settings")
    s.high_threshold, s.critical_threshold = 12, 20
    s.save()
    for label, dt, filters in CARDS:
        if not frappe.db.exists("Number Card", label):
            frappe.get_doc(doctype="Number Card", label=label, type="Document Type", document_type=dt,
                           function="Count", is_public=1,
                           filters_json=json.dumps([[dt, *f] for f in filters])).insert()
    if frappe.db.exists("DocType", "Supplier"):
        create_custom_fields({"GRC Vendor Assessment": [dict(fieldname="supplier", label="Supplier",
                              fieldtype="Link", options="Supplier", insert_after="vendor_name")]})
