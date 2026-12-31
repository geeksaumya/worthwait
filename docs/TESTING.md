# Verification

## Connected shopper interface

Verified 31 December 2026 on the connected application at `5761259`. See [the browser commands](../README.md#test-the-browser-flows) and [desktop and phone captures](DESIGN.md#connected-application-captures).

| Check | Result |
| --- | --- |
| Python 3.11.13 with SQLite and PostgreSQL 16 | 145 tests passed with both backends enabled. Migrated temporary SQLite files and disposable PostgreSQL schemas covered empty, malformed, unavailable and active records. Schema check found no pending operations. |
| [Connected HTTP tests](../tests/test_web.py) | Verified explicit fixture guards, placement of untrusted text, URL lookup without outbound requests, security headers, redacted 503 responses, current readings after a protected write, correction and source revocation. |
| [History calculations](../tests/test_analytics.py) | Repeated highs and lows retain their most recent UTC dates. A 101-point series showed the same extrema across both table pages. A shorter window changed the low date. |
| [Chrome journeys](../tests/web.browser.cjs) | At 320, 390, 660, 768, 1024 and 1440 CSS pixels, checked empty and populated catalogues, name and URL search, categories, keyboard navigation, seller and shipping filters, chart points and date labels, tab targets and missing observations. Without JavaScript or with the chart library blocked, six dated readings remained available. |
| Offline regression suite | 12 Node tests passed and six Chrome journeys covered the separate practice screens. |
| Dependency and privacy checks | Python package consistency passed. The pinned dependency audit and Git history scan found no reported issues. No credentials are needed for local read-only use. |

Review of the 390 px image exposed a split seller label and clipped endpoint markers. The selector now allows the field to shrink while the label stays together. The plot leaves space for whole markers. A repeated navigation timed out under a five-second browser assertion limit despite a successful server response. After increasing that test allowance to 15 seconds, the complete journey passed again. These checks establish functional behavior on emulated viewports. They do not measure production latency, validate real price sources or establish public availability.

## Price analytics, discount analysis and seller comparisons

Verified on 30 December 2026 using Python 3.11.13, SQLite and a dedicated PostgreSQL 16 instance. The local suite passed 77 tests and explicitly skipped 45 PostgreSQL cases with the server URL unset. With `TEST_POSTGRES_URL` set, all 122 tests passed. The 26 targeted [calculation](../tests/test_analytics.py) and [API](../tests/test_analysis_api.py) cases also passed with warnings treated as errors. The [setup instructions](../README.md#try-it-locally) cover both runs.

| Check | Observed result |
| --- | --- |
| Preview parity | Six fictional mug readings gave a ₹333 mean, ₹300 low, ₹360 high, −₹19 change, −5.96% change and 5.97% relative volatility. The inclusive seven-day window held two readings with a ₹309.50 mean. |
| Discount interpretation | Verified the five-observation minimum, the precedence of the low rule, the 2% and ±5% boundaries and changes of a single paise. Positive, zero, missing and below-price MRPs were handled independently. |
| Coverage and accuracy | Verified empty, single, flat and irregular series, zero denominators, offset dates, large integer amounts and half-paise ties. A 1,001-point series spanning multiple history pages retained its final price and one-paise increase in the analysis. |
| Evidence isolation | Checked cutoffs, backfills, revoked sources, inaccessible listing IDs, disabled sellers, invalidations, mixed shipping bases and different variants. Ambiguous selection and conflicting time filters returned 400. |
| Seller snapshots | The five-listing case required at most three SQL statements. A newer unavailable reading remained visible instead of an older in-stock reading. Only the recent, explicitly in-stock listing qualified. A seller with no data had a null observation. |
| [Live HTTP example](API.md#try-the-catalogue) | A temporary Flask server returned a ₹309.53 mean for ₹319.05 and ₹300.00. A 33.33% MRP reduction appeared alongside insufficient history for two readings. With five readings the latest price was near the recorded low. A second seller had no observations. |
| Regressions | All 12 preview tests and six Chrome viewport journeys passed. The migration check reported no pending changes. Dependency and Git secret scans reported no findings. |

The source is fictional. The calculations describe the sample, with no claim about a real retailer. No production load testing or connected browser charts are covered here.

## Manual observations and public price history

Verified on 18 December 2026. A clean Python 3.11 environment installed the pinned development requirements and passed `pip check`. Running `python -m pytest -q` locally passed 58 tests and explicitly skipped 38 PostgreSQL cases. With a separate `TEST_POSTGRES_URL`, all 96 tests passed on SQLite and PostgreSQL 16. The [price API tests](../tests/test_prices.py) use isolated stores and fictional data.

| Check | Evidence |
| --- | --- |
| Migrations and audit | An existing measurement survived upgrade to `0003_observation_recorders`, downgrade and reapplication without invented attribution. Populated recorder downgrade, direct update and deletion were rejected. |
| Amounts and timestamps | Verified exact JSON decimal and integer representations up to the signed 64-bit paise limit. Checked UTC offsets, fractional seconds, inclusive day boundaries, invalid calendar dates, missing offsets and future measurements. |
| Visibility | Tested seller, variant and shipping separation, ambiguous matches, deactivation, missing references, pending and revoked sources, disabled real sources, CSRF and anonymous access. No recorder identity or correction reason appeared in public results. |
| Ordering | Submitted records out of order. Checked ascending history, an empty interval and a late backfill excluded by the prior page's recording cutoff. |
| Competing writes | Two concurrent requests for different prices in one slot produced one 201 and one 409. Retrying an equivalent UTC instant and amount produced a duplicate response. A forced failure inserting the recorder rolled back the measurement. |
| Corrections | Invalidated a price, rejected repeated invalidation and recorded a replacement. The retained original remained visible to the operator. A prior cutoff could not reveal it publicly. |
| [Live curl walkthrough](API.md#try-the-catalogue) | On a temporary loopback server, inserted ₹300.00 before ₹319.05 and received the earlier ₹319.05 first. Confirmed 409 on retry, one point after invalidation, retained audit evidence and logout. |
| Regression and dependency checks | 12 Node tests and all six Chrome widths passed. The dependency audit and Git history scan reported no findings. |

The cutoff filters by recording time. Visibility changes can still change a later page. These checks cover fictional manual observations. No real feed, persistent CSV importer, analytical endpoint or connected chart was exercised.

## Earlier catalogue API and administrator access checks

Verified on 18 December 2026 with Python 3.11.13, SQLite and a separate PostgreSQL 16 server. The [setup instructions](../README.md#try-it-locally) cover environment selection. With no test server URL, 46 tests passed and 26 PostgreSQL cases skipped. With a dedicated `TEST_POSTGRES_URL`, all 72 tests passed. No retailer access, production credentials or real price history were used.

| Check | Observed result |
| --- | --- |
| [Migration lifecycle](../tests/test_migrations.py) | New stores reached `0002_admin_sessions`. An existing product survived upgrade, rollback to the catalogue revision and reapplication. A downgrade to base with catalogue data failed without losing rows or changing the revision. |
| [Operator access](../tests/test_auth.py) | Interactive provisioning stored a password hash. Tested absent keys, anonymous requests, login failure, CSRF rejection and rotation, secure cookie flags, expiry, deactivation, throttling and retry. Logout and replacement login both rejected the prior cookie. |
| [Public reads](../tests/test_catalogue.py) | Empty results, pagination, literal wildcards, trimmed filters, accents, inactive records, invalid IDs and exact URL resolution passed. Lookup succeeded with Python network helpers blocked. |
| [Protected changes](../tests/test_catalogue.py) | Verified authorization on every write, duplicate keys, size limits, invalid fields, seller and variant conflicts, edits and reactivation. An injected variant insert failure rolled back its product. A synthetic observation survived deactivation. |
| [Live curl walkthrough](API.md#try-the-catalogue) | Ran the documented commands on a temporary loopback Flask server. Verified empty results, 400, 401, 403 and 404. Created a fictional seller, product and listing, verified matching IDs, hid and restored the seller, then signed out. |
| Preview regressions | 12 Node tests and six Chrome viewport journeys passed without replacing the approved captures. |
| Dependency and secret checks | pip-audit reported no known vulnerabilities for the pinned requirements. Gitleaks reported no secrets in the scanned Git history. |

Two issues surfaced during verification. The default SQLite and PostgreSQL C-locale lowercase functions left uppercase É unchanged. Non-ASCII filters now use the [documented database-specific conversion](DATABASE.md) with a shared regression test. Error bodies lacked a trailing newline when viewed through consecutive curl calls. Returning JSON through Flask's response formatter separated the responses and kept headers such as Allow and Retry-After.

The curl check used a local development server. Distributed rate limiting, production HTTPS termination, live proxy behavior and public deployment remain unverified.

## Earlier Flask and database verification

Verified on 17 December 2026 using Python 3.11.13 and PostgreSQL 16.15. A second virtual environment installed the development requirements, passed `pip check` and ran the complete suite. See [setup and commands](../README.md#try-it-locally).

| Test | Result |
| --- | --- |
| `python -m pytest -q -rs` with no test server URL | 31 passed, 13 PostgreSQL cases skipped explicitly |
| Same command with a separate `TEST_POSTGRES_URL` | 44 passed, no skips. Tests verify the actual dialect, SQL execution, connection release and a bound parameter on both engines. |
| Migration lifecycle | Started from empty stores, checked the revision and schema against model metadata, downgraded an empty catalogue and upgraded again. Repeating the upgrade retained data. Downgrade with data was rejected before dropping any table. |
| Persistence | A fresh connection loaded ordered prices, computed search keys, variant attributes, UTC instants and source evidence after deactivation. |
| Data integrity | Tested invalid references, mixed datasets, duplicate and conflicting readings, invalid amounts, missing offsets and unsupported codes. Corrections kept the original. Bulk update, delete and SQLite replacement attempts failed. |
| Failure and recovery | An inaccessible SQLite path returned 503. Making the directory available restored 200. A simulated driver error verified redaction in the response and logs. |
| HTTP smoke test | GET health returned 200. POST returned 405 with an Allow header. Unknown API path returned JSON 404. Static HTML and the analysis script matched the preview files byte for byte. |
| Dependency and secret checks | pip-audit checked pinned Python requirements. Gitleaks scanned Git history with redaction. Neither reported findings in the local checks. |

The [workflow](../.github/workflows/ci.yml) provisions its own PostgreSQL service. SQLite cases use temporary files. PostgreSQL migration cases create and remove a fresh schema selected through the connection search path. Tests verify the active schema before applying DDL. Only use a dedicated test database. Scanners cover recognized vulnerabilities and patterns only. Metadata comparison alone does not check triggers. Separate tests exercise their behavior. Production deployment and backup restoration remain unverified.

## Browser preview

Tested on 16 December 2026 with Node 26.5.1, Playwright 1.62.1 and Chrome 159.0.8154.59. The prototype runs from local files in an isolated browser profile. The [README](../README.md) covers setup.

| Command | Result |
| --- | --- |
| `node --check` on each script under `docs/preview` | All five scripts parsed successfully. |
| `node --test tests/preview.test.cjs` | 12 tests passed. Covered INR and validation, goal differences, contrast, listing identity, dates, statistics, heuristics, CSV bounds, duplicate and conflict handling. |
| `node tests/preview.browser.cjs --screenshots` | Six journeys passed at 320, 390, 660, 768, 1024 and 1440 CSS pixels. Captured [14 screens](DESIGN.md) at both 390 and 1440 pixels. |

### Browser coverage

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

Chrome viewport checks do not establish physical-device or cross-browser compatibility. Contrast checks cover a selection of color pairs. Full assistive technology testing is outstanding. Local CSV preview accepts plain unquoted rows with the sample headings, a maximum of 100 records and 64 KiB. Preview actions remain local to the browser. These tests cannot establish server authorization, concurrency, durable idempotency, financial reconciliation or deployment readiness.
