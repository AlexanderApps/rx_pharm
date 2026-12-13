"""RxPharm: one sidebar per module, claims that keep everyday work under RxPharm, the dashboard cards.
bench --site <test-site> run-tests --module rxpharm.tests.test_rxpharm
"""

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from rxpharm import dashboard, install

MODULES = ["RxPharm", "RxPharm Sell", "RxPharm Stock", "RxPharm Buy", "RxPharm Care", "RxPharm Money", "RxPharm Setup"]
KIND = {"DocType": "DocType", "Report": "Report", "Page": "Page", "Dashboard": "Dashboard"}


class TestRxPharm(IntegrationTestCase):
	def test_modules_sidebars_and_dock(self):
		from frappe.boot import get_module_sidebars

		frappe.set_user("Administrator")
		sidebars = get_module_sidebars()
		for m in MODULES:
			self.assertTrue(frappe.db.exists("Module Def", m), m)
			self.assertIn(m, sidebars)
		dock = frappe.get_doc("Dock", "rxpharm")
		self.assertEqual([r.link_to for r in dock.items], MODULES)

	def test_claims_open_under_rxpharm(self):
		from frappe.boot import build_entity_module_map, get_module_sidebars

		frappe.set_user("Administrator")
		owner = build_entity_module_map(get_module_sidebars())
		for dt, module in {
			"Sales Invoice": "RxPharm Sell",
			"Item": "RxPharm Stock",
			"Purchase Receipt": "RxPharm Buy",
			"Rx Health Check": "RxPharm Care",
			"Journal Entry": "RxPharm Money",
			"POS Closing Shift": "RxPharm Money",  # POS Next's shifts
			"POS Opening Shift": "RxPharm Money",
			"Rx Branch": "RxPharm Setup",
		}.items():
			self.assertEqual(owner.get(dt), module, dt)
		self.assertIn("Journal Entry", install.claimed())
		self.assertEqual(install.taken(), [])

	def test_one_claim_each(self):
		rows = frappe.db.sql(
			"""select i.link_type, i.link_to, count(*) n from `tabSidebar Item` i join `tabSidebar` s on s.name = i.parent
			where i.parenttype = 'Sidebar' and s.app = 'rxpharm' and i.is_default_module = 1
			group by i.link_type, i.link_to having n > 1"""
		)
		self.assertEqual(rows, ())

	def test_lands_inside_the_desk(self):
		"""The rail opens a module at its sidebar's first link: never a URL (the POS)."""
		for m in MODULES:
			first = next(r for r in frappe.get_doc("Sidebar", m).items if r.type == "Link")
			self.assertNotEqual(first.link_type, "URL", m)

	def test_every_link_exists(self):
		for m in MODULES:
			for row in frappe.get_doc("Sidebar", m).items:
				if row.type != "Link" or row.link_type == "URL":
					continue
				self.assertTrue(frappe.db.exists(KIND[row.link_type], row.link_to), f"{m}: {row.label}: {row.link_type} {row.link_to}")

	def test_cards(self):
		for fn in (dashboard.below_reorder, dashboard.expiring, dashboard.refills_due):
			self.assertIsInstance(fn()["value"], int)
		self.assertEqual(frappe.get_doc("Dashboard", "RxPharm").cards[0].card, "Sales Today")

	def test_optional_link_follows_its_app(self):
		"""MediScope (rx_pharmily's page) is in Care exactly while the page exists."""
		def listed():
			return bool(frappe.db.exists("Sidebar Item", {"parent": "RxPharm Care", "link_type": "Page", "link_to": "mediscope"}))

		if not frappe.db.exists("Page", "mediscope"):
			install.tidy_optional_links()
			self.assertFalse(listed())
			return
		install.tidy_optional_links()
		self.assertTrue(listed())
		with patch("rxpharm.install._exists", return_value=False):  # as if rx_pharmily were gone
			install.tidy_optional_links()
		self.assertFalse(listed())
		install.tidy_optional_links()  # back, in its place
		self.assertTrue(listed())
		labels = [r.label for r in frappe.get_doc("Sidebar", "RxPharm Care").items]
		self.assertEqual(labels.index("MediScope"), labels.index("Patient Vitals") + 1)
		frappe.db.rollback()

	def test_every_rx_home_tile_has_a_sidebar(self):
		"""What an Rx Home tile opens is claimed by an RxPharm sidebar (is_default_module), so it
		opens there with its row selected, as from the awesomebar."""
		import json
		import os

		from rx_setup.home.registry import all_tiles

		claimed = set()
		for m in MODULES:
			folder = frappe.scrub(m)
			path = frappe.get_app_path("rxpharm", folder, "sidebar", folder, f"{folder}.json")
			for i in json.load(open(path))["items"]:
				if i.get("type") == "Link" and i.get("is_default_module") and i.get("link_to"):
					claimed.add((i["link_type"], i["link_to"]))
			self.assertTrue(os.path.exists(path), path)
		installed = set(frappe.get_installed_apps())
		missing = []
		for t in all_tiles():
			if t["kind"] == "url" or (t.get("app") and t["app"] not in installed):
				continue
			target = t["target"]
			if t["kind"] in ("list", "new"):
				want = ("DocType", target)
			elif t["kind"] == "report":
				want = ("Report", target)
			else:  # a desk route: a page, or a single doctype's slug (rx-setup-settings)
				seg = target.split("/")[0]
				doctype = frappe.db.get_value("DocType", {"name": ("like", seg.replace("-", " "))}, "name")
				want = ("Page", seg) if frappe.db.exists("Page", seg) else ("DocType", doctype or seg)
			if not frappe.db.exists(want[0], want[1]):
				continue  # an optional app's screen that isn't on this site
			if want not in claimed:
				missing.append(f"{t['key']} → {want[0]} {want[1]}")
		self.assertEqual(missing, [], "Rx Home tiles whose screen no RxPharm sidebar claims")

	def test_every_rx_feature_has_a_sidebar(self):
		"""Every screen of the Rx apps (doctypes that aren't tables, reports, pages) is in an
		RxPharm sidebar, so staff never need another app's sidebar."""
		import json

		listed = set()
		for m in MODULES:
			folder = frappe.scrub(m)
			for i in json.load(open(frappe.get_app_path("rxpharm", folder, "sidebar", folder, f"{folder}.json")))["items"]:
				if i.get("link_to"):
					listed.add(i["link_to"])
		apps = [a for a in ("rx_setup", "rx_stock", "rx_care", "rx_delivery", "rx_pharmily") if a in frappe.get_installed_apps()]
		modules = frappe.get_all("Module Def", {"app_name": ("in", apps)}, pluck="name")
		missing = []
		for doctype, extra in (("DocType", {"istable": 0}), ("Report", {}), ("Page", {})):
			for name in frappe.get_all(doctype, {"module": ("in", modules), **extra}, pluck="name"):
				if name not in listed and name not in ("rx-home", "rx-setup"):
					missing.append(f"{doctype} {name}")
		self.assertEqual(sorted(missing), [], "Rx screens missing from the RxPharm sidebars")
