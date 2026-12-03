"""Number cards on the RxPharm dashboard (the ones a document count can't express)."""

from __future__ import annotations

import frappe
from frappe.utils import add_days, today


def _card(value, route=None, route_options=None) -> dict:
	return {"value": value, "fieldtype": "Int", "route": route, "route_options": route_options}


@frappe.whitelist()
def below_reorder(filters=None) -> dict:
	"""Item and warehouse pairs whose projected stock is at or under the reorder level."""
	frappe.has_permission("Item", "read", throw=True)
	n = frappe.db.sql(
		"""select count(*) from `tabItem Reorder` r
		join `tabItem` i on i.name = r.parent and i.disabled = 0
		left join `tabBin` b on b.item_code = r.parent and b.warehouse = r.warehouse
		where r.parenttype = 'Item' and ifnull(r.warehouse_reorder_level, 0) > 0
		  and ifnull(b.projected_qty, 0) <= r.warehouse_reorder_level"""
	)[0][0]
	return _card(n, ["query-report", "Stock Projected Qty"])


@frappe.whitelist()
def expiring(filters=None) -> dict:
	"""Batches still in stock that expire in the next 90 days."""
	frappe.has_permission("Batch", "read", throw=True)
	end = add_days(today(), 90)
	n = frappe.db.count("Batch", {"disabled": 0, "batch_qty": (">", 0), "expiry_date": ("between", (today(), end))})
	return _card(
		n,
		["List", "Batch"],
		{"disabled": 0, "batch_qty": [">", 0], "expiry_date": ["between", [today(), end]]},
	)


@frappe.whitelist()
def refills_due(filters=None) -> dict:
	"""Chronic medication overdue or due in the next 7 days (rx_care's Refills Due)."""
	frappe.has_permission("Rx Chronic Medication", "read", throw=True)
	from rx_care import medication

	return _card(len(medication.due(7)), ["query-report", "Refills Due"], {"within": 7})
