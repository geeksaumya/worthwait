# Catalogue and price data design

The Flask application connects to SQLite or PostgreSQL and executes a read-only readiness query. No domain tables or migrations have been introduced. The following schema is proposed. The static example uses in-memory objects only. See the [relationship diagram](ARCHITECTURE.md#proposed-relational-model).

| Relation | Fields, constraints and access |
| --- | --- |
| products | Primary ID, required trimmed name and category, optional brand, description and permitted image URL, active flag, created and updated UTC instants. Index normalized name and category. |
| variants | Primary ID, product FK, stable variant key, attributes such as size or colour. Unique key per product, including a default variant where appropriate. |
| sellers | Primary ID, required name, optional website, active flag and creation time. Disable without deleting historical references. |
| listings | Primary ID, variant and seller FKs, seller SKU, known canonical URL, active flag. Unique seller and SKU. Look up URLs by permitted host and product identity. |
| sources | Primary ID, source method (manual, CSV or approved API), evidence reference, reuse status and dataset designation. Production and demonstration data use separate stores. |
| price_observations | Primary ID, listing and source FKs, positive price in integer paise, nullable nonnegative MRP and shipping in paise, INR, availability, price basis, observed and created UTC instants, optional invalidation reason and actor. Source method and reference resolve through source. |
| administrators and imports | Password hash and role, import ID, actor, source, time and row outcomes. Audit corrections. Do not log raw files or credentials. |

The listing determines product and seller through foreign keys. Return their IDs in observation responses. One active point per listing, basis, currency and instant. Index this tuple in time order. Equal prices at different times are valid. Identical retries at the same instant are duplicates. Conflicting values require review. Preserve invalidated rows for audit. Enforce both application validation and database constraints.

## Analytical definitions

- Read valid observations in ascending observation time for one listing, currency and basis. Periods end at the latest sample and include the lower boundary. Display coverage, count, source and last observed time. Never fill gaps. Joining plotted points is a visual guide only.
- Current is the latest point. Minimum, maximum and arithmetic mean are observation based. Round only at display. Change is current minus previous, divided by previous and multiplied by 100 for the percentage. Relative volatility is population standard deviation of observed price levels divided by mean, times 100. It measures dispersion, independent of direction. Withhold change and volatility below two samples or for undefined denominators.
- A reduction from MRP is 100 × (MRP − current) / MRP for a positive MRP. Historical difference is 100 × (current − mean) / mean, including the latest observation. With fewer than five observations withhold the historical verdict. Otherwise check within 2% of the minimum first, then within ±5% of the mean, then above or below the mean. These initial thresholds are heuristics. A listed MRP may itself be unreliable.
- Compare the latest observations of the same variant in INR excluding shipping. Show stock, timestamps and sources separately. Never rank missing, stale or unavailable observations as the best offer. A snapshot is independent of the historical window.

## Forecast evaluation

Define a horizon and minimum coverage before training. Inspect spacing, gaps, seasonality and missing values with Pandas and NumPy. Build lag, rolling and calendar features using only information available at prediction time. Split chronologically, fit preprocessing on training data alone, then compare last observed price with scikit-learn linear regression and optionally random forest. Record the split, feature configuration, version, horizon, sample count, MAE and RMSE in rupees. Report MAPE only for valid denominators. Withhold the estimate for inadequate evidence, drift or no reliable gain. A sequence model would need a separate demonstrated benefit. Never offer a guaranteed future price.
