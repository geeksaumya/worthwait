# WorthWait design review

Open [the offline prototype](preview/index.html) from a local checkout. It uses fictional products and demo prices. The desktop and phone captures below are from Chrome. The prototype is the M0 wireframe, with typography, colors and interactions applied.

## Visual direction

![Hourglass concept](preview/mark.svg)

The provisional mark places a small W in the upper half of an hourglass. The lower half fills with sage. The serif wordmark and italic second line of the tagline give the page a slower reading rhythm. The four local illustrations share dark outlines and a limited palette. No commissioned marks, retailer logos, fetched images or external fonts are required.

| Token | Value | Use |
| --- | --- | --- |
| Paper | `#F8F6F1` | Main canvas |
| Forest | `#28483E` | Titles, icons, links and primary actions |
| Ink | `#252525` | Body copy and prices |
| Sage | `#C6D6A4` | Success and chart fill |
| Rose | `#D9B9AD` | Accent on sample price changes |
| Muted | `#5C665E` | Supporting text |
| Focus | `#935122` | Visible keyboard outline |
| Display / text | Georgia / Helvetica Neue with system fallbacks | Editorial headings and legible amounts |
| Layout | 1,180 px max, 86–90% page width, 580 px review column | Four products per row on desktop, two below 781 px, stacked product view on small screens |

## Screen map and captures

| Screen | What to check | Desktop | Phone |
| --- | --- | --- | --- |
| Explore | Hourglass, demo marker, synthetic catalogue and categories | [1440](screenshots/desktop-home.png) | [390](screenshots/mobile-home.png) |
| Search | Case-insensitive results. An empty query lists all products. | [1440](screenshots/desktop-search.png) | [390](screenshots/mobile-search.png) |
| Watchlist | Toggle a bookmark, open the item or remove it | [1440](screenshots/desktop-watchlist.png) | [390](screenshots/mobile-watchlist.png) |
| Product | Exact variant, seller, coverage, sample dates, prices and accessible table | [1440](screenshots/desktop-product.png) | [390](screenshots/mobile-product.png) |
| Amount | Full or partial amount bounded by remaining goal and virtual budget | [1440](screenshots/desktop-amount.png) | [390](screenshots/mobile-amount.png) |
| Review | Amount, resulting goal, available budget, disclosure, edit and cancel | [1440](screenshots/desktop-review.png) | [390](screenshots/mobile-review.png) |
| Confirmation | Savings receipt and optional preview of the mug dropping to ₹199 | [1440](screenshots/desktop-confirmation.png) | [390](screenshots/mobile-confirmation.png) |
| SaveCart | Per-product progress and price change | [1440](screenshots/desktop-savecart.png) | [390](screenshots/mobile-savecart.png) |
| History | Entries with product and virtual amount | [1440](screenshots/desktop-history.png) | [390](screenshots/mobile-history.png) |
| Admin | Sample counts, recent observations and deliberately disabled data entry | [1440](screenshots/desktop-admin.png) | [390](screenshots/mobile-admin.png) |

## Interaction rules

- The plan starts with a product, then an amount and review. Only confirmation changes the in-memory demo. No delivery address, payment fields, countdown, purchase receipt or false scarcity. The optional price change is a user-triggered demonstration for the mug. It sends no message.
- A demo budget of ₹10,000 keeps every sample reachable. On reload, allocations, bookmarks and the price change disappear. Production will require user-declared budgets, ownership and durable history. The prototype has one seller per variant. Multi-seller comparison, actual alerts and source permissions belong to later gates.
- Use descriptive text alongside colors. Provide keyboard-accessible buttons, a skip link, visible focus, inline validation and dated table alternatives. Respect reduced motion. Real-device testing, screen reader testing and a complete accessibility audit remain outstanding.
- At M3, review the actual Flask pages at both sizes, including empty, loading, stale and error states. Preserve provenance, explicit price basis and the distinction between virtual and transferred value.

## Future SaveCart states for design review

| Context | Information shown | Allowed action |
| --- | --- | --- |
| Virtual goal | Amount set aside, available budget, target and history | M5 review a release or move to another owned goal. Show both balances. No withdrawal claim. |
| Price change | Listing, time, shipping basis, potential remainder or shortfall | M6 opt in or mute. External retailer navigation must clearly identify who sells the item. Reporting a purchase is separate. |
| Sandbox | Persistent test label, fictional amount, selected test provider and reference | M11 simulate success, pending, rejection, recovery and reversal. No live credentials. |
| Partner review | Named approved custodian, destination, amount, fees, terms, available exit options, explicit consent and no order or delivery | M13–14 only. Continue to partner authorization or cancel. Keep controls unavailable before release approval. |
| Pending, failed or unknown | Accurate state, reference, next check and support | Check status without initiating another transfer. Only verified success gets a savings confirmation. |
| Confirmed partner transfer | Settled amount, reference, goal and time, distinct from virtual totals | Review supported reallocation or withdrawal, fees and status. Show any subsequent refund or reversal as its own linked event. |

Approval of the design does not grant financial, legal, data or commercial launch permission.
