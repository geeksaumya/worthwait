# Interface design

Open [the offline prototype](preview/index.html) from a local checkout. It uses fictional products and test prices. The desktop and phone captures below are from Chrome.

## Visual direction

<img src="preview/mark.svg" width="35" height="38" alt="WorthWait hourglass outline">

The hourglass is a single charcoal outline with a transparent interior. Its 1.4-unit stroke follows the original path in a 32 × 40 viewBox. The header displays it at 35 × 38 pixels on desktop and 29 × 32 pixels on smaller screens.

The desktop layout places the search field alongside a sunlit still life. At 660 px and below the still life yields its space to the full-width search field. Each result includes a product thumbnail and last observed price. Wider layouts also show trend lines. All imagery is served locally. See the [image provenance record](SOURCE_REGISTER.md).

## Typography

Display headings, product titles and body text request weight 350. Navigation, buttons, catalogue prices and notices use 400. The WorthWait wordmark, form labels, selected filters and key amounts use 500. Font sizes, line heights and spacing carry the hierarchy.

System fonts can map a requested weight to the nearest available face. On systems with only regular and bold Georgia, a fine background-colored edge lightens the display headings without changing their widths. Forced-color mode leaves that adjustment off.

## Palette and layout

| Token | Value | Use |
| --- | --- | --- |
| Ivory | `#FCF9F4` | Main canvas and search field |
| Warm beige | `#EFDFCE` | Editorial panel |
| Charcoal | `#272320` | Titles, body copy and prices |
| Muted rose | `#8E4149` | Price history headline, active navigation and bookmarks |
| Forest green | `#183E34` | Actions, links, chart and confirmation |
| Muted charcoal | `#635650` | Supporting text |
| Focus | `#935122` | Visible keyboard outline |
| Display / text | Georgia / Helvetica Neue with system fallbacks | Headings and amounts |
| Layout | 1,320 px catalogue, 580 px review column | One result per row. Chart and statistics share a row on large screens. The latest price leads the stacked phone view. |

## Connected application captures

| View | Desktop · 1440 px | Phone · 390 px |
| --- | --- | --- |
| Fresh catalogue, no products installed | [Search](screenshots/desktop-catalogue.png) | [Search](screenshots/mobile-catalogue.png) |
| Product list in a disposable test database | [Catalogue](screenshots/desktop-connected-home.png) | [Catalogue](screenshots/mobile-connected-home.png) |
| Product analysis with synthetic observations | [Chart and comparison](screenshots/desktop-connected-product.png) | [Chart and comparison](screenshots/mobile-connected-product.png) |

The connected interface uses the approved typography, imagery and hourglass. It identifies fictional records when they are present. Search accepts names and exact stored links. Open the dated rows to check the Chart.js plot without relying on color or hover. On small screens the latest recorded price comes before the graph. A stale flag keeps older observations distinct from current availability. Dates beneath the recorded low and high indicate when each price last appeared in this period.

## Offline screen map and captures

| Screen | What to check | Desktop | Phone |
| --- | --- | --- | --- |
| Explore | Name or stored URL, recent readings, changes and categories | [1440](screenshots/desktop-home.png) | [390](screenshots/mobile-home.png) |
| Search | Case-insensitive results. An empty query lists all products. | [1440](screenshots/desktop-search.png) | [390](screenshots/mobile-search.png) |
| Watchlist | Toggle a bookmark, open the item or remove it | [1440](screenshots/desktop-watchlist.png) | [390](screenshots/mobile-watchlist.png) |
| Product | Chart, latest price, seller statistics, comparison and discount evidence | [1440](screenshots/desktop-product.png) | [390](screenshots/mobile-product.png) |
| Short period | Seven-day filter, two prices and the insufficient-history message | [1440](screenshots/desktop-filtered.png) | [390](screenshots/mobile-filtered.png) |
| Observations | Inspect the time, source, MRP and availability of each sample | [1440](screenshots/desktop-observations.png) | [390](screenshots/mobile-observations.png) |
| Alert form | Set a threshold independently of savings | [1440](screenshots/desktop-alert.png) | [390](screenshots/mobile-alert.png) |
| Alerts | View a saved target for a specific seller | [1440](screenshots/desktop-alerts.png) | [390](screenshots/mobile-alerts.png) |
| Amount | Full or partial amount bounded by remaining goal and virtual budget | [1440](screenshots/desktop-amount.png) | [390](screenshots/mobile-amount.png) |
| Review | Amount, resulting goal, available budget, disclosure, edit and cancel | [1440](screenshots/desktop-review.png) | [390](screenshots/mobile-review.png) |
| Confirmation | Savings receipt and optional preview of the mug dropping to ₹199 | [1440](screenshots/desktop-confirmation.png) | [390](screenshots/mobile-confirmation.png) |
| SaveCart | Per-product progress and price change | [1440](screenshots/desktop-savecart.png) | [390](screenshots/mobile-savecart.png) |
| History | Entries with product and virtual amount | [1440](screenshots/desktop-history.png) | [390](screenshots/mobile-history.png) |
| Admin | Local simulation of manual entry, reviewed CSV and recent observations | [1440](screenshots/desktop-admin.png) | [390](screenshots/mobile-admin.png) |

## Interaction rules

- Search accepts names, brands, sellers, categories and known sample URLs. Results show one listing per product, ordered by observation time. A new price for another seller can change which listing appears first.
- Detail opens on the chosen seller. Periods end at its latest observed instant. The chart, summary, dated records and discount analysis update together. Changing sellers opens their full history. The comparison always shows each seller’s latest observation. A missing sample has no price. See [calculation rules](DATABASE.md).
- Tracking and threshold alerts are independent of SaveCart. Saving an alert adds the listing to the watchlist. Removing a bookmark leaves the alert intact. Remove the alert via **Edit alert**. No background delivery occurs.
- The admin simulation accepts fictional observations in this tab only. No credentials are collected. The catalogue forms illustrate the protected editing surface and are disabled.
- The optional savings plan starts with a product, then an amount and review. Only confirmation changes the in-memory exercise. No delivery address, payment fields, countdown, purchase receipt or false scarcity. The optional price change is a user-triggered demonstration for the mug. It sends no message.
- A virtual budget of ₹10,000 keeps every sample reachable. On reload, allocations, bookmarks and the price change disappear. Production will require user-declared budgets, ownership and durable history. The virtual goal retains its reference seller when another seller is viewed.
- Use descriptive text alongside colors. Provide keyboard-accessible buttons, a skip link, visible focus, inline validation and dated table alternatives. Respect reduced motion. Real-device testing, screen reader testing and a complete accessibility audit remain outstanding.
