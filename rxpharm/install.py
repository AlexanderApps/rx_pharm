"""RxPharm's sidebar claims everyday doctypes (Item, Sales Invoice...) so they open under it.
Frappe gives a doctype to the last-installed app that claims it, so RxPharm has to stay the
last-installed of the apps that claim the same doctypes."""

from __future__ import annotations

import frappe

APP = "rxpharm"


def claimed() -> set[str]:
	"""The doctypes RxPharm's sidebar claims."""
	return set(
		frappe.get_all(
			"Sidebar Item",
			{"parent": "RxPharm", "parenttype": "Sidebar", "is_default_module": 1},
			pluck="link_to",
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


def check_order() -> None:
	lost = taken()
	if lost:
		print(
			"RxPharm: installed before an app that claims the same doctypes, so these open under "
			"that app instead: " + ", ".join(f"{d} ({a})" for d, a in lost)
			+ ". Reinstall RxPharm last (bench --site <site> uninstall-app rxpharm, then install-app rxpharm)."
		)
