# WorthWait production roadmap

WorthWait is a price history and product analysis application. The release target is one connected service with attributable product records, seller-specific charts and persistent storage. The offline examples stay outside the public site.

## Release status · 31 December 2026

| Area | Verified or implemented | Remaining work |
| --- | --- | --- |
| Repository | Production branch `main` at `20f3683` includes the Flask API, migrations, catalogue, historical reads and analytics. `development` carries integration work. [CI on the repository cleanup](https://github.com/geeksaumya/worthwait/actions/runs/52765600466) passed at `da18a6c`. | Recheck CI on each exact candidate. Merge only after acceptance. |
| Connected website | Jinja renders the catalogue, name and link search, filters, product details, comparisons and dated prices. Chart.js loads locally. | Local verification passed at `5761259` with 145 Python tests and six Chrome widths. Owner acceptance is pending. See [verification evidence](docs/TESTING.md). |
| Storage | SQLite locally and PostgreSQL in integration tests. Migrations reach `0003_observation_recorders`. The local catalogue starts empty. | Provision a separate managed database, rehearse migrations, restart, restore and rollback. |
| Data | Operator APIs support attributed test observations and audited corrections. Generated examples have a separate store. | Authorize a source and implement a distinct real-data path. Validate provenance, retained history, shipping basis, freshness and corrections before release. |
| Tracking | This tab can remember listings and targets. Prices are checked when the page opens. | User accounts, durable watchlists, delivery preferences and notifications need implementation and tests. |
| Public availability | Local application only. | No hosted backend, production PostgreSQL, Netlify site or verified public URL. No provider spend authorized. |

## Release sequence

1. **Connected shopper screens.** Local checks cover an empty store, seller-specific history, missing prices, availability, errors, accuracy, keyboard use and mobile layouts. Review desktop and phone captures together. Confirm CI on the accepted revision before merging.
2. **Administration and imports.** Add protected browser forms, activity and counts. Validate bounded CSV files, preview row errors, reject conflicts and import atomically. Retain audited corrections.
3. **Data and security.** Record permission for display, historical retention, imagery, attribution and removal in the [source register](docs/SOURCE_REGISTER.md). Start with authorized manual records, then CSV. Keep unapproved feeds disabled. Verify sessions, CSRF, rate limiting, access controls, HTTPS, log redaction, migrations and recovery.
4. **Hosting.** Review cost and storage guarantees before provisioning. Start with a restricted Flask/Gunicorn origin and same-region managed PostgreSQL. Apply migrations once, test the health route, writes, restart persistence and recovery. Then configure Netlify for the connected frontend, with first-party assets and dynamic requests forwarded to Flask. Verify cookies, POST requests, cache behavior and errors. Keep the source tree and offline examples out of the publish directory.
5. **Launch review.** Test search, exact listing links, chart/table agreement, discounts, comparisons, account isolation, durable watchlists and failure recovery on the hosted revision. Check timestamps against source records. Verify phones, keyboard access, monitoring, privacy, contact information, branding, backups and rollback. Require owner acceptance before public traffic and verify the public HTTPS address afterward.

Forecasts require sufficient permitted history and measured performance against a chronological baseline. Optional SaveCart remains a separate virtual planning exercise. Financial services require independent approvals, regulated partners and tested operational controls.

[Setup](README.md) · [Owner actions](MANUAL_ACTIONS.md) · [Architecture and hosting](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Database](docs/DATABASE.md) · [Decisions](docs/DECISIONS.md) · [Changes](CHANGELOG.md)
