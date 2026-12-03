# RxPharm

One place for the pharmacy. RxPharm adds no features of its own: it ties ERPNext and the
pharmacy apps (rx_setup, rx_stock, rx_care) together.

| | |
|---|---|
| **Sidebar** | One sidebar grouped by the work: Sell, Buy, Stock, Care, Accounts, Reports, Setup. Everyday doctypes (Item, Sales Invoice, Purchase Receipt, Count Sessions…) are *claimed*: they open under RxPharm wherever they're opened from (Rx Home, a link, a URL). Links a purchasing or selling flow doesn't use are hidden (rx_setup). |
| **Dashboard** | Sales today, items at or under their reorder level, batches expiring in 90 days, refills due this week. |
| **Home** | Rx Home (rx_setup) is the landing page. |

**Install it last.** Frappe gives a doctype to the last-installed app whose sidebar claims it.
`bench migrate` prints which doctypes another app has taken if RxPharm isn't last.

The sidebar is built by `tools/gen_sidebar.py` (run from the repo root); ★ in the script
marks a claim. Edit the script, run it, commit the JSON.
