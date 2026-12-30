import frappe
from frappe.utils import today

try:
    from frappe.tests import IntegrationTestCase as Base
except ImportError:
    from frappe.tests.utils import FrappeTestCase as Base


def make(dt, **v):
    return frappe.get_doc(dict(v, doctype=dt)).insert()


class TestGuards(Base):
    def setUp(self):
        frappe.set_user("Administrator")

    def control(self, **v):
        return make("GRC Control", control_objective="Test", control_owner="Administrator", **v)

    def test_no_delete(self):
        doc = self.control()
        self.assertRaises(frappe.PermissionError, frappe.delete_doc, "GRC Control", doc.name, force=True)

    def test_control_status_cannot_be_typed(self):
        self.assertRaises(frappe.ValidationError, self.control, status="Effective")
        doc = self.control()
        doc.status = "Effective"
        self.assertRaises(frappe.ValidationError, doc.save)

    def test_approved_policy_is_locked(self):
        doc = make("GRC Policy", policy_title="Lock test", status="Approved", approver="Administrator")
        doc.content = "changed afterwards"
        self.assertRaises(frappe.ValidationError, doc.save)

    def test_closed_finding_is_locked(self):
        ev = make("GRC Evidence", description="Proof")
        doc = make("GRC Finding", finding="F", finding_owner="Administrator", status="Closed", closure_evidence=ev.name)
        doc.finding = "rewritten"
        self.assertRaises(frappe.ValidationError, doc.save)

    def test_close_needs_evidence(self):
        self.assertRaises(frappe.ValidationError, make, "GRC Finding", finding="F",
                          finding_owner="Administrator", status="Closed")

    def test_self_review_blocked(self):
        self.assertRaises(frappe.ValidationError, make, "GRC Control Test", control=self.control().name,
                          tester="Administrator", reviewed_by="Administrator", test_date=today(),
                          operating_result="Effective")

    def test_demo_blocked_on_live_site(self):
        from neotec_grc import demo
        old = frappe.conf.get("grc_test_site")
        frappe.conf.grc_test_site = 0
        try:
            self.assertRaises(frappe.ValidationError, demo.load)
        finally:
            frappe.conf.grc_test_site = old
