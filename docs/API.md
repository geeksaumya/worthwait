# HTTP API

## Implemented locally

`GET /api/v1/health` is a public readiness check. It opens a SQLAlchemy connection, executes `SELECT 1` and returns the connection to the pool. It needs no catalogue schema. The response never includes the database URL, driver, version or exception detail. API responses include `Cache-Control: no-store`.

| Request or condition | HTTP status | JSON response |
| --- | --- | --- |
| Database responds | 200 | `{"status":"ok"}` |
| Database connection or query fails | 503 | `{"error":{"code":"service_unavailable","message":"Service Unavailable"}}` |
| POST to the health endpoint | 405 | `{"error":{"code":"method_not_allowed","message":"Method Not Allowed"}}` |
| Unknown API route | 404 | `{"error":{"code":"not_found","message":"Not Found"}}` |

The check confirms SQL connectivity only. It cannot establish that migrations have run or retailer data is current. The root renders the connected catalogue. The standalone exercises at `/preview/index.html` remain separate in development.

## Browser routes

| Request | Result |
| --- | --- |
| `GET /` | Search names and filter by category. Default order is latest observed price, excluding shipping. Use `order=added` for new products. Each page contains up to 12 active products. |
| `POST /search` | Submit `search` and optional `category` as form fields. A stored HTTPS link redirects with 303 to its internal product and listing IDs. Unknown links return a generic 404 without reflecting the submitted link or contacting its host. Names redirect to filtered results. |
| `GET /products/{id}` | Select an active listing or variant. The default is the first active listing by variant and listing ID. Use `listing_id`, `variant_id`, `basis`, `days=7`, `days=30` or omit days for all history. A chart and table page contains up to 100 observations. High and low dates identify the latest occurrence in UTC. Statistics use the full selection. |
| `GET /watchlist`, `GET /alerts` | Tab-local preferences. JavaScript fetches fresh product and analytics responses on page load. No account, scheduled monitoring or delivery. |

These HTML routes share the database services used by the JSON API. In production, a synthetic database blocks catalogue and administration requests with 503. Static exercises and fixture installation are disabled. A successful connectivity check alone cannot establish readiness for users.

## Catalogue

Prefix each path with `/api/v1`. Except for the CSRF bootstrap and login, every `/admin` route requires an active administrator session. Send `X-CSRF-Token` for every admin POST or PATCH, including login and logout. Public lookups never require an account.

| Method | Path | Behavior |
| --- | --- | --- |
| GET | `/products?search=mug&category=home&page=1&per_page=20` | Active products in ascending ID order. Trimmed literal name substring and exact category. Both ignore letter case. Blank filters are ignored. |
| GET | `/products/{id}` | Product, its variants and each active listing with an active seller. Includes brand, description, image URL, UTC timestamps, attributes, SKU and IDs. |
| GET | `/sellers?page=1&per_page=20` | Active sellers, ordered by ID. |
| POST | `/products/resolve` | Send `{"url":"https://shop.example/mug"}`. An exact stored match after trimming returns `product_id`, `variant_id`, `listing_id` and `seller_id`. Inactive or unknown listings return 404. No DNS lookup or network fetch. |
| GET | `/admin/csrf` | Issue or reuse a CSRF token bound to the signed cookie. |
| POST | `/admin/login` | Accept username and password. Return a new cookie and a rotated `csrf_token`. |
| POST | `/admin/logout` | Revoke the matching database session and clear the cookie. |
| POST | `/admin/products`, `/admin/sellers` | Create a record, returning 201 and its representation. Product creation also inserts the first variant atomically. |
| GET, PATCH | `/admin/products/{id}`, `/admin/sellers/{id}` | Read or update a record, including inactive ones. Set `is_active` to false to hide publicly or true to restore. Preserve all history. |
| POST | `/admin/products/{id}/variants` | Add a variant by unique `variant_key` and optional `attributes`. |
| POST | `/admin/variants/{id}/listings` | Add a listing for an active product and seller using `seller_id`, `seller_sku` and optional `canonical_url`. |

An empty collection returns 200 with `{"items":[],"page":1,"per_page":20,"total":0}`. Page numbers range from 1 to 100000 and page size from 1 to 100. Filters are limited to 200 characters for search and 120 for category. An out-of-range page within these limits returns an empty list with the matching total. Repeated and unknown parameters return 400.

Send UTF-8 JSON objects up to 32 KiB. Duplicate and unknown fields are invalid. The following limits apply after trimming printable text.

