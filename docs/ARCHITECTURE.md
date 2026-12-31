# WorthWait architecture

## Running service

The [application factory](../app/__init__.py) builds a Flask application per call. [Configuration](../app/config.py) reads environment variables, validates supported URLs and selects the psycopg 3 driver for PostgreSQL. The shared [SQLAlchemy extension](../app/database.py) binds a distinct engine to each application. It creates no tables on startup.

The [health Blueprint](../app/routes/health.py) handles `GET /api/v1/health`. One read-only query checks connectivity. A connection context manager returns the connection even on exceptions. Database failure produces a short warning without driver diagnostics and HTTP 503. PostgreSQL uses pool pre-ping and five-second connection and pool wait limits. These settings do not impose a total deadline on query execution.

The root serves a Jinja catalogue. Search and product views call the same services as the JSON API. Server-rendered rows keep prices accessible without chart scripting. The browser loads Chart.js locally. The standalone prototype at `/preview/index.html` keeps its own fictional catalogue, CSV exercises and virtual SaveCart in memory and resets on reload. The [catalogue routes](../app/routes/catalogue.py) and [administrator routes](../app/routes/admin.py) operate on the migrated database separately. The [price service](../app/prices.py) supports synthetic manual entry and audited invalidation. [Public reads](../app/price_reads.py) provide history, descriptive statistics, historical discount comparisons and seller snapshots. Shopper accounts, notification delivery and financial services are outside this API.

[CI](../.github/workflows/ci.yml) runs the preview, exercises real SQLite and PostgreSQL migrations and queries, audits the pinned Python dependencies and scans Git history for exposed secrets. It has read-only repository permissions and no deployment step.

## Connected website

[Web routes](../app/routes/web.py) validate forms and selectors before calling the existing public services. Pasted HTTPS addresses stay in request bodies. Results use internal IDs. [Catalogue rows](../app/browse.py) choose an active listing by observation time and listing ID. One window query ranks listings per product and a second retrieves up to twelve readings per selected listing. The search page is bounded, although ranking cost still grows with history.

The product page uses one UTC cutoff for the selected series and same-variant seller snapshots. A single summary supplies both statistics and the discount explanation. [Chart rendering](../app/static/history.js) reads the exact dated table rows. Time spacing reflects observation intervals. Pagination is disclosed beside the chart. The table remains usable if scripts fail. Targets use integer paise in tab storage. [Watchlist code](../app/static/web.js) uses fresh JSON responses when the user returns.

The ordinary local catalogue starts empty. The [test fixture installer](../app/fixtures.py) requires an empty development store. The production configuration refuses synthetic catalogues, blocks fixture setup and excludes the offline exercise pages. This guard does not enable real observations. They still require a reviewed source and a separate ingestion and read policy.

## Catalogue access

The public API reads active catalogue records and resolves a submitted HTTPS URL against the local listing index. Product detail groups listings by exact variant. An inactive seller hides its listings without affecting another seller or removing observations. Product and seller names are display fields.

The administrator Blueprint guards management routes centrally. Operator provisioning is a separate CLI action. Login rotates the CSRF token, signs a short-lived cookie and records a digest in the database. One administrator can have one current session. Logout deletes only the matching session. Throttle login by direct client address and bound work across the process. A shared limiter and trusted proxy configuration are required before scaling out.

[Validation](../app/validation.py) limits field lengths and rejects unknown or duplicate fields. [Catalogue queries](../app/catalogue.py) bind search values as parameters and eagerly load the variants, listings and sellers for a detail request. Product creation inserts its first variant in the same transaction. Database exceptions roll back the request. The [API reference](API.md) covers public visibility, errors and session handling.

## Price observations

The [operator command](../app/synthetic_source.py) configures a fictional manual source in a dedicated synthetic store. The [price validator](../app/price_input.py) converts exact amounts into paise and normalizes timestamps to UTC. The response serializes rupee amounts as decimal JSON numbers.

One series identifies a listing, currency and shipping basis. Resolve active catalogue relationships before accepting a price or choosing a series. Require a single match. Restrict reads to current, approved synthetic manual observations. Filter by observation time and apply a separate recording cutoff to omit later backfills. Corrections and source withdrawal always take precedence over a cutoff.

