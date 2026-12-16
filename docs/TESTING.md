# Preview verification

Tested on 16 December 2026 with Node 26.5.1, Playwright 1.62.1 and Chrome 159.0.8154.59. The prototype runs from local files in an isolated browser profile. The [README](../README.md) covers setup.

| Command | Result |
| --- | --- |
| `node --check` on each script under `docs/preview` | All five scripts parsed successfully. |
| `node --test tests/preview.test.cjs` | 12 tests passed. Covered INR and validation, goal differences, contrast, listing identity, dates, statistics, heuristics, CSV bounds, duplicate and conflict handling. |
| `node tests/preview.browser.cjs --screenshots` | Six journeys passed at 320, 390, 660, 768, 1024 and 1440 CSS pixels. Captured [14 screens](DESIGN.md) at both 390 and 1440 pixels. |

## Browser coverage

The suite checks local assets, name and URL search, category filters, literal HTML-like queries, empty results, keyboard actions, seller switches, period controls and the dated table. It exercises watchlists, target creation, removal and a reached threshold, manual and CSV input, virtual goal validation, edits, cancellation, confirmation and reset. Checks cover horizontal overflow, current price placement, browser errors and unexpected network requests.

| Case | Verified outcome |
| --- | --- |
| Clay House mug | Six observations, ₹300 latest, ₹360 maximum, ₹333 mean, −5.96% last change, 5.97% relative volatility and 33.33% off sample MRP. |
| Period change | Seven days includes two readings, mean ₹309.50. Historical assessment is withheld. Thirty days includes five readings. |
| Seller change | North Lane has a ₹10 increase. Studio Oak starts with no history. The chart never joins sellers. |
| Local import | Review two rows, reject a mixed invalid batch, add the clean file once and skip both duplicates on reimport. Manual entry rejects a negative value and updates the corresponding series with ₹187.50. |
| Full mug goal | ₹300 set aside and a new price of ₹199 give a potential remainder of ₹101. Available budget stays ₹9,700. |
| Partial mug goal | ₹150 set aside at the new price leaves ₹49 still needed. Adding ₹49 creates a second history entry. |
| Multiple products | Adding ₹10.05 for a tote after completing the ₹199 goal creates a distinct third entry and leaves ₹9,790.95 available. |

## Regression checks

An early layout regression caused 96 px of horizontal overflow at desktop width. Restoring the shared stylesheet rules corrected it. Phone review also led to moving the latest price above the chart. The suite now checks its initial position. Browser tests distinguish the detail heading from repeated activity entries and clear a retained search before checking all recent prices.

## Limitations

Chrome viewport checks do not establish physical-device or cross-browser compatibility. Contrast checks cover a selection of color pairs. Full assistive technology testing is outstanding. Local CSV preview accepts plain unquoted rows with the sample headings, a maximum of 100 records and 64 KiB. The prototype has no backend. Its in-memory tests cannot establish server authorization, concurrency, durable idempotency, financial reconciliation or deployment readiness.
