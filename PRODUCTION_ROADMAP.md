# WorthWait — Production Roadmap

*Good things are worth the wait.*

This document tracks WorthWait's actual progress from its current development/demo state to a tested, publicly accessible product. It distinguishes **working code**, **design demos**, **in-progress work**, and **planned features**.

> Technical details live in the existing documentation under `docs/` rather than a duplicate guide:
> [Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Database](docs/DATABASE.md) · [Decisions](docs/DECISIONS.md) · [Product](docs/PRODUCT.md) · [Design](docs/DESIGN.md) · [Source register](docs/SOURCE_REGISTER.md) · [Testing](docs/TESTING.md)

## Status Legend

- **Done (merged)** — Implemented, tested, CI passed, and merged into `main`.
- **In progress** — Active local changes exist on `development`; not yet tested/approved/merged.
- **Pending** — Not started or blocked on an earlier stage or manual approval.
- **Deferred / Gated** — Explicitly withheld until data, legal, or approval prerequisites are met.

## Current Snapshot (30 December 2026)

| Area | Status | Notes |
| --- | --- | --- |
| Production branch (`main`) | Done (`20f3683`) | Contains static preview, Flask API, migrations, catalogue, observations, and analytics. |
| Ongoing branch (`development`) | In progress (`018fce3` + uncommitted UI work) | Contains local repository/CI cleanup commit (`018fce3`) and uncommitted connected-frontend work. Not yet pushed to GitHub. |
| Remote GitHub branches | Needs cleanup | `origin/codex/milestone-0` through `origin/codex/milestone-5` still exist on GitHub (all already merged into `main`). |
| Static frontend preview (`docs/preview/`) | Working demo | Standalone HTML/CSS/JS/WebP demo using fictional in-memory data. Resets on reload. Ready to deploy on Netlify. |
| Flask backend & JSON API | Working locally on `main` | Health, catalogue reads/writes, admin auth/CSRF, manual synthetic observations, price history, analytics, discount analysis, seller snapshots. Verified in [docs/TESTING.md](docs/TESTING.md). |
| Database & migrations | Working locally on `main` | SQLite locally and PostgreSQL 16 in CI; explicit Alembic/Flask-Migrate up to `0003_observation_recorders`. |
| Connected frontend (Jinja + Chart.js) | In progress (uncommitted) | Local templates/assets (`app/templates/`, `app/static/`, `app/routes/web.py`, `app/browse.py`, `app/demo.py`) are in the working tree on `development`. Not yet reviewed, tested, or committed. |
| Admin dashboard UI & CSV persistence | Pending | Currently API/CLI only; persistent web forms and CSV import UI come after the connected shopper frontend. |
| Hosted Netlify demo | Pending | Static preview not yet deployed. |
| Hosted backend & production PostgreSQL | Pending | No hosting provider selected or provisioned yet. |
| Real product & price data | Disabled / Gated | Synthetic data only. Real manual/CSV entries require per-record rights; automated marketplace feeds require legal/terms review in [docs/SOURCE_REGISTER.md](docs/SOURCE_REGISTER.md). |
| ML price prediction | Deferred / Gated | Withheld until adequate permitted real price history exists. |
| User accounts, watchlists & alerts | Pending | Preview simulates watchlists/targets in browser memory only. No server accounts or notification delivery yet. |
| SaveCart (optional) | Demo only / Gated | Virtual planning exists only in the static preview. Any real-money transfers are blocked pending sandbox testing, regulated partnership review, legal/security checks, and owner sign-off. |

## Roadmap Stages