Write the measurement and recording administrator in one transaction. Separate recorder attribution lets older observations keep an unknown author. A correction records the invalidating administrator, UTC time and reason on the original. A subsequent submission can reuse the vacated measurement slot. Only administrator requests can see operator IDs and correction notes.

## Analysis boundaries

The [HTTP routes](../app/routes/catalogue.py) validate selectors and reject repeated or unsupported query fields. History, analytics and discount analysis share one selection of visible measurements. Only history paginates the observations. The [summary service](../app/analytics.py) consumes observations in order, streamed in batches of 256. The running summary keeps the previous and current price, first and last time, largest gap, extrema and their most recent observation dates, count and two totals. The calculations use integer paise totals and a decimal square root. No aggregate rows need invalidation after corrections. Computation time grows with the number of eligible points. Seller comparison instead looks up the latest visible point per active listing of one variant. It shares the recording cutoff and shipping basis while remaining independent of the historical chart range. A correlated subquery selects one eligible measurement ID per listing, ordered by observation time. An outer join retains sellers without prices. Stock and age are evaluated after selection to avoid surfacing an older offer as current.

## Proposed service boundaries

```mermaid
flowchart TD
  B[Browser · Jinja HTML, CSS, JS and Chart.js] -->|HTTPS| F[Flask factory · web and API blueprints]
  F -->|validate input, session, ownership and CSRF| S[Catalogue, price history, analytics and comparison]
  S --> Q[SQLAlchemy queries and transactions]
  Q --> DB[(SQLite locally · PostgreSQL hosted)]
  W[Scheduled worker] -->|permitted observations| S
  W -->|read outbox and record deliveries| Q
  W -->|consented alerts| N[Notification channel]
  W --> A[Approved listing sources only]
  DB -->|permitted time series| E[Offline evaluation]
  F -->|admin session| I[Manual price entry and CSV review]
  I -->|validated observations| S
  E --> M[Pandas and NumPy quality checks · scikit-learn evaluation]
  F -. optional goals .-> G[SaveCart]
  G --> Q
  G -. isolated transfer commands .-> P[Provider adapter]
  P --> T[Test environment]
  P -. written approvals .-> R[Regulated partner]
  R -. verified events and statements .-> V[Event processing and reconciliation]
  V --> Q
```

One web service serves HTML and JSON. Use a shared service layer for server-rendered pages and API clients so validation and business rules do not drift. Route handlers parse transport details, check authentication and return safe errors. Explicit validators check types and bounds. Services scope reads to the current user and own transactions. SQLAlchemy represents relationships, queries and constraints. Add independent workers only when work needs scheduling or retries. See [contracts](API.md) and [decisions](DECISIONS.md).

## From lookup to analysis

Name and category queries return active products. A URL is matched against stored listing identities only. A match opens the exact seller and variant. An unknown URL yields a no-match result. Do not fetch it or log its parameters. The detail page reads the selected time series and latest comparable snapshots in one consistent snapshot. Changing the seller replaces the entire series. The chart, statistics and discount message share a single filtered response and accessible data table.

The local preview uses an offline SVG plot. The connected frontend uses Chart.js with a time axis and the same table. Tracking and alert preferences refer to a listing independently of any optional savings goal. Publishing price history has no dependency on accounts, providers or forecasting.

## Catalogue relationships

The [models](../app/models) and [migrations](../migrations/versions) implement these relationships. The store has at most one dataset designation. Each observation refers to one listing and one source. An administrator is required when invalidating a measurement. See [database rules](DATABASE.md).

```mermaid
erDiagram
  PRODUCT ||--o{ VARIANT : describes
  VARIANT ||--o{ LISTING : offered_as
  SELLER ||--o{ LISTING : offers
  DATASET ||--o{ SOURCE : scopes
  SOURCE ||--o{ OBSERVATION : attributes
  LISTING ||--o{ OBSERVATION : records
  ADMINISTRATOR |o--o{ OBSERVATION : invalidates
  ADMINISTRATOR ||--o| ADMIN_SESSION : authenticates
  ADMINISTRATOR ||--o{ OBSERVATION_RECORDER : records
  OBSERVATION ||--o| OBSERVATION_RECORDER : credits
```

