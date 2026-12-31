# Catalogue and price data

[Revision 0001_catalogue](../migrations/versions/0001_catalogue.py) creates eight empty tables. [Revision 0002_admin_sessions](../migrations/versions/0002_admin_sessions.py) adds one session table. [Revision 0003_observation_recorders](../migrations/versions/0003_observation_recorders.py) adds operator attribution for new manual entries. Alembic records the revision separately. [SQLAlchemy models](../app/models) describe the application mapping. The connected interface reads the migrated catalogue. The separate offline exercise cannot write to these tables. Startup and migrations insert no fixtures. The browser test runner uses a temporary database for its 48 synthetic observations. The installer rejects production, existing datasets and nonempty product or seller tables. See the [relationship diagram](ARCHITECTURE.md#catalogue-relationships).

## Installation and recovery

Use the [local installation instructions](../README.md#try-it-locally). First confirm the intended database and its backup policy. The development default is `instance/worthwait.db`. The Flask CLI reads `DATABASE_URL` from the environment or a local environment file. Run from the repository root with the virtual environment active.

```sh
python -m flask --app app db heads
python -m flask --app app db upgrade
python -m flask --app app db current
python -m flask --app app db check
```

The current head is `0003_observation_recorders`. This revision leaves previous prices and their guards untouched. Earlier rows have no assigned recorder. Upgrading from `0001_catalogue` preserves catalogue rows and administrator identities. Repeating the upgrade at head preserves the rows. A successful metadata check covers differences detected by Alembic. Check triggers separately using the [integrity tests](../tests/test_models.py). Never use `create_all` or manual stamping to install this catalogue. They do not execute the trigger definitions.

SQLite uses generated columns, partial indexes and foreign key enforcement on each application connection. Use SQLite 3.31 or later. PostgreSQL tests exercise version 16. The migration role needs schema, table, index, function and trigger privileges. Run a single migrator before starting application traffic. SQLite reserves the writer before executing migration DDL. PostgreSQL runs the changes in a transaction.

To verify reversibility on a dedicated **empty test store**, run `python -m flask --app app db downgrade base` and then upgrade again. Reverting the recorder revision requires an empty recorder table and a live connection. It refuses to erase attribution. Reverting the session revision drops session state and signs all administrators out. Stop applications using that table first. Reverting the catalogue revision checks the original eight tables while blocking concurrent writes. It refuses a populated catalogue or offline SQL generation. For a store with data, preserve a verified backup and use a compatible forward migration or a tested restore into a separate database. Do not clear records to make a downgrade succeed.

Name search treats SQL wildcard characters literally. ASCII queries use the generated lowercase keys. For accented input SQLite uses a connection-local Python lowercase function. PostgreSQL requires the ICU `und-x-icu` collation for non-ASCII filters, including when the database default locale is C. Verify it with `SELECT lower('CAFÉ' COLLATE "und-x-icu")` before deployment. Lowercasing does not remove accents or normalize different Unicode representations. Substring queries can scan the catalogue.

## Implemented schema

| Table | Identity and integrity |
| --- | --- |
| products | ID, trimmed name and category, optional description, brand and image URL, active status, creation and update times. Generated lowercase name and category keys are indexed. Case conversion follows the database engine. |
| variants | Product FK, stable key unique within the product, JSON attributes such as size or colour. |
| sellers | ID, name, optional website, active status and creation time. Deactivation retains all references. |
| listings | Variant and seller FKs, seller SKU unique within that seller, optional unique canonical URL and active status. Lookups by variant support comparison. |
| datasets | A single row selects synthetic or real data. The fixed primary key permits only one designation per database. |
| sources | Dataset FK, source type, evidence reference and reuse status. Only synthetic manual samples can omit the reference. Pending and revoked sources cannot supply new prices. |
| administrators | Unique normalized username, scrypt password hash, active status and creation time. Membership in this table represents an administrator identity. No credentials are provisioned. |
| admin_sessions | Administrator FK as primary key, SHA-256 digest of a random login token and UTC expiry. Login replaces the row, logout removes it and reads reject expired sessions. Only one row per administrator can persist. |
| observation_recorders | Observation FK and primary key, administrator FK. Each new manual price and its recorder commit together. Triggers reject update or deletion. |
| price_observations | Listing and source FKs, positive integer price in paise, optional nonnegative MRP and shipping in paise, INR, price basis, availability and two UTC timestamps. Invalidation requires administrator, reason and time together. |

## Writing and correcting history

- The initial migration creates no administrator, source, dataset designation or sample. Before recording prices, a store must have a dataset designation and a reviewed source. A database status records a decision. It does not grant collection rights. See the [source register](SOURCE_REGISTER.md).
- Fetch the product through the listing’s variant and the seller through the listing. This prevents contradictory product and seller IDs on an observation. Listing URLs are identifiers only. Storing a URL never initiates a request.
- The ORM accepts timezone-aware observations and normalizes them to UTC. SQLite stores UTC clock values and the type restores UTC on read. PostgreSQL uses timezone-aware timestamps. The observed instant must be no later than the recorded creation instant. Use integer paise throughout. SQLite also checks the stored numeric type.
- The time index orders each listing's history. The partial unique index permits one active observation per listing, currency, price basis and instant. Equal amounts at different times are legitimate. The [price service](../app/prices.py) lets the index resolve simultaneous submissions. On a collision it rolls back, compares the entire normalized measurement including source, availability and optional amounts, then distinguishes an identical retry from a conflict. PostgreSQL locks matching identities for shared reading during entry. SQLite reserves the writer before validation of the related rows.
- Database triggers reject ordinary SQL updates to measurements, deletes, and new points from unapproved sources. An audited invalidation leaves the original value intact. The HTTP API performs invalidation and subsequent replacement as separate requests. An invalidated point is hidden even when selecting an earlier recording cutoff. To correct a measurement internally within one transaction, call `original.invalidate(actor, reason)`, flush the invalidation, add the replacement and commit. Roll back the entire transaction if any step fails. Filter by `invalidated_at IS NULL` for analysis. A second invalidation is rejected.
- Restrict direct database administration separately. Triggers do not protect against privileged schema changes. Use application connections with foreign keys and recursive triggers enabled on SQLite. The administrator Blueprint verifies the active session and CSRF token. Neither the user nor the public history response supplies the recorder identity.

## Price analysis

### Analytical definitions

- Read valid observations in ascending observation time for one listing, currency and basis. A trailing period ends at the latest visible sample and includes its lower boundary. An explicit UTC date range is inclusive. The recording cutoff limits later backfills. Approval and invalidation always reflect current visibility. Display coverage, count, source and last observed time. Never fill gaps. Joining plotted points is a visual guide only.
- Current is the latest point. Minimum, maximum and arithmetic mean are observation based. Round monetary results to paise and percentages to hundredths using half-up rounding on output. Change is current minus previous, divided by previous and multiplied by 100 for the percentage. Relative volatility is population standard deviation of observed price levels divided by mean, times 100. It measures dispersion, independent of direction. Withhold change and volatility below two samples or for undefined denominators.
- A reduction from MRP is 100 × (MRP − current) / MRP for a positive MRP. Historical difference is 100 × (current − mean) / mean, including the latest observation. With fewer than five observations withhold the historical verdict. Otherwise check within 2% of the minimum first, then within ±5% of the mean, then above or below the mean. These initial thresholds are heuristics. A listed MRP may itself be unreliable.
- Compare active listings of the same variant and one INR basis at a time. The default excludes shipping. Show the latest UTC occurrence of a tied minimum or maximum over the entire selected window, even when the visible table spans multiple pages. Show stock, timestamps and sources separately. Only explicitly in-stock measurements at most 24 hours old at the cutoff qualify for comparison under the provisional test rule. A seller snapshot is independent of the historical window.
- Coverage uses the observed endpoints. The day count is the distance between their UTC dates, so two observations on the same day span zero days. The largest consecutive observation gap is expressed in seconds. Sampling is irregular and a long interval does not imply a constant price.

### Numerical behavior

For integer paise values, let `n` be their count, `S` their sum and `Q` their sum of squares. Relative population volatility is `100 × sqrt(n × Q − S²) / S`. Python integers keep the subtraction exact even for very large adjacent prices. The [summary service](../app/analytics.py) uses Decimal for ratios and the square root. It rounds the displayed mean from the exact quotient and remainder.

The low rule checks `100 × current ≤ 102 × low`. The average rule checks `100 × abs(n × current − S) ≤ 5 × S`. Integer comparisons avoid moving a one-paise difference across a classification boundary due to rounding. An MRP comparison uses only the last reading in the window. Missing or zero MRP leaves the claimed reduction unknown. A negative result means the listed price exceeds that MRP.

### Forecast evaluation

Define a horizon and minimum coverage before training. Inspect spacing, gaps, seasonality and missing values with Pandas and NumPy. Build lag, rolling and calendar features using only information available at prediction time. Split chronologically, fit preprocessing on training data alone, then compare last observed price with scikit-learn linear regression and optionally random forest. Record the split, feature configuration, version, horizon, sample count, MAE and RMSE in rupees. Report MAPE only for valid denominators. Withhold the estimate for inadequate evidence, drift or no reliable gain. A sequence model would need a separate demonstrated benefit. Never offer a guaranteed future price.
