import frappe
from frappe.utils import add_days, add_to_date, now_datetime, today

TAG = "[DEMO] "
USER = "grc.demo.owner@example.com"
# delete order: referencing records first. Value = the tagged field.
KEYS = {"GRC Control Test": None, "GRC Action": "action", "GRC Finding": "finding", "GRC Decision": "decision",
        "GRC Risk": "risk_title", "GRC Control": "control_objective", "GRC Audit": "audit_title",
        "GRC Obligation": "requirement", "GRC Policy": "policy_title", "GRC Incident": "summary",
        "GRC AI System": "system_name", "GRC Vendor Assessment": "vendor_name",
        "GRC Processing Activity": "activity", "GRC Data Request": "requester", "GRC Evidence": "description"}


def require_test_site():
    frappe.only_for("System Manager")
    if not frappe.conf.get("grc_test_site"):
        frappe.throw("Demo data is allowed only on a test site. Set grc_test_site to 1 in the site config.")


def add(dt, **v):
    key = KEYS[dt]
    if key:
        v[key] = TAG + v[key]
    return frappe.get_doc(dict(v, doctype=dt)).insert().name


@frappe.whitelist(methods=["POST"])
def load():
    require_test_site()
    if frappe.db.exists("GRC Risk", {"risk_title": ["like", TAG + "%"]}):
        frappe.throw("Demo data is already loaded.")
    me = frappe.session.user
    if not frappe.db.exists("User", USER):
        frappe.get_doc(dict(doctype="User", email=USER, first_name="Demo Owner", send_welcome_email=0)).insert()
    day = lambda n: add_days(today(), n)
    evidence = [add("GRC Evidence", description=d, status=s, expiry_date=day(x), evidence_owner=USER) for d, s, x in
                [("Quarterly access review", "Verified", 90), ("Backup restore log", "Verified", 30), ("Supplier certificate", "Expired", -10)]]
    controls = [add("GRC Control", control_objective=c, control_owner=USER, key_control=i < 4, next_test_due=day(i * 12 - 20))
                for i, c in enumerate(["Privileged access is reviewed", "Backups are restorable", "Payments need two approvers",
                    "Changes are approved before release", "Suppliers are screened", "Personal data is encrypted",
                    "AI outputs get human review", "Critical patches are applied"])]
    for week in range(12):
        for n in range(1 + week % 3):
            add("GRC Control Test", control=controls[(week + n) % 8], tester=USER, reviewed_by=me, test_date=day(week * 7 - 80),
                operating_result="Ineffective" if (week + n) % 7 == 3 else "Partially Effective" if (week + n) % 5 == 2 else "Effective")
    risks = []
    for title, cat, il, ii, rl, ri in [("Ransomware stops operations", "Cybersecurity", 5, 5, 4, 5), ("Personal data breach", "Privacy", 4, 5, 3, 5),
            ("Key supplier failure", "Third Party", 4, 4, 3, 4), ("Duplicate or fraudulent payment", "Financial", 4, 4, 2, 3),
            ("Biased AI decision", "AI", 3, 5, 3, 4), ("Missed regulatory filing", "Compliance", 3, 4, 2, 4),
            ("Loss of key staff", "People", 3, 3, 3, 3), ("Cloud region outage", "Operational", 3, 5, 2, 4),
            ("Emissions data is wrong", "ESG", 3, 3, 2, 2), ("Strategy misses market shift", "Strategic", 2, 4, 2, 3)]:
        risks.append(add("GRC Risk", risk_title=title, category=cat, risk_owner=USER, inherent_likelihood=str(il), inherent_impact=str(ii),
                         residual_likelihood=str(rl), residual_impact=str(ri), next_review=day(len(risks) * 9 - 20),
                         controls=[{"control": controls[len(risks) % 8]}]))
    for req, fw, a in [("Access control policy", "ISO 27001", "Compliant"), ("Logging and monitoring", "ISO 27001", "Partially Compliant"),
            ("Supplier security", "ISO 27001", "Compliant"), ("Record of processing", "PDPL", "Compliant"), ("Breach notification", "PDPL", "Compliant"),
            ("Cross-border transfer", "PDPL", "Non-Compliant"), ("Asset inventory", "NCA ECC", "Compliant"), ("Vulnerability management", "NCA ECC", "Not Assessed")]:
        add("GRC Obligation", requirement=req, framework=fw, assessment=a, obligation_owner=USER, next_due=day(20))
    audit = add("GRC Audit", audit_title="Information security audit", lead_auditor=me, status="In Progress", planned_date=day(-30))
    add("GRC Audit", audit_title="Procurement audit", lead_auditor=me, planned_date=day(45))
    for i, (title, sev, st) in enumerate([("Leavers keep system access", "High", "Open"), ("Restore test not documented", "Medium", "In Progress"),
            ("Supplier screening skipped", "High", "Open"), ("Outdated network diagram", "Low", "Closed")]):
        f = add("GRC Finding", finding=title, severity=sev, status=st, finding_owner=USER, audit=audit, risk=risks[i],
                target_date=day(i * 15 - 15), closure_evidence=evidence[0] if st == "Closed" else None)
        done = st == "Closed"
        add("GRC Action", action="Fix: " + title, action_owner=USER, finding=f, due_date=day(i * 10 - 12), priority=sev,
            status="Completed" if done else "Open", evidence=evidence[0] if done else None, verified_by=me if done else None)
    for title, st in [("Acceptable use", "Draft"), ("Business continuity", "In Review")]:
        add("GRC Policy", policy_title=title, status=st, policy_owner=USER, next_review=day(60))
    for title, kind, sev, st, hours in [("Phishing led to mailbox access", "Privacy Breach", "High", "Open", 30),
            ("ERP unavailable for two hours", "IT Service", "Medium", "Resolved", 200), ("Malware on a laptop", "Cybersecurity", "Low", "Contained", 50)]:
        add("GRC Incident", summary=title, incident_type=kind, severity=sev, status=st, detected_on=add_to_date(now_datetime(), hours=-hours))
    add("GRC AI System", system_name="Invoice matching assistant", risk_tier="Limited", lifecycle="Production", business_owner=USER)
    add("GRC AI System", system_name="CV screening model", risk_tier="High", lifecycle="Development", business_owner=USER)
    for n, fw, rating in [("Gulf Cloud Services", "Third Party Risk", "High"), ("Cocoa Trading Co", "EUDR", "Medium"), ("Steel Mills Ltd", "CBAM", "Critical")]:
        add("GRC Vendor Assessment", vendor_name=n, framework=fw, rating=rating, assessment_date=day(-15), next_review=day(180))
    add("GRC Processing Activity", activity="Payroll", lawful_basis="Contract", data_subjects="Employees", process_owner=USER)
    add("GRC Processing Activity", activity="Marketing emails", lawful_basis="Consent", data_subjects="Customers", process_owner=USER)
    add("GRC Data Request", requester="Customer A", received_on=day(-45), request_type="Access")
    add("GRC Data Request", requester="Customer B", received_on=day(-5), request_type="Erasure")
    add("GRC Decision", decision="Approve cloud migration with conditions", type="Committee", decided_by=me, decision_date=day(-7), risk=risks[7])
    return "Demo data loaded."


@frappe.whitelist(methods=["POST"])
def remove():
    require_test_site()
    frappe.flags.grc_demo_removal = True
    for dt, key in KEYS.items():
        if key:
            f = {key: ["like", TAG + "%"]}
        else:
            f = {"control": ["in", frappe.get_all("GRC Control", {"control_objective": ["like", TAG + "%"]}, pluck="name") or [""]]}
        for name in frappe.get_all(dt, filters=f, pluck="name"):
            frappe.delete_doc(dt, name, force=True)
    if frappe.db.exists("User", USER):
        frappe.db.set_value("User", USER, "enabled", 0)
    return "Demo data removed."
