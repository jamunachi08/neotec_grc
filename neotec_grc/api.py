import frappe
from frappe.utils import add_days, getdate, today

ROLES = ("System Manager", "GRC Manager", "GRC Officer", "GRC Auditor")


def rows(dt, fields, filters=None, **kw):
    return frappe.get_list(dt, fields=fields, filters=filters or {}, limit_page_length=0, **kw)


@frappe.whitelist()
def cockpit():
    frappe.only_for(ROLES)
    now = getdate(today())
    risks = rows("GRC Risk", ["name", "risk_title", "risk_owner", "residual_band", "inherent_score", "residual_score",
                 "inherent_likelihood", "inherent_impact", "residual_likelihood", "residual_impact"],
                 {"status": ["!=", "Closed"]}, order_by="residual_score desc")
    controls = [c.status for c in rows("GRC Control", ["status"]) if c.status != "Not Tested"]
    late = lambda dt, f, done: len(rows(dt, ["name"], {"status": ["!=", done], f: ["<", now]}))
    obl = {}
    for o in rows("GRC Obligation", ["framework", "assessment"], {"assessment": ["!=", "Not Applicable"]}):
        t = obl.setdefault(o.framework, [0, 0])
        t[0] += o.assessment == "Compliant"
        t[1] += 1
    start = add_days(now, -83)
    weeks = [[0, 0] for _ in range(12)]
    for t in rows("GRC Control Test", ["test_date", "operating_result"], {"test_date": ["between", [start, now]]}):
        w = weeks[(getdate(t.test_date) - getdate(start)).days // 7]
        w[0] += 1
        w[1] += t.operating_result != "Effective"
    return {
        "kpis": [["Open risks", len(risks), "GRC Risk"],
                 ["High / critical", sum(r.residual_band in ("High", "Critical") for r in risks), "GRC Risk"],
                 ["Control effectiveness", f"{round(100 * controls.count('Effective') / len(controls))}%" if controls else "-", "GRC Control"],
                 ["Overdue actions", late("GRC Action", "due_date", "Completed"), "GRC Action"],
                 ["Open findings", len(rows("GRC Finding", ["name"], {"status": ["!=", "Closed"]})), "GRC Finding"],
                 ["Open incidents", len(rows("GRC Incident", ["name"], {"status": ["in", ["Open", "Contained"]]})), "GRC Incident"],
                 ["Expired evidence", len(rows("GRC Evidence", ["name"], {"expiry_date": ["<", now]})), "GRC Evidence"],
                 ["Overdue data requests", late("GRC Data Request", "due_date", "Completed"), "GRC Data Request"]],
        "risks": risks, "weeks": weeks,
        "readiness": [[k, round(100 * a / b)] for k, (a, b) in obl.items()],
        "incidents": rows("GRC Incident", ["name", "summary", "severity", "notification_due", "notified_on"],
                          {"status": ["in", ["Open", "Contained"]]}),
    }


@frappe.whitelist()
def counts(doctypes):
    out = {}
    for dt in frappe.parse_json(doctypes):
        if not dt.startswith("GRC ") or not frappe.has_permission(dt, "read"):
            continue
        meta = frappe.get_meta(dt)
        f = {}
        if meta.has_field("status"):
            done = {"GRC Control": "Effective", "GRC Action": "Completed", "GRC Data Request": "Completed",
                    "GRC Audit": "Completed", "GRC Policy": "Approved", "GRC Evidence": "Verified"}.get(dt, "Closed")
            f["status"] = ["!=", done]
        due = next((d for d in ("due_date", "target_date", "next_due", "next_review", "expiry_date") if meta.has_field(d)), None)
        out[dt] = {"open": len(rows(dt, ["name"], f)),
                   "overdue": len(rows(dt, ["name"], {**f, due: ["<", today()]})) if due else 0}
    return out
