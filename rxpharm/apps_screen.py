import frappe


def can_use() -> bool:
	"""The Apps screen entry (hooks add_to_apps_screen): desk (System) users. A website user (a
	courier on rx_delivery's driver page, a customer on the portal) then goes to their role's
	home page after login instead of /desk/rx-home."""
	return frappe.session.user != "Guest" and frappe.get_cached_value("User", frappe.session.user, "user_type") == "System User"