- Products require `name` (200 characters) and `category` (120). Optional fields are `brand` (120), `description` (4000) and `image_url`. A first variant defaults to key `default`. A custom key can be supplied at creation.
- Sellers require `name` (180) and may include `website_url`. Names can repeat. Reference records by positive integer ID. PATCH accepts a subset of display fields and a boolean `is_active`. Send null to clear an optional field.
- A variant key is limited to 160 characters. Supply up to 16 attributes with names up to 64 characters and values up to 160 characters or integers between −2147483647 and 2147483647. A SKU is limited to 180 characters and unique within its seller. A stored canonical URL is unique across listings.
- Use only public HTTPS URLs with a domain, up to 2048 characters. Omit credentials, fragments, personal parameters and tracking tags. Query strings are significant for matching. The server treats URLs as identifiers. Only add approved public metadata and images. See [source permissions](SOURCE_REGISTER.md).

A rejected request returns an error object such as `{"error":{"code":"bad_request","message":"Duplicate JSON field."}}`. Invalid input returns 400, absent authentication or incorrect credentials 401, denied access or invalid CSRF 403, missing records 404, unsupported methods 405, uniqueness conflicts 409, oversized JSON 413 and throttled login 429. Unexpected server failures return a generic 500. Missing session configuration or a failed database operation can return 503.

## Price observations

All price routes use the `/api/v1` prefix. They serve **fictional manual data only**. The [source register](SOURCE_REGISTER.md) records the scope. A fresh database contains no observations. The CLI command `python -m flask --app app init-test-source test-manual` explicitly designates a dedicated store as synthetic and registers a public source label. Use only fictional data in that store. Repeating the command leaves an existing approved manual source intact. It cannot convert a real store or reinstate a withdrawn source.

| Method and path | Access | Result |
| --- | --- | --- |
| POST `/admin/prices` | Administrator and CSRF | 201 with the committed observation, its ID and resolved product, variant, listing and seller IDs |
| GET `/products/{id}/prices` | Public | 200 with one ordered series and its recording cutoff |
| GET `/admin/prices/{id}` | Administrator | 200 with recorder ID and any private correction evidence |
| DELETE `/admin/prices/{id}` | Administrator and CSRF | 200 with the invalidated original. Send `{"reason":"Transposed digits"}`. The measurement remains stored. |

### Recording

Example request for a fictional listing, assuming listing 4 and an approved test source already exist.

```json
{
  "listing_id": 4, "source_reference": "test-manual",
  "price": 319.05, "mrp": 450, "shipping_paise": 0,
  "currency": "INR", "price_basis": "excluding_shipping",
  "availability": "in_stock", "observed_at": "2025-01-01T15:30:00+05:30"
}
```

- Supply `listing_id` or an unambiguous `product_id` and `seller_id`. An optional `variant_id` can narrow the match. All supplied identities must agree and be active. Specify exactly one `source_reference` or `source_id`. The CLI accepts a 1–100 character public label starting with an ASCII letter or digit, followed by letters, digits, dots, underscores or hyphens. Omit personal data, credentials and URLs.
- Require `currency` set to `INR` and a positive price. MRP and shipping may be null or nonnegative. Zero shipping means known zero. For each amount choose a numeric or plain decimal rupee field (`price`, `mrp`, `shipping`) with up to two fractional digits, or its integer `_paise` field. Maximum 9223372036854775807 paise. Responses preserve exact decimal numbers for price and MRP plus integer paise. Use a decimal-aware parser for large amounts.
- `price_basis` defaults to `excluding_shipping`. Use `including_shipping` only for an already inclusive price. No shipping is added automatically. `availability` accepts `in_stock`, `out_of_stock` or the default `unknown`.
- Supply an ISO timestamp including seconds and `Z` or a signed offset. Use up to six fractional digits. Future observations are invalid. The server supplies the recording time, source method, synthetic designation and operator identity.
- One listing, currency, basis and UTC observation instant can have one active record. An identical retry returns 409 `duplicate_observation`. Changed details in that slot return 409 `observation_conflict`. Neither overwrites data. Missing identities return 404, ambiguous matches or malformed fields 400, and unavailable source permissions 403.
- To correct an error, invalidate the original with a nonblank reason up to 500 characters. A second invalidation returns 409. Submit the replacement separately. Until it succeeds the old point remains excluded. Earlier rows with no recorder attribution have a null `recorded_by_id`.

### Reading a series

GET `/api/v1/products/12/prices?listing_id=4&from=2025-01-01&to=2025-01-31` selects the January observations for a single listing. Use `seller_id` and optionally `variant_id` to select by seller. Multiple matching listings return 400. A product with no active listings returns an empty series when no selector was supplied. A missing product or explicit nonmatching selector returns 404.