### Stage 1 — Repository, Branding & Branch Hygiene · In progress
- [x] Remove Codex references from tracked `README.md` and `.github/workflows/ci.yml` (`018fce3`).
- [x] Update CI workflow triggers to `[main, development]` on `push` and `pull_request`.
- [x] Rename active local branch to `development` and remove merged local `codex/milestone-*` branches while preserving all uncommitted work.
- [x] Establish `PRODUCTION_ROADMAP.md`, `MANUAL_ACTIONS.md`, and `CHANGELOG.md` without duplicating existing `docs/` guides.
- [ ] **Manual action:** Push `development` and remove merged remote `codex/milestone-0`–`5` branches on GitHub (see [MANUAL_ACTIONS.md](MANUAL_ACTIONS.md#1-clean-up-remote-github-branches)).
- [ ] Verify GitHub CI passes on `development` and confirm branch rules on `main`.

### Stage 2 — Static Frontend Demo on Netlify · Pending
- [ ] Create/connect Netlify site pointing to `geeksaumya/worthwait` (`docs/preview` publish directory, no build command).
- [ ] Verify desktop and mobile layouts, sample search, known URL lookup, seller switching, chart rendering, and disclaimer labels on the public Netlify URL.
- [ ] Clearly label the Netlify site as an **interactive fictional demo** (in-memory only, no backend persistence).
- [ ] Record the live demo URL in `README.md`.

### Stage 3 — Finish Connected Frontend (Flask + Jinja + Chart.js) · In progress
- [ ] Review, complete, and verify the uncommitted Jinja templates, static assets, Chart.js integration, and browser tests currently in the working tree on `development`.
- [ ] Capture and review fresh desktop (1440px) and mobile (390px) screenshots.
- [ ] Run full test suite (SQLite + PostgreSQL), preview tests, and browser tests.
- [ ] Commit cleanly on `development`, verify CI, approve, and merge to `main`.

### Stage 4 — Backend Hosting & Production PostgreSQL · Pending
- [ ] Select a hosting provider for the Flask/Gunicorn web service and a managed PostgreSQL database (confirm free tier vs paid cost before provisioning).
- [ ] Add production WSGI server dependency/start configuration and verify health checks, pool settings, and redacted logging.
- [ ] Configure environment variables (`WORTHWAIT_ENV=production`, `DATABASE_URL`, `SECRET_KEY`, etc.) in the host dashboard — never in Git or chat.
- [ ] Run explicit database migrations (`flask --app app db upgrade`) once against the production database.
- [ ] Verify `GET /api/v1/health` returns `200`, restart persistence works, and rollback steps are documented.

### Stage 5 — Connect Frontend & Backend · Pending
- [ ] Decide and document the serving setup: serve the connected Jinja + Chart.js app directly from the Flask origin (recommended for same-origin sessions, cookies, and CSRF) while keeping the static Netlify demo clearly labelled as a design/demo preview — or configure explicit CORS/API origin rules if a separate frontend host is required.
- [ ] Verify end-to-end search, known URL lookup, seller-specific history, price statistics, discount explanations, and seller snapshots against the hosted PostgreSQL backend.
- [ ] Confirm empty states, error states (400/404/503), and mobile responsiveness against the live backend.

### Stage 6 — Admin Tools & Validated CSV Import · Pending
- [ ] Build authenticated web UI for admin login, dashboard totals, product/seller management, manual price entry, and bounded CSV review/import with row-level error reporting.
- [ ] Verify role isolation, CSRF protection, duplicate handling, invalid file rejection, and transactional rollback.

### Stage 7 — Real Product & Price Data (Rights-Gated) · Pending
- [ ] Complete source permission review in [docs/SOURCE_REGISTER.md](docs/SOURCE_REGISTER.md) before enabling any real source.
- [ ] Keep synthetic demo data strictly isolated from real data (enforced by the database `dataset` designation).
- [ ] Start with permitted manual and CSV entries before evaluating any approved automated marketplace feeds or APIs.
- [ ] No unapproved scraping, login automation, or copied third-party product imagery.

### Stage 8 — Testing, Security & Production Readiness · Pending
Before declaring WorthWait production-ready, verify every item below:
- [ ] Frontend and backend integration verified end to end on the live URL.
- [ ] Database persistence verified across restarts and backup/restore tested.
- [ ] Authentication, session revocation, CSRF, shared rate limiting, trusted proxy config, HTTPS cookies, and secret scanning verified.
- [ ] Real product and price data sourcing verified and documented.
- [ ] Price history accuracy, UTC ordering, seller isolation, and invalidation audits verified.
- [ ] Watchlists, target alerts, and related account features implemented and tested (or clearly marked unavailable).
- [ ] Error handling and redacted logging verified (no stack traces or credentials leaked).
- [ ] Mobile responsiveness and basic accessibility verified on real/emulated viewports.
- [ ] Public accessibility, monitoring, rollback procedure, privacy notice, and contact disclosures verified.

### Future / Optional Stages (Post-Core Launch)
- **User accounts, persistent watchlists & opt-in alerts** — Server-backed tracking independent of SaveCart.
- **ML price prediction** — Pandas, NumPy, and scikit-learn evaluated chronologically only when sufficient permitted real price history exists.
- **Optional SaveCart** — Virtual budget ledger first, then sandbox provider testing, regulated partnership/legal review, and explicit sign-off before any real transfers are ever considered.

## Known Limitations Today
- No public deployment exists yet (neither Netlify nor backend/database).
- Connected frontend changes are uncommitted and unverified.
- All price observations and preview products are fictional/synthetic.
- Login throttling is currently in-memory per process; shared rate limiting and trusted proxy configuration are required before scaling or public launch.
- WorthWait is a working name; domain, trademark, and legal review have not been completed.
- No general redistribution license has been selected.
