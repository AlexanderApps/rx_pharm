"""Builds RxPharm's navigation: one sidebar per RxPharm module, and the app's dock (the rail that
switches between them). Run from the repo root: python3 tools/gen_sidebar.py

Every entity a pharmacy uses is claimed (`is_default_module`) by exactly one RxPharm module, so
it opens under RxPharm whichever way it is reached (a link, search, a URL, a notification).
Another RxPharm module may list it too, unclaimed: a sidebar that lists an entity keeps you in it.
"""

import json
import os

NOW = "2026-12-06 15:20:00.000000"
L = lambda label, to, kind="DocType", icon=None, claim=True, **kw: dict(
	type="Link", label=label, link_to=to, link_type=kind, icon=icon, claim=claim, **kw
)
S = lambda label, icon, closed=False: dict(type="Section Break", label=label, icon=icon, closed=closed)

# module -> (folder, title, rail icon, items)
MODULES = {
	"RxPharm": (
		"rxpharm",
		"Home",
		"house",
		[
			L("Home", "rx-home", "Page", "house"),
			L("Dashboard", "rx-dashboard", "Page", "chart-column"),
		],
	),
	"RxPharm Sell": (
		"rxpharm_sell",
		"Sell",
		"store",
		[
			# a sidebar's first link is where the rail opens it: not the POS, a URL outside the desk
			L("Sales Invoices", "Sales Invoice", icon="receipt"),
			L("POS", None, "URL", "monitor", claim=False, url="/pos"),
			L("Customers", "Customer", icon="users"),
			L("Quotations", "Quotation", icon="file-text"),
			L("Customer Requests", "Rx Customer Request", icon="hand-helping"),
			L("Pings", "Rx Ping", icon="megaphone"),
			S("More", "ellipsis", closed=True),
			L("Sales Orders", "Sales Order", icon="clipboard-list"),
			L("Delivery Notes", "Delivery Note", icon="truck"),
			L("Product Bundles", "Product Bundle", icon="package-plus"),
			L("Quotation Imports", "Rx Quotation Import", icon="file-search"),
			S("Reports", "chart-column", closed=True),
			L("Customer Sales", "Customer Sales", "Report", "user-round-search"),
			L("Services Sold", "Services Sold", "Report", "stethoscope"),
			L("Substitutions", "Substitutions", "Report", "repeat"),
			L("Requests Report", "Customer Requests", "Report", "hand-helping"),
			L("Pings Report", "Pings", "Report", "megaphone"),
			L("Sales by ATC Group", "Sales by ATC Group", "Report", "chart-pie"),
		],
	),
	"RxPharm Stock": (
		"rxpharm_stock",
		"Stock",
		"package",
		[
			L("Items", "Item", icon="package"),
			L("Stock Entries", "Stock Entry", icon="arrow-left-right"),
			L("Count", "rx-count", "Page", "scan-barcode"),
			L("Count Sessions", "Rx Stock Count Session", icon="clipboard-check"),
			L("Batches", "Batch", icon="layers"),
			S("More", "ellipsis", closed=True),
			L("Generics", "Rx Generic", icon="pill"),
			L("ATC Codes", "Rx ATC Code", icon="book-open"),
			L("Warehouses", "Warehouse", icon="warehouse"),
			L("Stock Reconciliations", "Stock Reconciliation", icon="scale"),
			L("Pick Lists", "Pick List", icon="list-checks"),
			L("Count Sheets", "Rx Stock Count Sheet", icon="clipboard-list"),
			L("Shelf Locations", "Rx Shelf Location", icon="map-pin"),
			L("Logistic Areas", "Rx Logistic Area", icon="grid-2x2"),
			L("Demand Profiles", "Rx Demand Profile", icon="activity"),
			L("Stock Advice Log", "Rx Stock Advice", icon="list-checks"),
			S("Reports", "chart-column", closed=True),
			L("Stock Advice", "stock-advice", "Page", "lightbulb"),
			L("Stock Balance", "Stock Balance", "Report", "scale"),
			L("Stock Usage", "Stock Usage", "Report", "chart-bar"),
			L("Batch Item Expiry Status", "Batch Item Expiry Status", "Report", "calendar-clock"),
			L("Expired and Damaged", "Expired and Damaged", "Report", "calendar-x"),
			L("Count Variance", "Count Variance", "Report", "diff"),
			L("Stock Cover", "Stock Cover", "Report", "gauge"),
			L("Demand Forecast", "Demand Forecast", "Report", "chart-line"),
			L("Forecast Accuracy", "Forecast Accuracy", "Report", "target"),
			L("Stock by Area", "Stock by Area", "Report", "grid-2x2"),
			L("Area Utilisation", "Area Utilisation", "Report", "gauge"),
			L("Items by Location", "Items by Location", "Report", "map-pin"),
			S("Controlled Drugs", "lock", closed=True),
			L("Controlled Stock", "Controlled Stock", "Report", "lock"),
			L("Controlled Drug Register", "Controlled Drug Register", "Report", "book-lock"),
			L("Controlled Daily Consumption", "Controlled Daily Consumption", "Report", "chart-line"),
		],
	),
	"RxPharm Buy": (
		"rxpharm_buy",
		"Buy",
		"shopping-cart",
		[
			L("Purchase Orders", "Purchase Order", icon="shopping-cart"),
			L("Purchase Receipts", "Purchase Receipt", icon="package-check"),
			L("Purchase Invoices", "Purchase Invoice", icon="file-text"),
			L("Supplier Invoice Imports", "Rx Invoice Import", icon="file-input"),
			L("Suppliers", "Supplier", icon="building-2"),
			L("Material Requests", "Material Request", icon="clipboard-list"),
			S("Reports", "chart-column", closed=True),
			L("Invoice Imports Report", "Supplier Invoice Imports", "Report", "file-input"),
			L("Accounts Payable", "Accounts Payable", "Report", "arrow-up-from-line", claim=False),  # Money's
		],
	),
	"RxPharm Care": (
		"rxpharm_care",
		"Care",
		"heart-pulse",
		[
			L("Health Checks", "Rx Health Check", icon="heart-pulse"),
			L("Chronic Medication", "Rx Chronic Medication", icon="pill"),
			L("Refills Due", "Refills Due", "Report", "calendar-clock"),
			L("Referrals", "Rx Referral", icon="send"),
			L("Patient Vitals", "Patient Vitals", "Report", "activity"),
			# rx_pharmily's: kept only while it is installed (rxpharm.install.OPTIONAL)
			L("MediScope", "mediscope", "Page", "radar"),
			S("Setup", "settings", closed=True),
			L("Conditions", "Rx Condition", icon="stethoscope"),
			L("Test Types", "Rx Test Type", icon="test-tube"),
		],
	),
	"RxPharm Money": (
		"rxpharm_money",
		"Money",
		"wallet",
		[
			L("Payment Entries", "Payment Entry", icon="wallet"),
			# POS Next's shifts (not ERPNext's POS Opening/Closing Entry, which POS Next doesn't use)
			L("Till Openings", "POS Opening Shift", icon="lock-keyhole-open"),
			L("Till Closings", "POS Closing Shift", icon="lock-keyhole"),
			L("Journal Entries", "Journal Entry", icon="book-open"),
			L("Credit Customers", "Rx Credit Customer", icon="credit-card"),
			L("Statements", "Rx Statement Run", icon="mail"),
			L("Insurers", "Rx Insurer", icon="shield-plus"),
			L("Insured Patients", "Rx Insured Patient", icon="contact"),
			S("Reports", "chart-column", closed=True),
			L("Sales and Expenses", "Sales and Expenses", "Report", "chart-line"),
			L("Gross Profit", "Gross Profit", "Report", "trending-up"),
			L("Profit and Loss", "Profit and Loss Statement", "Report", "chart-pie"),
			L("Accounts Receivable", "Accounts Receivable", "Report", "arrow-down-to-line"),
			L("Accounts Payable", "Accounts Payable", "Report", "arrow-up-from-line"),
			L("Customer Statement", "Customer Statement", "Report", "file-spreadsheet"),
			L("Insurance Claims", "Insurance Claims", "Report", "shield-check"),
			L("Write-offs", "Write-offs", "Report", "eraser"),
			L("General Ledger", "General Ledger", "Report", "book-open"),
		],
	),
	"RxPharm Setup": (
		"rxpharm_setup",
		"Setup",
		"settings",
		[
			L("Branches", "Rx Branch", icon="store"),
			L("Staff", "Rx Staff", icon="id-card"),
			L("Staff Access", "Staff Access", "Report", "shield"),
			L("Pricing", "rx-pricing", "Page", "tag"),
			L("Price Lists", "Price List", icon="tags"),
			L("Payment Methods", "Rx Payment Method", icon="banknote"),
			S("Settings", "sliders-horizontal", closed=True),
			L("Rx Setup", "Rx Setup Settings", icon="settings"),
			L("Rx Stock Settings", "Rx Stock Settings", icon="settings"),
			L("Rx Care Settings", "Rx Care Settings", icon="settings"),
			L("Role Templates", "Rx Role Template", icon="user-cog"),
			L("Role Variants", "Rx Role Variant", icon="user-plus"),
			L("Run History", "Rx Setup Run", icon="history"),
		],
	),
}

