# WorthWait

*Good things are worth the wait.*

WorthWait is a **smart price history and product analysis platform**. Search for a product or paste a known retailer link, inspect dated prices, compare sellers and check how a listed discount compares with the recorded average.

**Interactive design preview.** Four fictional products, six sample sellers and seller-specific series illustrate the analysis. All data is synthetic. You can track a price, set a target or try a manual or CSV observation in memory. Reloading clears the session. No account, external request, trained forecast, notification delivery or payment is involved.

![Search by name or link and inspect recent price movements](docs/screenshots/desktop-home.png)

[Mobile search](docs/screenshots/mobile-home.png) · [Desktop analysis](docs/screenshots/desktop-product.png) · [Mobile analysis](docs/screenshots/mobile-product.png) · [Admin example](docs/screenshots/desktop-admin.png) · [All screens](docs/DESIGN.md)

## Try it locally

Use Python 3.11 from the repository root of this revision. The application starts with a local SQLite database and serves the standalone preview. The example below explicitly creates the empty catalogue schema. There are no preset accounts, passwords or price observations.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
python -m flask --app app db upgrade
python -m flask --app app db current
python -m flask --app app db check
python -m pytest -q -rs
python -m flask --app app run --host 127.0.0.1 --port 5055 --no-debugger --no-reload
```

Open [WorthWait locally](http://127.0.0.1:5055/) or check [database readiness](http://127.0.0.1:5055/api/v1/health). The development server binds to loopback only. There is no public deployment.

In a second terminal, check the HTTP response.

```sh
curl -i http://127.0.0.1:5055/api/v1/health
curl -i 'http://127.0.0.1:5055/api/v1/products?search=mug'
```

A successful database check returns HTTP 200 with `{"status":"ok"}`. When the database is unavailable, the endpoint responds with HTTP 503. Health never creates tables. A migrated database reports `0003_observation_recorders (head)`. A new catalogue returns an empty search result because the preview fixtures stay in browser memory.

Follow the [curl walkthrough](docs/API.md#try-the-catalogue) to provision a local administrator, register a fictional manual source, link a product to a seller, record prices, compare the two historical windows and verify an audited correction. Read the [price history contract](docs/API.md#price-observations) for date, seller and shipping filters. The [database guide](docs/DATABASE.md) covers migration and recovery.

### Configuration

- The Flask CLI reads a local `.env` when present. Use [.env.example](.env.example) as a reference. Keep real credentials out of Git. Other entry points must supply the environment.
- Default `DATABASE_URL=sqlite:///worthwait.db` resolves under `instance/`. PostgreSQL uses psycopg 3. Set `DATABASE_URL` to an existing PostgreSQL database and provide credentials through the environment or a local password file.
- Only use a dedicated test database for `TEST_POSTGRES_URL`. The PostgreSQL tests skip when unset. Supply a role with permission to create disposable schemas. The suite creates and removes a uniquely named schema for each migration test. For example, with a locally configured test database, run `TEST_POSTGRES_URL=postgresql://localhost/worthwait_test python -m pytest -q -rs`. CI supplies a disposable PostgreSQL 16 service.
- Administrator access requires a random `SECRET_KEY` of at least 32 characters even locally. Read-only catalogue requests work without a key. `WORTHWAIT_ENV=production` requires PostgreSQL, debug disabled and a separate key. The local server and per-process login limits are for development only.

### Explore the preview

You can also open `docs/preview/index.html` directly without Python.

1. Search for **mug** or choose **a sample retailer link** and press **Search**. The known URL `https://clay-house.example/mug` matches a stored listing. Unknown URLs never trigger a fetch.
2. Open **Speckled mug**. Compare the six-observation average of ₹333 with the seven-day average of ₹309.50. Expand the dated table. Switch sellers to see a different series or an empty history.
3. Check the discount analysis, track a listing or set a price alert. Targets are evaluated against the latest in-stock status in this tab.
4. In **Admin preview**, record a fictional observation or choose **Use sample**, **Review CSV** and **Import CSV**. Repeating a batch reports duplicates. Only use fictional data.
5. Optionally choose **Plan in SaveCart** on the Clay House mug. Review a virtual goal and view its history. On a fresh session a simulated move from ₹300 to ₹199 leaves a potential ₹101 remainder on a fully funded goal. Nothing is bought, ordered or delivered.

## Test the preview

Use Node.js for the built-in tests. The browser suite also requires Google Chrome and Playwright. From a fresh checkout, install the development-only dependency locally if it is unavailable.

```sh
node --test tests/preview.test.cjs
npm install --no-save --no-package-lock playwright@1.62.1
node tests/preview.browser.cjs
```

Add `--screenshots` to the browser command to regenerate tracked desktop and mobile captures. See the [verification report](docs/TESTING.md) for tested versions, failures, fixes and limitations.

## Design and implementation

The preview uses local HTML, CSS, JavaScript and WebP imagery. The separate Flask API supports catalogue search, stored-link lookup, product details, seller lists and authenticated management. SQLAlchemy and Flask-Migrate support SQLite and PostgreSQL. Administrators can enter fictional manual observations and invalidate errors with a reason. Public history shows dated prices for one listing and basis at a time. The [analysis API](docs/API.md#price-analysis-and-seller-comparison) reports price statistics, separates MRP discounts from historical context and shows dated seller snapshots for one variant. Real data ingestion, CSV persistence and connected charts are pending. Forecast evaluation uses Pandas, NumPy and scikit-learn only when sufficient permitted data is available. SaveCart is an optional virtual planning feature. Real savings transfers require an approved regulated partner and separate legal, security, provider and owner decisions. WorthWait must never take independent custody.

- [Production roadmap](PRODUCTION_ROADMAP.md) · [Manual actions checklist](MANUAL_ACTIONS.md) · [Changelog](CHANGELOG.md)
- [Product overview and savings boundaries](docs/PRODUCT.md)
- [Architecture and ERD](docs/ARCHITECTURE.md) · [Database and calculation rules](docs/DATABASE.md)
- [API and proposed contracts](docs/API.md) and [decision record](docs/DECISIONS.md)
- [Synthetic data and source permissions](docs/SOURCE_REGISTER.md)

This is an AI-assisted project. Samples are fictional and product imagery is AI-generated for this preview. No third-party product feeds or images are bundled. No general redistribution license has been selected.
