import frappe

from neotec_grc import client

try:
    from frappe.tests import IntegrationTestCase as Base
except ImportError:
    from frappe.tests.utils import FrappeTestCase as Base


class TestClient(Base):
    def test_profiles_never_grant_system_manager(self):
        client.role_profiles()
        for name in client.PROFILES:
            roles = [r.role for r in frappe.get_doc("Role Profile", name).roles]
            self.assertNotIn("System Manager", roles)

    def test_bad_colour_is_replaced(self):
        old = frappe.conf.get("grc_client_colour")
        frappe.conf.grc_client_colour = "red;display:none"
        info = frappe._dict()
        client.boot(info)
        frappe.conf.grc_client_colour = old
        self.assertEqual(info.grc_colour, "#0b2e55")
