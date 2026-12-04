"""Builds rxpharm/rxpharm/sidebar/rxpharm/rxpharm.json. ★ = claimed (opens under RxPharm)."""
import json
NOW = "2026-12-04 04:30:00.000000"
L = lambda label, to, kind="DocType", icon=None, claim=False, **kw: dict(type="Link", label=label, link_to=to, link_type=kind, icon=icon, claim=claim, **kw)
S = lambda label, icon, closed=False: dict(type="Section Break", label=label, icon=icon, closed=closed)
SPEC = [
	L("Home", "rx-home", "Page", "house"),
	L("Dashboard", "RxPharm", "Dashboard", "chart-column"),
	S("Sell", "shopping-bag"),
	L("POS", None, "URL", "monitor", url="/pos"),
	L("Sales Invoices", "Sales Invoice", icon="receipt", claim=True),
	L("Customers", "Customer", icon="users", claim=True),
	L("Quotations", "Quotation", icon="file-text", claim=True),
	L("Sales Orders", "Sales Order", icon="clipboard-list", claim=True),
	L("Delivery Notes", "Delivery Note", icon="truck", claim=True),
	L("Product Bundles", "Product Bundle", icon="package-plus", claim=True),
	L("Quotation Imports", "Rx Quotation Import", icon="file-search", claim=True),
	L("Customer Requests", "Rx Customer Request", icon="hand-helping", claim=True),
	L("Pings", "Rx Ping", icon="megaphone", claim=True),
	S("Buy", "shopping-cart"),
	L("Purchase Orders", "Purchase Order", icon="shopping-cart", claim=True),
	L("Purchase Receipts", "Purchase Receipt", icon="package-check", claim=True),
	L("Purchase Invoices", "Purchase Invoice", icon="file-text", claim=True),
	L("Material Requests", "Material Request", icon="clipboard-list", claim=True),
	L("Supplier Invoice Imports", "Rx Invoice Import", icon="file-input", claim=True),
	L("Suppliers", "Supplier", icon="building-2", claim=True),
	S("Stock", "package"),
	L("Items", "Item", icon="package", claim=True),
	L("Generics", "Rx Generic", icon="pill", claim=True),
	L("Batches", "Batch", icon="layers", claim=True),
	L("Stock Entries", "Stock Entry", icon="arrow-left-right", claim=True),
	L("Count", "rx-count", "Page", "scan-barcode"),
	L("Count Sessions", "Rx Stock Count Session", icon="clipboard-check", claim=True),
	L("Stock Advice", "stock-advice", "Page", "lightbulb"),
	L("Warehouses", "Warehouse", icon="warehouse", claim=True),
	S("More Stock", "boxes", closed=True),
	L("Stock Reconciliations", "Stock Reconciliation", icon="scale", claim=True),
	L("Pick Lists", "Pick List", icon="list-checks", claim=True),
	L("Count Sheets", "Rx Stock Count Sheet", icon="clipboard-list", claim=True),
	L("Shelf Locations", "Rx Shelf Location", icon="map-pin", claim=True),
	L("Logistic Areas", "Rx Logistic Area", icon="grid-2x2", claim=True),
	L("Demand Profiles", "Rx Demand Profile", icon="activity", claim=True),
	L("Stock Advice Log", "Rx Stock Advice", icon="list-checks", claim=True),
	S("Care", "heart-pulse"),
	L("Chronic Medication", "Rx Chronic Medication", icon="pill", claim=True),
	L("Refills Due", "Refills Due", "Report", "calendar-clock"),
	L("Health Checks", "Rx Health Check", icon="heart-pulse", claim=True),
	L("Referrals", "Rx Referral", icon="send", claim=True),
	L("Patient Vitals", "Patient Vitals", "Report", "activity"),
	L("Conditions", "Rx Condition", icon="stethoscope"),
	L("Test Types", "Rx Test Type", icon="test-tube"),
	S("Accounts", "landmark"),
	L("Payment Entries", "Payment Entry", icon="wallet", claim=True),
	L("Journal Entries", "Journal Entry", icon="book-open"),
	L("Customer Statement", "Customer Statement", "Report", "file-spreadsheet"),
	L("Statements", "Rx Statement Run", icon="mail", claim=True),
	L("Credit Customers", "Rx Credit Customer", icon="credit-card", claim=True),
	L("Insurance Claims", "Insurance Claims", "Report", "shield-check"),
	L("Write-offs", "Write-offs", "Report", "eraser"),
	S("Reports", "chart-column", closed=True),
	L("Sales and Expenses", "Sales and Expenses", "Report", "chart-line"),
	L("Customer Sales", "Customer Sales", "Report", "user-round-search"),
	L("Services Sold", "Services Sold", "Report", "stethoscope"),
	L("Gross Profit", "Gross Profit", "Report", "trending-up"),
	L("Stock Balance", "Stock Balance", "Report", "scale"),
	L("Stock Usage", "Stock Usage", "Report", "chart-bar"),
	L("Expired and Damaged", "Expired and Damaged", "Report", "calendar-x"),
	L("Stock by Area", "Stock by Area", "Report", "grid-2x2"),
	L("Area Utilisation", "Area Utilisation", "Report", "gauge"),
	L("Items by Location", "Items by Location", "Report", "map-pin"),
	L("Count Variance", "Count Variance", "Report", "diff"),
	L("Controlled Stock", "Controlled Stock", "Report", "lock"),
	L("Controlled Drug Register", "Controlled Drug Register", "Report", "book-lock"),
	L("Controlled Daily Consumption", "Controlled Daily Consumption", "Report", "chart-line"),
	L("Accounts Receivable", "Accounts Receivable", "Report", "arrow-down-to-line"),
	L("Accounts Payable", "Accounts Payable", "Report", "arrow-up-from-line"),
	L("General Ledger", "General Ledger", "Report", "book-open"),
	L("Profit and Loss", "Profit and Loss Statement", "Report", "chart-pie"),
	L("Pings Report", "Pings", "Report", "megaphone"),
	L("Requests Report", "Customer Requests", "Report", "hand-helping"),
	L("Invoice Imports Report", "Supplier Invoice Imports", "Report", "file-input"),
	L("Substitutions", "Substitutions", "Report", "repeat"),
	L("Demand Forecast", "Demand Forecast", "Report", "chart-line"),
	L("Stock Cover", "Stock Cover", "Report", "gauge"),
	L("Forecast Accuracy", "Forecast Accuracy", "Report", "target"),
	S("Setup", "settings", closed=True),
	L("Branches", "Rx Branch", icon="store", claim=True),
	L("Staff", "Rx Staff", icon="id-card", claim=True),
	L("Staff Access", "Staff Access", "Report", "shield"),
	L("Payment Methods", "Rx Payment Method", icon="banknote", claim=True),
	L("Pricing", "rx-pricing", "Page", "tag"),
	L("Price Lists", "Price List", icon="tags", claim=True),
	L("Insurers", "Rx Insurer", icon="shield-plus", claim=True),
	L("Insured Patients", "Rx Insured Patient", icon="contact", claim=True),
	L("Role Templates", "Rx Role Template", icon="user-cog"),
	L("Role Variants", "Rx Role Variant", icon="user-plus"),
	L("Rx Setup", "Rx Setup Settings", icon="settings"),
	L("Rx Stock Settings", "Rx Stock Settings", icon="settings"),
	L("Rx Care Settings", "Rx Care Settings", icon="settings"),
	L("Run History", "Rx Setup Run", icon="history"),
]
BASE = dict(added=0, child=0, collapsible=1, hidden=0, indent=0, is_default_module=0, keep_closed=0, open_in_new_tab=0, show_arrow=0)
items, in_section = [], False
for s in SPEC:
	if s["type"] == "Section Break":
		in_section = True
		# not indented: Frappe hides the icons of items under an indented section
		items.append({**BASE, "type": "Section Break", "label": s["label"], "link_type": "DocType", "icon": s["icon"], "indent": 0, "keep_closed": int(s["closed"])})
		continue
	row = {**BASE, "type": "Link", "label": s["label"], "link_type": s["link_type"], "child": int(in_section), "is_default_module": int(s["claim"])}
	if s.get("link_to"):
		row["link_to"] = s["link_to"]
	if s.get("url"):
		row["url"] = s["url"]
	if s.get("icon"):
		row["icon"] = s["icon"]
	items.append(row)
doc = {"app": "rxpharm", "creation": NOW, "docstatus": 0, "doctype": "Sidebar", "header_icon": "pill", "idx": 0, "items": items,
       "modified": NOW, "modified_by": "Administrator", "module": "RxPharm", "name": "RxPharm", "owner": "Administrator", "standard": 1, "title": "RxPharm"}
json.dump(doc, open("rxpharm/rxpharm/sidebar/rxpharm/rxpharm.json", "w"), indent=1)
open("rxpharm/rxpharm/sidebar/rxpharm/rxpharm.json", "a").write("\n")
print(len(items), sum(i["is_default_module"] for i in items), "claims")
