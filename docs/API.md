# HTTP API

## Implemented locally

`GET /api/v1/health` is a public readiness check. It opens a SQLAlchemy connection, executes `SELECT 1` and returns the connection to the pool. It needs no catalogue schema. The response never includes the database URL, driver, version or exception detail. API responses include `Cache-Control: no-store`.

| Request or condition | HTTP status | JSON response |
| --- | --- | --- |
| Database responds | 200 | `{"status":"ok"}` |
| Database connection or query fails | 503 | `{"error":{"code":"service_unavailable","message":"Service Unavailable"}}` |
| POST to the health endpoint | 405 | `{"error":{"code":"method_not_allowed","message":"Method Not Allowed"}}` |
| Unknown API route | 404 | `{"error":{"code":"not_found","message":"Not Found"}}` |

The check confirms SQL connectivity only. It cannot establish that migrations have run or retailer data is current. The site root redirects to the self-contained browser example at `/preview/index.html`. Preview forms never submit to the API.

## Persistence boundary

The [catalogue schema](DATABASE.md) exists independently of the HTTP contract. Migrations run through the Flask CLI. Catalogue and administrator endpoints still return 404. Creating a database does not authorize a source or create a login.

The proposed price reads resolve a product and seller from the observation’s listing. Include only valid points for a single price basis, with source type, source reference and observed time. The proposed correction endpoint records the actor, UTC time and reason. An invalidated point stays in audit history.

## Proposed endpoints

Only the health endpoint above is implemented. Prefix all paths below with `/api/v1`. Use JSON, except for multipart CSV ingestion. Retain legacy rupee fields in catalogue responses as exact decimal numbers on the wire. Use integer paise for new money fields and internal arithmetic. Use UTC ISO 8601 timestamps and explicit currency.

| Authorization | Methods and paths | Purpose |
| --- | --- | --- |
| public | GET `/products?search=mouse&category=audio&page=1&per_page=20`, `/products/{id}`, `/sellers` | Trimmed, case-insensitive, bounded listing and detail reads. No matches returns an empty collection. |
| public | GET `/products/{id}/prices`, `/products/{id}/analytics`, `/products/{id}/discount-analysis` | Filter by listing or unambiguous seller and variant. Include coverage, observation times, source, shipping and currency. |
| public | POST `/products/resolve` | Match a known HTTPS product URL to a stored listing. No network fetch or raw URL logging. Unknown listing returns 404. |
| public | GET `/products/{id}/sellers?variant_id=2` | Latest comparable observations per listing, each with its own timestamp, provenance, stock and price basis |
| public | GET `/products/{id}/prediction?listing_id=4` | Conditional estimate with horizon, evaluation date and limitations. Return unavailable with a reason for unsupported data. |
| admin session | POST `/admin/login`, `/admin/logout` | Authenticate and invalidate sessions |
| admin only | POST `/admin/products`, `/admin/sellers`, `/admin/prices`, PATCH `/admin/products/{id}`, `/admin/sellers/{id}` | Create and maintain records, including deactivation |
| admin only | POST `/admin/prices/import`, DELETE `/admin/prices/{id}` | Validated CSV report with row numbers and reasons, or audited invalidation of erroneous data |
| account | POST `/auth/register`, `/auth/login`, `/auth/logout` | Session lifecycle with CSRF protection and rate limits |
| owner | GET/POST `/watchlist`, DELETE `/watchlist/{id}`, POST `/manual-products`, GET/POST `/goals`, PATCH `/goals/{id}` | Private watchlist, manual entries, goals, targets and reconsideration |
| owner | GET `/budget`, POST `/budget/adjustments`, GET `/ledger?goal_id=12` | Virtual spending plan and product-specific event history |
| owner | POST `/goals/{id}/allocations`, `/goals/{id}/releases`, `/goals/{id}/reallocations`, `/goals/{id}/purchase-reports` | Validated virtual actions. Reallocation requires another owned goal. Reports never charge anyone. |
| owner | GET/PATCH `/alert-preferences/{watch_id}` | Explicit opt-in, threshold, channel and quiet hours |
| owner | GET `/account/export`, DELETE `/account` | Authenticated export and policy-bound deletion |

## Product analysis

A detail request returns identity, category, brand, description, permitted image, variants and listings. Select a single listing for charts, analytics and discount analysis. Reject ambiguous requests with 400. Accept inclusive UTC `from` and `to` filters and share a snapshot cutoff across the three reads. A known listing with no samples returns an empty array and null statistics. An unknown product returns 404.

Example synthetic history for GET `/api/v1/products/12/prices?listing_id=4&from=2026-11-29T00:00:00Z`.

```json
{
  "product_id":12, "variant_id":2, "seller_id":3, "listing_id":4,
  "currency":"INR", "basis":"excluding_shipping", "synthetic":true,
  "observations":[
    {"observed_at":"2026-11-29T10:00:00Z","price":319.00,"mrp":450,"availability":"in_stock","source_type":"manual","source_reference":"demo-5"},
    {"observed_at":"2026-12-06T10:00:00Z","price":300.00,"mrp":450,"availability":"in_stock","source_type":"manual","source_reference":"demo-6"}
  ]
}
```

For this window the analytics response reports count 2, current and minimum ₹300, maximum ₹319, mean ₹309.50, change −₹19 (−5.96%) and relative volatility 3.07%. Include coverage timestamps, freshness, source and units. Discount analysis returns 33.33% off the sample MRP and an insufficient-history status. Use [the same definitions](DATABASE.md) in HTML and JSON.

## Observation writes

POST `/admin/prices` takes a listing ID, observed instant with offset, price, optional MRP, currency, availability and source reference. Derive actor, source method and creation time server-side. Refuse invalid, conflicting, future or unauthorized observations. DELETE invalidates with an audit reason.

POST `/admin/prices/import` accepts a bounded CSV with header `product_name,seller_name,price,mrp,currency,availability,observed_at`. Match exactly one existing listing. Validate every row using the manual rules. Return counts and row-level reasons. Preview first, confirm the reviewed file digest and revalidate inside a transaction. If any row is invalid, write zero. Skip reported exact duplicates. Return inserted, rejected and skipped counts. Keep demo imports isolated.

## Optional virtual allocation

After authentication send POST `/api/v1/goals/12/allocations` with a CSRF token and a new `Idempotency-Key` for this operation. The server derives ownership from the session. Example with ₹300 available and a ₹300 goal in a synthetic dataset.

```json
{"amount_paise":30000,"currency":"INR"}
```

A successful first write returns 201 after commit. Retrying the identical command with the same key replays the saved outcome. Reject a different command using that key with 409.

```json
{"event_id":42,"goal_id":12,"mode":"virtual","allocated_paise":30000,"available_paise":0,"currency":"INR","money_moved":false,"order_placed":false}
```

If a comparable listing falls to ₹199, a new read may return `potential_remainder_paise: 10100`. No ledger mutation follows from this read. Example failure for an oversized request follows.

```json
{"error":{"code":"insufficient_budget","message":"Amount exceeds your available virtual budget."}}
```

Use 200 for reads and successful updates, 201 for creation, 400 for invalid data, 401 for missing authentication, 403 for denied roles, 404 for absent or inaccessible private objects, 409 for conflicts, 429 for throttling and 500 for unexpected errors. Return safe messages without tracebacks. Server-side validation and permission checks apply to every request.

No provider contract has been selected. No live transfer endpoints, secret fields or payment instructions exist. Virtual operations cannot select a live mode through a request parameter.
