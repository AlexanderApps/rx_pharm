"""RxPharm: the sidebar claims everyday doctypes, the dashboard cards answer.
bench --site <test-site> run-tests --module rxpharm.tests.test_rxpharm
"""

import frappe
from frappe.tests import IntegrationTestCase

from rxpharm import dashboard, install


class TestRxPharm(IntegrationTestCase):
	def test_sidebar_and_claims(self):
		from frappe.boot import build_entity_module_map, get_module_sidebars

		frappe.set_user("Administrator")
		sidebars = get_module_sidebars()
		self.assertIn("RxPharm", sidebars)
		owner = build_entity_module_map(sidebars)
		for dt in ("Item", "Sales Invoice", "Purchase Receipt", "Rx Generic", "Rx Stock Count Session", "Rx Chronic Medication"):
			self.assertEqual(owner.get(dt), "RxPharm", dt)
		self.assertNotIn("Journal Entry", install.claimed())  # left to Accounts

	def test_every_link_exists(self):
		doc = frappe.get_doc("Sidebar", "RxPharm")
		for row in doc.items:
			if row.type != "Link" or row.link_type == "URL":
				continue
			dt = {"DocType": "DocType", "Report": "Report", "Page": "Page", "Dashboard": "Dashboard"}[row.link_type]
			self.assertTrue(frappe.db.exists(dt, row.link_to), f"{row.label}: {row.link_type} {row.link_to}")

	def test_cards(self):
		for fn in (dashboard.below_reorder, dashboard.expiring, dashboard.refills_due):
			self.assertIsInstance(fn()["value"], int)
		self.assertEqual(frappe.get_doc("Dashboard", "RxPharm").cards[0].card, "Sales Today")
