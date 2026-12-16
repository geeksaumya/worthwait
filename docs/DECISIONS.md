# Architecture decisions

The current implementation is an offline prototype. The remaining decisions describe the proposed service design and the boundaries of each component.

| Decision | Reason and consequence | Revisit when |
| --- | --- | --- |
| 01 · Static interactive design prototype | Local HTML, CSS, SVG and JavaScript let reviewers test exact wording and layouts without accounts or stored data. The fixtures reset on reload. The prototype stays in docs and has no production authority. | Server-rendered pages replace the prototype. |
| 02 · One modular Flask application | The catalogue, admin views and versioned JSON API can share validation and services. Same-origin sessions simplify deployment. Use Chart.js with readable tabular equivalents. | Consider a separate frontend only for a measured interaction need. |
| 03 · Relational data with exact amounts | Store integer INR paise and UTC instants. Keep product, variant, listing and observation distinct so mismatched variants never form one price curve. Local SQLite lowers setup costs. PostgreSQL exercises hosted concurrency. | Add another currency only with explicit scale and conversion rules. |
| 04 · Immutable virtual events | Balanced postings preserve an audit trail and make signed corrections possible. Computing totals costs more than updating one mutable balance, so measure before adding projections. | Benchmark as event volume grows. |
| 05 · Strict separation of funds | A simulated allocation, provider test and settled transfer require different evidence, wording and storage. Never promote a test balance or assume payment collection permits custody. A narrow sandbox adapter can test retries without committing to a provider platform. | Only after written partner, legal, security and owner approval. |
| 06 · Operations precede exposure | Recovery, idempotency, reconciliation and reversals start in sandbox. Verify them independently before live release. This prevents a period in which a timeout could trigger repeated money movement. | Reassess after provider changes and incident drills. |
| 07 · Jobs and models on evidence | Start with synthetic records, then authorized manual/CSV imports. A scheduled worker and durable outbox suit alerts. Evaluate simple rules and naive forecasts before additional dependencies. | Change when job latency or measured model performance warrants it. |
