# Preview verification

Tested on 16 December 2026 with Node 26.5.1, Playwright 1.62.1 and Chrome 159.0.8154.59. The prototype runs from local files in an isolated browser profile. The [README](../README.md) covers setup.

| Command | Result |
| --- | --- |
| `node --check docs/preview/preview.js` and `node --check docs/preview/sample.js` | Both scripts parsed successfully. |
| `node --test tests/preview.test.cjs` | Five tests passed, including exact INR parsing, validation, potential differences, fixture dates and ten foreground/background contrast checks. |
| `node tests/preview.browser.cjs --screenshots` | Six journeys passed at 320, 390, 660, 768, 1024 and 1440 CSS pixels. Captured [ten screens](DESIGN.md) at both 390 and 1440 pixels. |

## Browser coverage

The suite checks local image loading, category filtering, a literal HTML-like query, no results, case and whitespace, keyboard activation, bookmarking, sample dates and the ₹333 mean. It exercises invalid input, paise precision, editing, cancellation without an entry, disclosures, confirmation and reset. It also checks for horizontal overflow, external requests, browser errors and disabled admin import.

| Case | Verified outcome |
| --- | --- |
| Full mug goal | ₹300 set aside and a new price of ₹199 give a potential remainder of ₹101. Available budget stays ₹9,700. |
| Partial mug goal | ₹150 set aside at the new price leaves ₹49 still needed. Adding ₹49 creates a second history entry. |
| Multiple products | Adding ₹10.05 for a tote after completing the ₹199 goal creates a distinct third entry and leaves ₹9,790.95 available. |

## Limitations

Chrome viewport checks do not establish physical-device or cross-browser compatibility. Contrast checks cover a selection of color pairs. Full assistive technology testing is outstanding. The prototype has no backend. Its in-memory tests cannot establish server authorization, concurrency, durable idempotency, financial reconciliation or deployment readiness.
