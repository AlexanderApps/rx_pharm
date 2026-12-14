"""RxPharm's sidebars claim everyday doctypes (Item, Sales Invoice...) so they open under it.
Frappe gives a doctype to the last-installed app that claims it, so RxPharm has to stay the
last-installed of the apps that claim the same doctypes."""

from __future__ import annotations

import frappe

APP = "rxpharm"


def claimed() -> set[str]:
	"""What RxPharm's sidebars claim (one per RxPharm module)."""
	return set(
		frappe.db.sql_list(
			"""select i.link_to from `tabSidebar Item` i join `tabSidebar` s on s.name = i.parent
			where i.parenttype = 'Sidebar' and i.is_default_module = 1 and s.app = %s""",
			APP,
		)
	)


def taken() -> list[tuple[str, str]]:
	"""[(doctype, app)]: RxPharm's claims an app installed after it takes instead."""
	apps = frappe.get_installed_apps()
	if APP not in apps:
		return []
	later = apps[apps.index(APP) + 1 :]
	if not later:
		return []
	mine = claimed()
	rows = frappe.db.sql(
		"""select i.link_to, s.app from `tabSidebar Item` i join `tabSidebar` s on s.name = i.parent
		where i.parenttype = 'Sidebar' and i.is_default_module = 1 and s.app in %(apps)s""",
		{"apps": tuple(later)},
		as_dict=True,
	)
	return sorted({(r.link_to, r.app) for r in rows if r.link_to in mine})


# links to another app's page, report or doctype that RxPharm doesn't require: in the shipped
# sidebar, taken out while that app isn't installed (a System Manager would see a dead link)
OPTIONAL = {
	("Page", "mediscope"): "RxPharm Care",
	("DocType", "RxPharmily MediScope Request"): "RxPharm Care",
	("Page", "rx-dispatch"): "RxPharm Sell",
	("Report", "Consolidated Price List"): "RxPharm Setup",  # rx_setup 1.140+
	# rx_delivery
	("DocType", "Rx Delivery"): "RxPharm Sell",
	("DocType", "Rx Courier"): "RxPharm Sell",
	("DocType", "Rx Delivery Zone"): "RxPharm Sell",
	("Report", "Deliveries"): "RxPharm Sell",
	("Report", "Courier Performance"): "RxPharm Sell",
	("DocType", "Rx Courier Cash-up"): "RxPharm Money",
	("Report", "Pay on Delivery Reconciliation"): "RxPharm Money",  # rx_delivery 0.11+
	("DocType", "Rx Delivery Settings"): "RxPharm Setup",
	# rx_pharmily
	("DocType", "RxPharmily MediScope Response"): "RxPharm Care",
	("DocType", "RxPharmily Settings"): "RxPharm Setup",
}
KIND = {"Page": "Page", "Report": "Report", "DocType": "DocType"}


def _exists(kind: str, name: str) -> bool:
	return bool(frappe.db.exists(KIND[kind], name))


def tidy_optional_links(app_name: str | None = None) -> None:
	"""after_migrate, after_app_install, after_app_uninstall: an optional link is in its sidebar
	exactly while what it opens exists."""
	import json
	import os

	changed = False
	for (kind, name), module in OPTIONAL.items():
		if not frappe.db.exists("Sidebar", module):
			continue
		have = frappe.get_all(
			"Sidebar Item", {"parent": module, "parenttype": "Sidebar", "link_type": kind, "link_to": name}, pluck="name"
		)
		exists = _exists(kind, name)
		if have and not exists:
			frappe.db.delete("Sidebar Item", {"name": ("in", have)})
			changed = True
		elif exists and not have:
			folder = frappe.scrub(module)
			path = frappe.get_app_path(APP, folder, "sidebar", folder, f"{folder}.json")
			if not os.path.exists(path):
				continue
			items = json.load(open(path))["items"]
			idx, row = next(((i, r) for i, r in enumerate(items, 1) if r.get("link_type") == kind and r.get("link_to") == name), (0, None))
			if not row:
				continue
			frappe.db.sql(
				"update `tabSidebar Item` set idx = idx + 1 where parent = %s and parenttype = 'Sidebar' and idx >= %s",
				(module, idx),
			)
			frappe.get_doc({**row, "doctype": "Sidebar Item", "parent": module, "parenttype": "Sidebar", "parentfield": "items", "idx": idx}).db_insert()
			changed = True
	if changed:
		frappe.clear_cache()


def check_order() -> None:
	lost = taken()
	if lost:
		print(
			"RxPharm: installed before an app that claims the same doctypes, so these open under "
			"that app instead: " + ", ".join(f"{d} ({a})" for d, a in lost)
			+ ". Reinstall RxPharm last (bench --site <site> uninstall-app rxpharm, then install-app rxpharm)."
		)
