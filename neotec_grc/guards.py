"""Server-side rules that apply to every user, including Administrator, through the desk and API."""
import frappe
from frappe import _

# doctype: status at which the record is frozen
LOCKED = {"GRC Finding": "Closed", "GRC Action": "Completed", "GRC Incident": "Closed",
          "GRC Evidence": "Verified", "GRC Policy": "Approved", "GRC Audit": "Completed"}
SKIP = {"name", "owner", "creation", "modified", "modified_by", "idx", "docstatus", "status"}


def test_site():
    return bool(frappe.conf.get("grc_test_site"))


def no_delete(doc, method=None):
    if not (frappe.flags.grc_demo_removal and test_site()):
        frappe.throw(_("GRC records cannot be deleted. Change the status instead."), frappe.PermissionError)


def changed(doc):
    return [f.fieldname for f in doc.meta.fields
            if f.fieldtype != "Table" and f.fieldname not in SKIP and doc.has_value_changed(f.fieldname)]


def validate(doc, method=None):
    before = doc.get_doc_before_save()
    if doc.doctype == "GRC Control":
        if doc.status != (before.status if before else "Not Tested"):
            frappe.throw(_("Control status comes only from a reviewed control test."))
    if not before:
        return
    if doc.doctype == "GRC Control Test" and before.reviewed_by:
        frappe.throw(_("A reviewed test is locked. Record a new test."))
    frozen = LOCKED.get(doc.doctype)
    if frozen and before.status == frozen:
        if changed(doc):
            frappe.throw(_("This record is locked. Only its status can be changed, by a GRC Manager."))
        if doc.status != before.status and "GRC Manager" not in frappe.get_roles():
            frappe.throw(_("Only a GRC Manager can reopen or retire a locked record."))


def settings(doc, method=None):
    if not 0 < (doc.high_threshold or 0) < (doc.critical_threshold or 0) <= 25:
        frappe.throw(_("Thresholds must satisfy 0 < High < Critical <= 25."))


def no_file_delete(doc, method=None):
    dt, name = doc.attached_to_doctype, doc.attached_to_name
    if frappe.flags.grc_demo_removal and test_site():
        return
    if dt == "GRC Control Test":
        locked = frappe.db.get_value(dt, name, "reviewed_by")
    else:
        locked = dt in LOCKED and frappe.db.get_value(dt, name, "status") == LOCKED[dt]
    if locked:
        frappe.throw(_("Files on a locked record cannot be deleted."), frappe.PermissionError)
