import frappe


def execute(filters=None):
    cols = [{"fieldname": "likelihood", "label": "Residual Likelihood", "fieldtype": "Data", "width": 170}]
    cols += [{"fieldname": f"i{i}", "label": f"Impact {i}", "fieldtype": "Int", "width": 100} for i in range(1, 6)]
    risks = frappe.get_list("GRC Risk", filters={"status": ["!=", "Closed"]},
                            fields=["residual_likelihood", "residual_impact"], limit_page_length=0)
    rows = []
    for l in range(5, 0, -1):
        row = {"likelihood": str(l)}
        for i in range(1, 6):
            row[f"i{i}"] = sum(1 for r in risks if r.residual_likelihood == str(l) and r.residual_impact == str(i))
        rows.append(row)
    return cols, rows
