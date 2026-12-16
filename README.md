# WorthWait

*Good things are worth the wait.*

WorthWait helps shoppers check a seller’s price history and plan how much to set aside for a product before deciding whether to buy it. The name is provisional.

**Milestone 0 · Interactive design preview.** Explore four fictional products, filter search results, bookmark a product, inspect weekly samples and review a virtual savings goal. No payment, transfer, order or delivery occurs. The demo has no account, server, database, automatic alerts or live retailer connection. Reloading clears the session.

![Desktop design preview of WorthWait with a camera illustration and four sample products](docs/screenshots/desktop-home.png)

[Phone preview](docs/screenshots/mobile-home.png) · [SaveCart review](docs/screenshots/mobile-review.png) · [Example price drop](docs/screenshots/mobile-confirmation.png) · [All screens](docs/DESIGN.md)

## Try it locally

Use the design branch while acceptance is pending.

```sh
git clone --branch codex/milestone-0 https://github.com/geeksaumya/worthwait.git
cd worthwait
```

Open `docs/preview/index.html` directly in Chrome. No installation, environment file or server is needed for the preview. Alternatively, serve only the preview folder on your own machine.

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory docs/preview
```

The optional local address is [127.0.0.1:8765](http://127.0.0.1:8765/). There is no public application deployment yet.

1. Search for **mug** and open **Speckled mug**. Expand the table for six weekly samples.
2. Choose **Plan in SaveCart**. Review ₹300 or enter a smaller amount. Try editing or cancelling.
3. Confirm virtual savings. Select **Preview price drop to ₹199**. For ₹300 set aside, ₹101 could remain after a separate purchase. Your allocation is unchanged.
4. Check **History** and **SaveCart**. Reload to reset the demo. The admin preview has disabled controls.

## Test the preview

Use Node.js for the built-in tests. The browser suite also requires Google Chrome and Playwright. From a fresh checkout, install the development-only dependency locally if it is unavailable.

```sh
node --test tests/preview.test.cjs
npm install --no-save --no-package-lock playwright@1.62.1
node tests/preview.browser.cjs
```

Add `--screenshots` to the browser command to regenerate tracked desktop and mobile captures. See the [verification report](docs/M0_TEST_REPORT.md) for tested versions, failures, fixes and limitations.

## Design and implementation

The current preview uses local HTML, CSS, JavaScript and original SVG illustrations. The planned service uses a modular Flask app with SQLAlchemy, migrations, SQLite for local work, PostgreSQL for hosting and Chart.js for price history. The first application release will use a virtual ledger. Real savings transfers require an approved regulated partner and separate legal, security, provider and owner decisions. WorthWait must never take independent custody.

- [Product specification](PRODUCTION.md) and [original PoC](ORIGINAL_POC.md)
- [Milestones, dependencies and acceptance status](TODO.md)
- [Architecture, ERD and transaction example](docs/ARCHITECTURE.md)
- [Proposed API](docs/API.md) and [decision record](docs/DECISIONS.md)
- [Synthetic data and source permissions](docs/SOURCE_REGISTER.md)

This is an AI-assisted project developed with OpenAI Codex. Samples are fictional and the illustrations were created for this preview. No third-party product feeds or images are bundled. No general redistribution license has been selected.