BASE = dict(added=0, child=0, collapsible=1, hidden=0, indent=0, is_default_module=0, keep_closed=0, open_in_new_tab=0, show_arrow=0)
META = {"creation": NOW, "docstatus": 0, "idx": 0, "modified": NOW, "modified_by": "Administrator", "owner": "Administrator", "standard": 1}


def sidebar(module, title, spec):
	items, in_section = [], False
	for s in spec:
		if s["type"] == "Section Break":
			in_section = True
			# not indented: Frappe hides the icons of items under an indented section
			items.append({**BASE, "type": "Section Break", "label": s["label"], "link_type": "DocType", "icon": s["icon"], "keep_closed": int(s["closed"])})
			continue
		row = {**BASE, "type": "Link", "label": s["label"], "link_type": s["link_type"], "child": int(in_section), "is_default_module": int(s["claim"])}
		for k in ("link_to", "url", "icon"):
			if s.get(k):
				row[k] = s[k]
		items.append(row)
	return {**META, "app": "rxpharm", "doctype": "Sidebar", "header_icon": "pill", "items": items, "module": module, "name": module, "title": title}


def write(path, doc):
	os.makedirs(os.path.dirname(path), exist_ok=True)
	with open(path, "w") as f:
		json.dump(doc, f, indent=1)
		f.write("\n")


