# WorthWait backlog

Source of truth for scope, evidence, blockers and acceptance. Work in order, one gate at a time. An unchecked gate always requires manual acceptance. P0 blocks its release, P1 is planned capability and P2 is optional. Dependencies include the preceding gate unless noted. A prototype does not satisfy a later implementation milestone.

## 0 — Definition and design · P0 · awaiting manual acceptance
- [x] Read all project briefs, inspect the folder, isolate Git and identify scope and risks. WorthWait is provisional. Name, trademark, domain and store availability remain unverified.
- [x] Revise operating instructions, product spec and backlog before implementation. Keep ORIGINAL_POC.md unchanged.
- [x] Publish [architecture and ERD](docs/ARCHITECTURE.md), [API plan](docs/API.md), [ADRs](docs/DECISIONS.md) and [source register](docs/SOURCE_REGISTER.md). Unknown reuse rights block integrations.
- [x] [Design tokens, logo concept and 20 captures](docs/DESIGN.md). [Runnable prototype](docs/preview/index.html) covers home, search, details, watchlist, read-only admin and virtual SaveCart. Five unit checks and six browser widths passed. [Test evidence and limitations](docs/M0_TEST_REPORT.md).
- [x] Review secrets, privacy, license status and Git history. Create public [geeksaumya/worthwait](https://github.com/geeksaumya/worthwait) with owner confirmation. Verify published baseline and feature branch. No public app deployment yet.
- [ ] Gate — approve scope, architecture, visual direction, disclosures and responsive previews. Stop here for acceptance.

## 1 — Foundation · P0 · pending M0
- [ ] Flask factory, configuration, environment example, health route, database, migrations, pytest and reproducible setup. Preserve M0 isolation and Git ignores.
- [ ] GitHub Actions CI, secret scan, dependency review, SQLite and PostgreSQL smoke tests. Verify public repository and first push or track any outstanding publication blocker.
- [ ] Gate — clean setup runs, migration applies, health and database tests pass. Verify CI before merging.

## 2 — Catalogue and history · P0 · pending M1
- [ ] Product variants, sellers, observations, search, pagination, CSV import with row-level diagnostics.
- [ ] Admin authentication and protected writes. Validate references, provenance, duplicate checks, UTC and exact INR. Separate synthetic records.
- [ ] Analytics and discount heuristics with coverage and insufficient-history tests.
- [ ] Gate — verify known sample calculations, invalid input, denied writes, CSV reimport and missing history.

## 3 — Frontend and early deployment · P0 · pending M2
- [ ] Responsive catalogue, details, charts, comparison and admin UI. Accessible chart summaries and loading/error/empty states. Label demo data.
- [ ] Reproducible cloud configuration, CI/CD with protected release, HTTPS, managed PostgreSQL, migrations, health monitoring, redacted logs and rollback. Record costs and get permission before spend.
- [ ] Gate — approve screenshots and verify the deployed demo URL, search-to-chart journey, persistence after restart and rollback.

## 4 — Accounts and SaveCart · P0 · pending M3
- [ ] User auth, ownership, watchlist, manual product entry with safe URLs. Add rate limits, CSRF, secure cookies and isolation tests.
- [ ] Product-specific goals, partial/full review, edit, cancel and explicit virtual no-payment/no-order flow. Never confirm persistence before a committed allocation.
- [ ] Gate — verify user isolation, keyboard/mobile flows and disclosures before and after confirmation.

## 5 — Virtual ledger · P0 · pending M4
- [ ] Declared budget, allocate, release, reallocate atomically, externally reported purchases and compensating corrections. Separate optional retailer handoff from saving.
- [ ] Immutable events, exact money arithmetic, scoped idempotency, concurrency tests and reconciliation. Deny negative, oversubscribed and cross-user requests.
- [ ] Cooling-off, savings confirmation, history by product, budget dashboard. Compute both shortfall and potential remainder without changing balances.
- [ ] Gate — trace ₹300 allocated → ₹199 price → ₹101 potential remainder. After a ₹199 reported purchase release ₹101 once. Verify partial/full funding, competing writes, retries, cancellation and privacy.

## 6 — Integrations and alerts · P1 · pending M5 and source rights
- [ ] Verify individual marketplace terms and image rights. Record permissions. Keep unapproved adapters off.
- [ ] Approved adapters, scheduled jobs, freshness, retries with backoff, error metrics and job monitoring.
- [ ] Opt-in price-drop and target alerts, deduplication, quiet controls, delivery history and potential remainder/shortfall by listing. No transfers or automatic purchases.
- [ ] Gate — verify real source provenance and notification behavior, including stale, repeated and out-of-order observations. Record any missing access explicitly.

## 7 — AI/ML · P1 · pending M6 and permitted data
- [ ] Assess data sufficiency. Compare exact identifiers and product matching experiments using labelled pairs, precision and recall.
- [ ] Naive forecast, chronological evaluation, scikit-learn baseline, MAE/RMSE. No leakage. Publish limitations or defer when unjustified.
- [ ] Gate — review reproducibility, measured benefit and withholding criteria before enabling estimates.

## 8 — QA and launch readiness · P0 · pending M7 decision
- [ ] E2E, security, accessibility, privacy notices, export/deletion, retention, dependency and brand review.
- [ ] Backup and restore drill, alerting, monitoring, incident response, rollback and deployment verification.
- [ ] Gate — review test report, residual risks, beta feedback plan and qualified legal review before commercial launch.

## 9 — Public beta · P1 · pending M8
- [ ] Approved virtual release, README, screenshots, live URL, limitations and honest portfolio description.
- [ ] Gate — verify release and measure usefulness, regret, retained money and unintended shopping effects with consent.

## 10 — Later options · P2 · pending M9
- [ ] Evaluate affiliate terms and premium features. No ads by default. Evaluate mobile app only after separate approval.
- [ ] Gate — document proceed/defer decisions. Optional features do not block partner work.

## 11 — Payment provider sandbox · P1 · pending M5–9, test provider approval and credentials
- [ ] One narrow provider interface and isolated sandbox adapter. No live routes, credentials or customer money. Label every simulated transfer and keep balances separate.
- [ ] Test partial/full amounts, consent, pending, verified success, cancellation, declines, timeouts, duplicate/reordered callbacks, reversals, withdrawals, reconciliation and recovery. Preserve audit evidence.
- [ ] Gate — prove a retry cannot debit twice, unknown outcomes stay pending, and a provider mismatch opens a case. Verify sandbox isolation.

## 12 — Regulated partnerships · P0 for live · pending M11 and separate review authorization
- [ ] Investigate banking and payment partners, custody, beneficial ownership, authentication, consent, limits, fees, compliance responsibilities, privacy, settlement, dispute handling and exit paths. No commitments or outreach without authorization.
- [ ] Gate — documented feasibility and go/no-go with qualified Indian legal, security, provider and owner sign-off. No-go keeps the product virtual.

## 13 — Partner-held savings · P0 for live · blocked on all M12 approvals
- [ ] Only within written scope implement provider-authorized transfers toward product goals. Support partial/full funding, explicit destinations, mode-specific savings confirmations, status history, reallocation and withdrawals via supported mechanisms.
- [ ] Gate — demonstrate partner custody, verified settlement, cancellation, no order/delivery, no credential storage and no migration of virtual amounts. Keep customer access off pending M14.

## 14 — Financial operations and controlled release · P0 for live · blocked on M13
- [ ] Verify end-to-end reconciliation, idempotency, signed callbacks, failure recovery, supported withdrawals/refunds, audit retention, discrepancy resolution, incident alerts and a tested stop procedure. Rehearse first in M11.
- [ ] Gate — review independent evidence and current authorizations, resolve mismatches and obtain explicit release approval before enabling customer transfers. Never hold funds independently.

## Change log
- Initial scope retained — original price-history PoC plus virtual SaveCart, alerts, minimal UI, AI experiments and staged launch. Production milestones consolidate the PoC build steps.
- 2026-12-16 — actual partner-held savings is now an objective. Replaced the optional partner idea in M10 with M11–14. The first release remains virtual. Financial safeguards start in the sandbox because waiting until after release would risk duplicate transfers. Added continuous intake, infrastructure and acceptance requirements. M0 brings Git isolation, ignores and authorized publication forward from M1.
- 2026-12-16 — Git discovered an unrelated parent repository. Local initialization succeeded after sandbox permission. No parent changes. GitHub lookup returned repository not found. Owner confirmed creation of public geeksaumya/worthwait after review.

## Evidence and resumption
- Check the latest gate before working. Record commands, failures, retests, commit references and remote status here or link a versioned report. Record manual acceptance only when received.
- 2026-12-16 · M0 — verified with `git ls-remote origin refs/heads/main refs/heads/codex/milestone-0`. Initial baseline `a3862b4` on main. Feature branch `codex/milestone-0` includes `aa9580f` (architecture), `7e54112` (preview and tests), `04b08a7` (design and screenshots), followed by acceptance documentation. Use `git log -1 --oneline` and `git status --short --branch` for the latest revision. No merge, CI or M1 implementation yet.
- Private learning guide updated for M0. Its Git ignore rule was verified. Review the [four manual steps](README.md#try-it-locally) and [screens](docs/DESIGN.md). After explicit acceptance, record the decision here, then start M1 on the reviewed work. Keep main stable until approval and passing CI.
