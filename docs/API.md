# WorthWait HTTP API plan

**No endpoint is live at M0.** The local prototype has no HTTP dependency. This proposed contract preserves the original PoC routes. Prefix all paths below with `/api/v1`. Use JSON, except for multipart CSV ingestion. Retain legacy rupee fields in catalogue responses as exact decimal numbers on the wire. Use integer paise for new money fields and internal arithmetic. Use UTC ISO 8601 timestamps and explicit currency.

| Stage and authorization | Methods and paths | Purpose |
| --- | --- | --- |
| M1 public | GET `/health` | Minimal health status without secrets |
| M2 public | GET `/products?search=mouse&category=audio&page=1&per_page=20`, `/products/{id}`, `/sellers` | Trimmed, case-insensitive, bounded listing and detail reads. No matches returns an empty collection. |
| M2 public | GET `/products/{id}/prices`, `/products/{id}/analytics`, `/products/{id}/discount-analysis` | Filter by listing or unambiguous seller and variant. Include coverage, observation times, source, shipping and currency. |
| M2 admin session | POST `/admin/login`, `/admin/logout` | Authenticate and invalidate sessions |
| M2 admin only | POST `/admin/products`, `/admin/sellers`, `/admin/prices`, PATCH `/admin/products/{id}`, `/admin/sellers/{id}` | Create and maintain records, including deactivation |
| M2 admin only | POST `/admin/prices/import`, DELETE `/admin/prices/{id}` | Validated CSV report with row numbers and reasons, or audited invalidation of erroneous data |
| M4 account | POST `/auth/register`, `/auth/login`, `/auth/logout` | Session lifecycle with CSRF protection and rate limits |
| M4 owner | GET/POST `/watchlist`, DELETE `/watchlist/{id}`, POST `/manual-products`, GET/POST `/goals`, PATCH `/goals/{id}` | Private watchlist, manual entries, goals, targets and reconsideration |
| M5 owner | GET `/budget`, POST `/budget/adjustments`, GET `/ledger?goal_id=12` | Virtual spending plan and product-specific event history |
| M5 owner | POST `/goals/{id}/allocations`, `/goals/{id}/releases`, `/goals/{id}/reallocations`, `/goals/{id}/purchase-reports` | Validated virtual actions. Reallocation requires another owned goal. Reports never charge anyone. |
| M6 owner | GET/PATCH `/alert-preferences/{watch_id}` | Explicit opt-in, threshold, channel and quiet hours |
| M8 owner | GET `/account/export`, DELETE `/account` | Authenticated export and policy-bound deletion |

### M5 example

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

Provider contracts remain undefined pending M11. No live transfer endpoints, secret fields or payment instructions exist. Virtual operations cannot select a live mode through a request parameter.
