# WorthWait

*Good things are worth the wait.*

WorthWait is a **smart price history and product analysis platform**. Search for a product or paste a known retailer link, inspect dated prices, compare sellers and check how a listed discount compares with the recorded average.

**Interactive design preview.** Four fictional products, six sample sellers and seller-specific series illustrate the analysis. All data is synthetic. You can track a price, set a target or try a manual or CSV observation in memory. Reloading clears the session. No account, external request, trained forecast, notification delivery or payment is involved.

![Search by name or link and inspect recent price movements](docs/screenshots/desktop-home.png)

[Mobile search](docs/screenshots/mobile-home.png) · [Desktop analysis](docs/screenshots/desktop-product.png) · [Mobile analysis](docs/screenshots/mobile-product.png) · [Admin example](docs/screenshots/desktop-admin.png) · [All screens](docs/DESIGN.md)

## Try it locally

Clone the preview branch.

```sh
git clone --branch codex/milestone-0 https://github.com/geeksaumya/worthwait.git
cd worthwait
```

Open `docs/preview/index.html` directly in Chrome. No installation, environment file or server is needed for the preview. Alternatively, serve only the preview folder on your own machine.

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory docs/preview
```

The optional local address is [127.0.0.1:8765](http://127.0.0.1:8765/). There is no public application deployment yet.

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

The current preview uses local HTML, CSS, JavaScript and WebP imagery. The planned service uses a modular Flask app with SQLAlchemy, migrations, SQLite for local work, PostgreSQL for hosting and Chart.js for price history. Forecast evaluation uses Pandas, NumPy and scikit-learn only when sufficient permitted data is available. SaveCart is an optional virtual planning feature. Real savings transfers require an approved regulated partner and separate legal, security, provider and owner decisions. WorthWait must never take independent custody.

- [Product overview and savings boundaries](docs/PRODUCT.md)
- [Architecture and ERD](docs/ARCHITECTURE.md) · [Database and calculation rules](docs/DATABASE.md)
- [Proposed API](docs/API.md) and [decision record](docs/DECISIONS.md)
- [Synthetic data and source permissions](docs/SOURCE_REGISTER.md)

This is an AI-assisted project developed with OpenAI Codex. Samples are fictional and product imagery is AI-generated for this preview. No third-party product feeds or images are bundled. No general redistribution license has been selected.
