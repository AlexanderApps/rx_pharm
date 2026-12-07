app_name = "rxpharm"
app_title = "RxPharm"
app_publisher = "Alexander Appiah"
app_description = "RxPharm: one place for the pharmacy. Ties rx_setup, rx_stock and rx_care (and ERPNext) together: one sidebar, one dashboard. No features of its own."
app_email = "alexanderapps6699@gmail.com"
app_license = "Proprietary"
# installed after these, so its sidebar's claims win: Item, Sales Invoice... open under RxPharm
# (Frappe: when two sidebars claim a doctype, the last-installed app wins)
required_apps = ["frappe", "erpnext", "rx_setup", "rx_stock", "rx_care"]

add_to_apps_screen = [
	{
		"name": "rxpharm",
		"logo": "/assets/rxpharm/images/rxpharm.svg",
		"title": "RxPharm",
		"route": "/desk/rx-home",
		# desk users only: a website user (a courier on rx_delivery's driver page, a customer on the
		# portal) isn't sent to the desk after login, but to their role's home page
		"has_permission": "rxpharm.apps_screen.can_use",
	}
]

# says so when another app installed later would take doctypes from the RxPharm sidebar
# rx_setup's limited desk (staff without Advanced) keeps this app's rail and Apps-screen icon:
# RxPharm is the staff's desk
rx_staff_desk = ["rxpharm"]

after_migrate = ["rxpharm.install.check_order", "rxpharm.install.tidy_optional_links"]
after_app_install = "rxpharm.install.tidy_optional_links"
after_app_uninstall = "rxpharm.install.tidy_optional_links"
after_install = "rxpharm.install.check_order"
