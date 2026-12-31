# Changelog

All notable changes to WorthWait are recorded here in reverse chronological order. Dates match Git commit history and verified test records in [docs/TESTING.md](docs/TESTING.md).

## Unreleased (on `development`)

### Added
- `PRODUCTION_ROADMAP.md` — consolidated public status tracker distinguishing working code, offline examples, in-progress work, and gated/future features.
- `MANUAL_ACTIONS.md` — prioritised checklist for owner-managed accounts, approvals, environment configuration, and launch tasks.
- `CHANGELOG.md` — public chronological record of project changes.
- Updated `README.md` with links to the roadmap, manual actions checklist, and changelog.

### Changed (`018fce3`)
- Removed tool-specific branding from `README.md` while keeping the honest AI-assisted project disclosure.
- Updated `.github/workflows/ci.yml` branch triggers to `[main, development]` on `push` and `pull_request`.
- Removed the old filename-specific ignore rule. A generic local-only rule now keeps kickoff notes private.
- Renamed the active local development branch to `development` and removed merged local milestone branches (`main` remains at `20f3683`).

### Connected application · 31 December 2026 (`5761259`)
- Added Flask/Jinja search, category and order filters, exact stored-link redirects, seller-specific charts, accessible observation tables, dates for recorded highs and lows, period and shipping controls, summary statistics and discount analysis.
- Added tab-local listing tracking and price targets. Automated notifications and account persistence remain unavailable.
- Separated the ordinary empty catalogue from optional synthetic fixtures. Production configuration blocks synthetic stores and the standalone practice pages.
- Added browser CI, SQLite and PostgreSQL route tests and updated [desktop and mobile captures](docs/DESIGN.md). The [verification report](docs/TESTING.md) describes the completed checks.
- Revised [release sequencing](PRODUCTION_ROADMAP.md) and [operator actions](MANUAL_ACTIONS.md) to target the connected application. No hosting resources were provisioned.

---

## Merged on `main`

### Analytics, discount analysis & seller comparisons (`20f3683`, 30 December 2026)
- Added exact arithmetic summary service (`app/analytics.py`) calculating current, previous, min, max, mean, signed/percentage change, and relative volatility over full filtered windows.
- Added `/api/v1/products/{id}/analytics`, `/api/v1/products/{id}/discount-analysis`, and `/api/v1/products/{id}/sellers` sharing history filters and recording cutoffs.
- Separated claimed MRP discounts from historical context; withheld historical verdicts below five observations.
- Verified with 122 tests on SQLite and PostgreSQL 16 (77 local with 45 explicit PostgreSQL skips when `TEST_POSTGRES_URL` is unset), plus preview and CI checks.

### Manual price observations & public history (`17708f3`, 18 December 2026)
- Added migration `0003_observation_recorders` to record operator attribution atomically without altering existing guarded observation rows.
- Added an operator CLI to configure synthetic manual sources explicitly.
- Added authenticated `POST /api/v1/admin/prices`, `GET /api/v1/admin/prices/{id}`, `DELETE /api/v1/admin/prices/{id}` (audited invalidation), and public chronological `GET /api/v1/products/{id}/prices`.
- Enforced exact INR paise arithmetic, UTC offsets, duplicate vs conflict detection (409), and private audit metadata.

### Product & seller catalogue APIs (`2777fdc`, 18 December 2026)
- Added migration `0002_admin_sessions` with expiring, revocable session digests.
- Added CSRF protection, password hashing, login throttling, and CLI administrator provisioning.
- Added public product search, product detail, seller listing, and exact stored URL resolution (`POST /api/v1/products/resolve`) with no external requests.
- Added protected administrator create, read, update, and deactivation routes for products, variants, sellers, and listings.

### Database schema & migrations (`7a573c0`, 17 December 2026)
- Added migration `0001_catalogue` with products, variants, sellers, listings, sources, dataset isolation, observations, and administrator identity.
- Added database triggers guarding observation history against updates/deletes outside audited invalidation and blocking destructive downgrades of populated tables.

### Flask foundation & CI (`e666cd4`, 17 December 2026)
- Added Flask application factory, environment configuration, SQLAlchemy binding, and `GET /api/v1/health` readiness check.
- Added GitHub Actions CI covering preview/browser checks, SQLite and PostgreSQL 16 tests, dependency audits (`pip-audit`), and Git secret scanning (`gitleaks`).

### Initial product definition & interactive preview (`43395b1`, 16 December 2026)
- Added standalone responsive HTML/CSS/JS/WebP preview under `docs/preview/` with fictional data, search/URL matching, seller-specific SVG charts, statistics, discount context, in-memory watchlist/alerts, admin/CSV simulation, and optional virtual SaveCart walkthrough.
- Added editorial visual palette, hourglass mark, 28 desktop/mobile captures, and initial public documentation (`docs/`).
