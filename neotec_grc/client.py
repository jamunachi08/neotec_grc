import re

import frappe

# role template: roles. None of them includes System Manager.
PROFILES = {"GRC Lead Consultant": ["GRC Manager"], "GRC Consultant": ["GRC Officer"],
            "GRC Read Only": ["GRC Auditor"]}


def boot(bootinfo):
    colour = str(frappe.conf.get("grc_client_colour") or "")
    bootinfo.grc_client = frappe.conf.get("grc_client_name")
    bootinfo.grc_colour = colour if re.fullmatch("#[0-9a-fA-F]{6}", colour) else "#0b2e55"
    bootinfo.grc_test = bool(frappe.conf.get("grc_test_site"))


def role_profiles():
    for name, roles in PROFILES.items():
        if not frappe.db.exists("Role Profile", name):
            frappe.get_doc({"doctype": "Role Profile", "role_profile": name,
                            "roles": [{"role": r} for r in roles]}).insert(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def baseline():
    """Security settings that cannot lock users out. Two-factor login is switched on by hand."""
    frappe.only_for("System Manager")
    system = frappe.get_doc("System Settings")
    system.update({"enable_password_policy": 1, "minimum_password_score": "3",
                   "allow_consecutive_login_attempts": 5, "deny_multiple_sessions": 1,
                   "session_expiry": "08:00"})
    system.save()
    website = frappe.get_doc("Website Settings")
    website.disable_signup = 1
    website.save()
    role_profiles()
    return "Security baseline applied. Now set up email, then turn on two-factor login."