claims: dict[tuple[str, str], str] = {}
for module, (folder, title, _icon, spec) in MODULES.items():
	for s in spec:
		if s.get("claim") and s["type"] == "Link" and s["link_type"] != "URL":
			key = (s["link_type"], s["link_to"])
			assert key not in claims, f"{key} claimed by {claims[key]} and {module}"
			claims[key] = module
	pkg = os.path.join("rxpharm", folder)
	os.makedirs(pkg, exist_ok=True)
	open(os.path.join(pkg, "__init__.py"), "a").close()
	write(os.path.join(pkg, "sidebar", folder, f"{folder}.json"), sidebar(module, title, spec))

dock = {
	**META,
	"app": "rxpharm",
	"doctype": "Dock",
	"name": "rxpharm",
	"user": "",
	"items": [
		{"added": 0, "hidden": 0, "icon": icon, "link_to": module, "link_type": "Sidebar", "title": title}
		for module, (_f, title, icon, _s) in MODULES.items()
	],
}
write(os.path.join("rxpharm", "dock", "rxpharm", "rxpharm.json"), dock)
with open(os.path.join("rxpharm", "modules.txt"), "w") as f:
	f.write("\n".join(MODULES) + "\n")
print(len(MODULES), "sidebars,", len(claims), "claims")