Dates include the entire UTC day. Offset timestamps use inclusive instant bounds. Encode a plus sign in a query string as `%2B`. The default `basis` is `excluding_shipping`. Page numbers start at 1 and stop at 100000. The default `per_page` is 365, maximum 1000. Results are oldest first. Reuse the returned `as_of` on consecutive pages to exclude later recording timestamps. This cutoff does not freeze concurrent edits. Invalidation and source withdrawal always hide affected records. Restart pagination after a correction.

Example response for one fictional observation.

```json
{
  "product_id": 12, "variant_id": 2, "seller_id": 3, "listing_id": 4,
  "currency": "INR", "basis": "excluding_shipping", "synthetic": true,
  "window": {"from": "2025-01-01T00:00:00Z", "to": "2025-01-31T23:59:59.999999Z", "days": null},
  "as_of": "2025-02-01T11:00:00Z", "page": 1, "per_page": 365, "total": 1,
  "observations": [
    {
      "id": 7, "observed_at": "2025-01-01T10:00:00Z", "created_at": "2025-01-01T10:01:00Z",
      "price": 319.05, "price_paise": 31905, "mrp": 450.00, "mrp_paise": 45000,
      "shipping_paise": 0, "availability": "in_stock",
      "source_type": "manual", "source_reference": "test-manual"
    }
  ]
}
```

## Price analysis and seller comparison