## Proposed account and savings relationships

The following tables are outside the catalogue migration. Listing, variant and observation refer to existing catalogue records.

```mermaid
erDiagram
  USER ||--o{ WATCH : owns
  WATCH }o--|| LISTING : follows
  USER ||--o{ GOAL : sets
  GOAL }o--|| VARIANT : targets
  GOAL }o--o| LISTING : prices_against
  USER ||--o{ BUDGET : declares
  BUDGET ||--o{ LEDGER_EVENT : records
  LEDGER_EVENT ||--|{ POSTING : contains
  POSTING }o--o| GOAL : applies_to
  WATCH ||--o| ALERT_PREFERENCE : configures
  ALERT_PREFERENCE ||--o{ DELIVERY : permits
  OBSERVATION ||--o{ DELIVERY : triggers
  GOAL ||--o{ TRANSFER_INTENT : identifies
  TRANSFER_INTENT ||--o{ PROVIDER_EVENT : receives
  TRANSFER_INTENT ||--o{ RECONCILIATION_CASE : investigates
  TRANSFER_INTENT ||--o{ AUDIT_ENTRY : traces
```

| Component | Keys and invariants |
| --- | --- |
| Catalogue | Product retains name, category, optional brand, description, permitted image, active and timestamps. Variant has a stable identifier and attributes. Seller has name, optional validated URL and active flag. Listing binds a variant to a seller with a stable seller SKU. Preserve product and seller IDs in API projections through the listing. Deactivate without erasing history. |
| Observations | Primary IDs and foreign keys throughout. One active observation per listing, currency, price basis and UTC instant. Reject repeated identical samples, flag conflicting samples for review. Store observed and ingested UTC instants, positive integer paise, currency, optional nonnegative MRP and shipping, availability, source method and evidence reference. Index listing and observed time. Keep test series isolated. Corrections supersede bad points with a reason. |
| Accounts | Unique login identifier, password hash and session controls. Private manual products carry owner scope through all reads including search. Watch is unique per user and listing. Goal carries owner, exact variant, optional matching listing, target paise, currency and reconsideration date. |
| Ledger | Unique budget per owner and currency. Immutable events group signed integer postings to available, goal, reported spending or declared-budget offset. Sum per event and currency is zero. Enforce same-owner references. Unique budget and request key, with payload digest, outcome, actor, UTC timestamp and optional correction reference. |
| Alerts | Preference includes opt-in, threshold, timezone, quiet hours and channel. Unique delivery per preference, observation and trigger. Track status, attempts and next retry. |
| Partner | Separate stores per environment. Intent has owner, goal, amount, operation, request key, status and opaque partner reference. Provider event IDs are unique per provider and environment. Reconciliation cases record expected vs observed outcomes. Audit actions have actor, reason and time. No raw banking credentials or card details. Final schema depends on provider review. |

## Read and write flows

1. **Price history.** Resolve the requested product, variant and listing. Filter by permission, provenance, currency, price basis and date range. Read ascending observations. Compute latest, low/high, mean, relative volatility, previous change and percentage. Keep exact amounts until display rounding. Distinguish a missing previous value or zero denominator from 0%. Disclose coverage, seller, shipping and freshness. Use the PoC heuristics with an insufficient-history result under five observations. Separate the MRP discount from comparison with the historical mean. Never fabricate intervening prices.
2. **CSV.** Require an authorized admin. Bound upload bytes and rows, validate headers, dates, prices and existing identities, and flag ambiguous mappings. Preview accepted, duplicate and rejected rows with reasons. Reject a batch with invalid or conflicting rows. On confirmation skip exact duplicates, write new rows atomically and return an explicit import report. No arbitrary URL retrieval.
3. **Virtual allocation.** Authenticate and verify CSRF. In one transaction lock the owner's budget row in PostgreSQL, resolve idempotency, then check available funds, currency and goal ownership. Use serialized writes in local SQLite and run competing-write tests on PostgreSQL. Append balanced postings and store the response before commit. Only then display confirmation. Same key and payload replays the result. A changed payload conflicts. Correct errors with compensating events.
4. **Alerts.** Store an outbox record alongside a confirmed observation. A worker checks the previous comparable price, user consent and quiet hours, then records a deduplicated result or a bounded retry. Suppress stale, repeated and backfilled drops. Recompute potential remainder at display time. Never post ledger entries from a price event.
5. **Transfers.** Design for the sandbox first. Persist the intent and a unique operation key before attempting a partner call. Authenticate signed events, deduplicate, validate reference, amount, currency, environment and expected transitions, then commit the outcome and notification together. A browser redirect cannot prove success. Query the partner on timeout, reconcile events to statements, quarantine discrepancies and block repeat debits. Record refunds, reversals and withdrawals as linked operations. Use only authorized partner mechanisms for reallocations. Verify all controls before release.

