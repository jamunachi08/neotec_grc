import frappe
from frappe.utils import escape_html, today


def daily():
    if not frappe.db.get_single_value("GRC Settings", "reminder_emails"):
        return
    owners = {}
    for a in frappe.get_all("GRC Action", filters={"status": ["!=", "Completed"], "due_date": ["<", today()]},
                            fields=["name", "action", "action_owner"]):
        owners.setdefault(a.action_owner, []).append(f"{a.name}: {escape_html(a.action)}")
    for user, rows in owners.items():
        frappe.sendmail(recipients=[user], subject="Neotec GRC: overdue actions", message="<br>".join(rows))