The following public reads operate on approved fictional measurements. The [calculation definitions](DATABASE.md#analytical-definitions) describe the evidence limits. The API never contacts a retailer.

| GET path under `/api/v1` | Selection | Result |
| --- | --- | --- |
| `/products/{id}/analytics` | Same listing, basis and time filters as history | Current, previous, minimum, maximum and mean price, signed change, percentage change and relative volatility |
| `/products/{id}/discount-analysis` | Same filters as analytics | Historical interpretation, explanation, rule thresholds and a separate claimed MRP discount |
| `/products/{id}/sellers` | `variant_id`, `basis`, `as_of`, `page`, `per_page` | A dated observation or null for every matching active listing, in seller and listing ID order |

### Select comparable observations

Send `listing_id` or an unambiguous combination of `seller_id` and `variant_id`. The default basis is `excluding_shipping`. Select `including_shipping` explicitly to analyze prices recorded on that basis. The server never converts between them.

History, analytics and discount analysis accept three window choices.

- Omit dates for all visible history.
- Use inclusive `from` and/or `to` dates or offset timestamps.
- Use `days=7` or `days=30` for the preview periods. A positive integer up to 3650 is accepted. The window ends at the most recent eligible observation and includes the instant exactly that many days earlier. Do not combine `days` with explicit dates.

Reuse the `as_of` value from history for both calculations and the seller comparison. The recording cutoff excludes later backfills. Withdrawal of source approval or a correction still takes effect. Statistics cover **all** matching observations. Pagination parameters on either calculation return 400. A historical date range on the seller comparison also returns 400.

### Interpret the response

The analysis responses share the listing identity, currency, shipping basis, `synthetic` flag, `as_of` and `window` with history. Coverage includes `observation_count`, `first_observed_at`, `last_observed_at`, `history_days` (difference between UTC calendar dates), `largest_gap_seconds` and `latest` with source, timestamps, shipping and stock. Null endpoints mean the requested bound was open or there was no anchor for a trailing window. A singleton has a zero-day span. Empty windows have null prices and coverage dates. Change and volatility require two readings.

An excerpt from the analytics response for two fictional readings of ₹319.05 and ₹300.00 shows the signed change and relative volatility. The latest listed MRP is ₹450.

```json
{
  "observation_count": 2, "history_days": 7, "largest_gap_seconds": 604800,
  "current_price": 300.00, "previous_price": 319.05,
  "minimum_price": 300.00, "maximum_price": 319.05, "average_price": 309.53,
  "price_change": -19.05, "percentage_change": -5.97, "volatility_percent": 3.08
}
```

In the discount response for the same two readings, the 33.33% figure refers only to MRP. Two observations are too few to judge the price against its history.

```json
{
  "method": "heuristic", "status": "insufficient_history",
  "message": "At least five observations are needed for a historical comparison.",
  "current_price": 300.00, "mrp": 450.00, "claimed_discount_percent": 33.33,
  "historical_average": 309.53, "historical_low": 300.00,
  "difference_from_average_percent": -3.08
}
```

When there are at least five readings, the service checks `near_recorded_low` first, then `near_historical_average`, then `above_historical_average` or `below_historical_average`. Decisions use unrounded values. The latest positive MRP is used only if it belongs to the latest point. Absent or zero MRP yields null. A negative claimed discount means the selling price exceeds the listed MRP.

### Seller snapshots

Supply `variant_id` when a product has multiple variants. The service retains distinct listings from the same seller. Each item supplies `seller_id`, `seller_name`, `listing_id`, `seller_sku`, `latest`, `freshness` and `eligible_for_comparison`. Sellers with no visible evidence have `latest: null`. Results default to 20 per page, with a maximum of 100.

A reading more than 24 hours old at `as_of` is `stale`. Newer readings, including the exact 24-hour boundary, are `recent`. A listing without a reading has the status `missing`. This provisional test threshold also appears as `stale_after_hours`. Eligibility requires a recent, explicitly in-stock reading. The API never falls back to an older in-stock observation when a newer observation reports unavailable stock. It provides no retailer ranking or purchase recommendation.

## Try the catalogue

Use a fresh **disposable local store** in a terminal with the [virtual environment](../README.md#try-it-locally) active. These examples use Bash, curl and jq. Use a unique temporary password of 15–256 characters at the hidden prompts. The server has no default credentials.

```sh
export WORTHWAIT_ENV=development
export DATABASE_URL="sqlite:///$(mktemp -d)/test.db"
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
python -m flask --app app db upgrade
python -m flask --app app init-test-source test-manual
python -m flask --app app create-admin operator
python -m flask --app app run --host 127.0.0.1 --port 5056 --no-debugger --no-reload
```

In a second terminal, use the same virtual environment. Check the empty collection, invalid page (400), missing product (404) and anonymous write (401).

```sh
base=http://127.0.0.1:5056/api/v1
curl -sS "$base/products"
curl -i "$base/products?page=0"
curl -i "$base/products/999"
curl -i -X POST "$base/admin/sellers"
```

Sign in, create fictional records, then verify the detail, link and deactivation behavior. The password travels through standard input. The cookie file is temporary. Keep the session and its CSRF token private.

```bash
(
  set -eu
  set -o pipefail
  jar=$(mktemp)
  trap 'rm -f "$jar"' EXIT
  csrf=$(curl -fsS -c "$jar" "$base/admin/csrf" | jq -er .csrf_token)
  csrf=$(python -c 'import getpass, json; print(json.dumps(dict(username="operator", password=getpass.getpass())))' |
    curl -fsS -b "$jar" -c "$jar" -H "X-CSRF-Token: $csrf" \
      -H 'Content-Type: application/json' --data-binary @- "$base/admin/login" | jq -er .csrf_token)
  # Authenticated request without CSRF returns 403.
  curl -i -b "$jar" -X POST "$base/admin/products"
  manage() {
    curl -fsS -b "$jar" -H "X-CSRF-Token: $csrf" -H 'Content-Type: application/json' \
      -X "$1" --data "$3" "$base/admin/$2"
  }
  seller=$(manage POST sellers '{"name":"Test shop"}' | jq -er .id)
  product=$(manage POST products '{"name":"Blue mug","category":"Home","variant_key":"350ml"}')
  id=$(echo "$product" | jq -er .id)
  variant=$(echo "$product" | jq -er '.variants[0].id')
  listing=$(jq -nc --argjson seller "$seller" \
    '{seller_id:$seller,seller_sku:"M350",canonical_url:"https://shop.example/mug"}')
  saved_listing=$(manage POST "variants/$variant/listings" "$listing")
  echo "$saved_listing"
  curl -fsS "$base/products?search=%20MUG%20&category=home"
  curl -fsS "$base/products/$id"
  curl -fsS -H 'Content-Type: application/json' \
    --data '{"url":"https://shop.example/mug"}' "$base/products/resolve"
  manage PATCH "sellers/$seller" '{"is_active":false}'
  curl -fsS "$base/sellers"
  manage PATCH "sellers/$seller" '{"is_active":true}'
  # Backfill an earlier fictional observation and verify chronological results.
  offer=$(echo "$saved_listing" | jq -er .id)
  sample=$(jq -nc --argjson listing "$offer" \
    '{listing_id:$listing,price_paise:30000,mrp_paise:45000,currency:"INR",source_reference:"test-manual",
      observed_at:"2025-01-08T10:00:00Z",availability:"in_stock"}')
  latest=$(manage POST prices "$sample" | jq -er .id)
  prior=$(echo "$sample" | jq -c '.price_paise=31905 | .observed_at="2025-01-01T15:30:00+05:30"')
  manage POST prices "$prior"
  series="$base/products/$id/prices?listing_id=$offer&from=2025-01-01&to=2025-01-31"
  curl -fsS "$series"
  # Add three earlier fictional readings. The seven-day window still contains two.
  for day in 11 18 25
  do
    earlier=$(echo "$sample" | jq -c --arg day "$day" \
      '.price_paise=35000 | .observed_at=("2024-12-"+$day+"T10:00:00Z")')
    manage POST prices "$earlier" >/dev/null
  done
  # Add a second active seller with no measurements for this variant.
  other=$(manage POST sellers '{"name":"Second test shop"}' | jq -er .id)
  other_sku=$(jq -nc --argjson id "$other" '{seller_id:$id,seller_sku:"S350"}')
  manage POST "variants/$variant/listings" "$other_sku" >/dev/null
  product_api="$base/products/$id"
  cutoff=$(curl -fsS "$series" | jq -er .as_of)
  filters="listing_id=$offer&as_of=$cutoff"
  curl -fsS "$product_api/analytics?$filters&days=7"
  curl -fsS "$product_api/discount-analysis?$filters&days=7"
  curl -fsS "$product_api/discount-analysis?$filters"
  curl -fsS "$product_api/sellers?variant_id=$variant&as_of=$cutoff"
  # A repeated observation returns 409 and leaves the measurements intact.
  curl -i -b "$jar" -H "X-CSRF-Token: $csrf" -H 'Content-Type: application/json' \
    --data "$sample" "$base/admin/prices"
  manage DELETE "prices/$latest" '{"reason":"Incorrect test entry"}'
  curl -fsS "$series"
  curl -fsS -b "$jar" "$base/admin/prices/$latest"
  manage POST logout ''
)
```

Expect the same seller, product, variant and listing IDs in the detail and the resolution result. The empty seller list after deactivation shows the effect of changing visibility. January history should show ₹319.05 before ₹300.00. The seven-day reading has a ₹309.53 average and insufficient evidence for a historical verdict. The five-point comparison is near the recorded low. The second seller has no observation. The duplicate is rejected. Invalidation hides ₹300.00 while its original value and reason remain in the authenticated result. Stop the local server after testing and discard the temporary database securely.

The cookie is HttpOnly and SameSite=Lax. Production sets Secure and requires HTTPS. Sessions expire after 30 minutes. A new login replaces the previous session for the same operator. A process accepts up to five login attempts per direct client address and 60 total per rolling minute. Forwarded address headers are ignored. These counters reset on restart. Shared throttling and verified proxy settings are required before public hosting.

## Proposed endpoints

The following operations are pending. Prefix paths with `/api/v1`. Use JSON except for multipart CSV ingestion. Retain legacy rupee fields as exact decimal numbers on the wire. Use integer paise for new money fields and internal arithmetic. Use UTC ISO 8601 timestamps and explicit currency.

| Authorization | Methods and paths | Purpose |
| --- | --- | --- |
| public | GET `/products/{id}/prediction?listing_id=4` | Conditional estimate with horizon, evaluation date and limitations. Return unavailable with a reason for unsupported data. |
| admin only | POST `/admin/prices/import` | Validated CSV report with row numbers and reasons |
| account | POST `/auth/register`, `/auth/login`, `/auth/logout` | Session lifecycle with CSRF protection and rate limits |
| owner | GET/POST `/watchlist`, DELETE `/watchlist/{id}`, POST `/manual-products`, GET/POST `/goals`, PATCH `/goals/{id}` | Private watchlist, manual entries, goals, targets and reconsideration |
| owner | GET `/budget`, POST `/budget/adjustments`, GET `/ledger?goal_id=12` | Virtual spending plan and product-specific event history |
| owner | POST `/goals/{id}/allocations`, `/goals/{id}/releases`, `/goals/{id}/reallocations`, `/goals/{id}/purchase-reports` | Validated virtual actions. Reallocation requires another owned goal. Reports never charge anyone. |
| owner | GET/PATCH `/alert-preferences/{watch_id}` | Explicit opt-in, threshold, channel and quiet hours |
| owner | GET `/account/export`, DELETE `/account` | Authenticated export and policy-bound deletion |

## Proposed CSV import

POST `/admin/prices/import` accepts a bounded CSV with header `product_name,seller_name,price,mrp,currency,availability,observed_at`. Match exactly one existing listing. Validate every row using the manual rules. Return counts and row-level reasons. Preview first, confirm the reviewed file digest and revalidate inside a transaction. If any row is invalid, write zero. Skip reported exact duplicates. Return inserted, rejected and skipped counts. Keep test imports isolated.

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