### Example of balanced virtual entries

| Action in INR | Available | Mug goal | Reported spent | Declaration offset |
| --- | ---: | ---: | ---: | ---: |
| Declare ₹300 | +300 | 0 | 0 | −300 |
| Allocate ₹300 | −300 | +300 | 0 | 0 |
| Observed price falls to ₹199 | 0 | 0 | 0 | 0 |
| Report ₹199 purchase and close goal | +101 | −300 | +199 | 0 |

The price row illustrates the absence of a write. A partial ₹150 allocation at ₹199 leaves ₹49 still needed. No bank balances are inferred. A move between goals debits one goal and credits the other in the same event. Never count a reported purchase as a second partner withdrawal.

## Hosting plan

The [Netlify proxy mechanism](https://docs.netlify.com/manage/routing/redirects/rewrites-proxies/) can forward dynamic routes to a separately hosted application. Keep the browser on one origin. Preserve the public host, form bodies, status codes and cookies. Never cache authenticated or private responses. Validate direct-origin restrictions, forwarding headers and timeouts on staging. The static publish folder must contain only allowlisted assets. The Jinja templates and database connection belong on the Python server.

A possible pairing is [Flask with Gunicorn](https://render.com/docs/deploy-flask) and [managed PostgreSQL](https://render.com/docs/postgresql-creating-connecting) in the same region. No provider has been selected. Before provisioning, verify costs, retention, recovery, regional suitability and access controls. Gunicorn and deployment configuration are pending. See [configuration ownership](../MANUAL_ACTIONS.md) for the expected settings.

## Proposed delivery, security and operations

- **Deployment.** Run branch tests, dependency and secret checks, migration checks and browser smoke tests. Deploy an accepted revision through a protected environment to one HTTPS web service running Gunicorn with managed PostgreSQL. Version deployment configuration, keep credentials in host secrets, limit database privileges, disable debug, run migrations once and verify health, charts and restart persistence. Record cost before provisioning. The intended public entry uses Netlify to serve reviewed assets and forward dynamic paths to one Flask origin. Select the Python and database provider after reviewing cost and backup needs. Do not upload the repository root or the offline example. Verify POST redirects, CSRF, secure cookies, access-log redaction, cache isolation and direct-origin access before public routing.
- **Access control.** Require password hashing, rate limits, secure session cookies, CSRF, ownership checks and negative tests. No automatic fetch of user URLs. Restrict future outbound calls by approved host, address, redirect, response size and timeout. Minimize personal data. Document retention and export/deletion handling before accepting real accounts.
- **Operations.** Use request IDs, redacted structured logs, latency/error counts, job age and delivery failures. Set alert thresholds from observed traffic. Verify backup restoration in isolation and roll back to a compatible app revision after failed smoke tests. Back up before risky migrations. Rehearse failure handling and record actual results before launch.
- **Evaluation.** Use Pandas and NumPy to inspect gaps and sampling bias in permitted series. Split chronologically. Compare the last observed price with a scikit-learn regression using only prior information on held-out dates. Publish MAE, RMSE and coverage, or withhold forecasts. Test exact variant matches before estimating textual similarity.
- **Partner transfers.** Monitor pending age, duplicate events, reconciliation differences and withdrawal failures. Disable new transfer initiation during an incident while preserving status, support and recovery paths. Independent reviews and written authorizations remain mandatory. See [scope and financial boundaries](PRODUCT.md).
