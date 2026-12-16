# Milestone 0 verification · 16 December 2026

## Scope

Tested the interactive design prototype on the feature branch. No Flask app, hosted database, live source, real account, payment adapter, money movement, ML model or deployment exists at this stage. [Screen captures](DESIGN.md) use synthetic data only.

## Automated checks

| Command | Result |
| --- | --- |
| `node --check docs/preview/preview.js` and `node --check docs/preview/sample.js` | Both parsed successfully. |
| `node --test tests/preview.test.cjs` | 5 passed, 0 failed. Exact rupee parsing, invalid inputs, potential differences, fixture shape and seven foreground/background combinations. |
| `node tests/preview.browser.cjs --screenshots` | Six complete flows passed in Chrome 159.0.8154.59 at widths 320, 390, 660, 768, 1024 and 1440 px. Captured ten screens each at 390 and 1440 px. |
| `git check-ignore -v .local/LEARNING_GUIDE.md .env .env.production instance/records.sqlite private/customer.csv` | All five matched the intended ignore rules. |
| `git ls-files -- .local` and `git diff --exit-code main -- ORIGINAL_POC.md` | No local notes tracked. Original baseline unchanged. |
| `git diff main --check` | No whitespace errors in branch changes. |
| `python3 -m http.server 8765 --bind 127.0.0.1 --directory docs/preview` and `curl --fail --silent --show-error --max-time 4 http://127.0.0.1:8765/` | Local bind and access were blocked inside the sandbox. With permission, the preview returned the expected HTML title and local asset paths. |

Environment used Node 26.5.1 and the available Playwright 1.62.1 package via `NODE_PATH`. The browser suite launches an isolated Chrome profile and opens the local HTML file. No npm packages were added to the application. The optional fresh npm install in the README was not performed in this environment.

The browser suite exercised category filtering, a literal HTML-like query, no results, mixed case and whitespace, keyboard activation, bookmarking, sample dates and ₹333 mean, invalid amounts, partial values with paise, editing, cancellation without an entry, before/after disclosure, receipt and reset. It checked horizontal overflow at each captured screen, disabled admin import, runtime errors and requests outside local files.

- **Full goal** — ₹300 set aside, latest price ₹199, potential remainder ₹101. Available budget stays ₹9,700.
- **Partial goal** — ₹150 set aside, latest price ₹199, shortfall ₹49. Adding ₹49 produces a second entry.
- **Multiple products** — after that ₹199 goal, adding ₹10.05 for a tote produces a distinct third entry and ₹9,790.95 available.

## Failures and fixes

1. Initial Git discovery found an unrelated parent. Local Git metadata writes and Chrome startup required sandbox permissions. Isolating the repository and running the approved commands resolved both. GitHub initially returned repository not found. After owner confirmation and review, the public repository was created and the branch hashes checked.
2. At 660 px, the camera overlapped the search input. The mobile artwork now has a width cap and fixed top spacing. An automated layout assertion guards the boundary. The smallest title and search hint were also shortened to fit.
3. The first browser assertion treated a line break in the disclosure as a literal space. Updated it to accept whitespace while requiring the full text. Reran all sizes.
4. Some initial Chrome screenshots repeated the page header at the bottom. Captures now use a single viewport, software rendering and a wait for image decoding and layout. Recaptured and visually checked the desktop and phone home screens and the mobile journey.

## Review boundaries

The publication review covered filenames, text patterns, example credentials, author metadata, asset origins and Git ignore behavior. The sample names and prices were created for the prototype. Illustrations are local SVGs, and fonts are system fallbacks. No third-party media or code bundles were imported. The supplied PoC contains example configuration values only. No project-wide open-source license was selected. Full CI scanning begins in M1.

Manual design acceptance remains open. Viewport tests in one browser cannot substitute for physical devices, cross-browser testing, assistive technology checks or full accessibility review. In-memory behavior cannot prove server authorization, atomicity, durable idempotency, reconciliation or legal suitability.
