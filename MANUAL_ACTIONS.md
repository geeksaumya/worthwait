# WorthWait release checklist

Only the current row needs a response. The remaining steps are for later review. Do not put passwords, private keys, connection strings, access tokens or screenshots of secrets in issues, chat, source files or commits.

## Current action — review the connected application

**Cost** · No charge. **Where** · [Local application](http://localhost:5055/) on the development computer and the [desktop and phone captures](docs/DESIGN.md).

1. Open the local address. Confirm that search leads the page. The regular local catalogue is empty until approved data can be ingested.
2. Search for a name, clear the filters, then try an unknown HTTPS product link. Confirm that the app explains the missing match.
3. Compare the desktop and phone captures made using isolated fictional records. Check the seller, dated chart, average and discount explanation.
4. Approve the connected interface or describe the changes needed. Approval covers this interface and the next administration milestone only. Publishing and spending have separate decisions.

The engineering check is a passing workflow on the exact revision and a matching remote branch. No new account, API token or payment is required for this review.

## Later actions in order

| Order | Owner action, location and reason | How it will be verified | Potential cost |
| --- | --- | --- | --- |
| 1 | Choose a first data source. Supply its public terms link or identify a licensed dataset. Confirm rights for prices, history, attribution, imagery and deletion before any import. Keep private agreements outside Git. | Record permitted fields and limits in the [source register](docs/SOURCE_REGISTER.md), compare authorized rows with dated output and test withdrawal. | Review is free. Licensing or advice may cost money. |
| 2 | Review a written estimate for a Python web service, persistent managed PostgreSQL and backups. Approve the provider, region and spending limit before creating resources. [Render](https://dashboard.render.com/) is one candidate. | Verify account ownership, selected region, backup policy, spending limits and service health. | Potentially paid. No purchase authorized. |
| 3 | In the selected provider dashboard, authorize access only to `geeksaumya/worthwait`. Create a separate database and restricted service. Use its secret settings for the values below. Provision the first operator through an interactive host console. | Test migrations, signed sessions, CSRF, logout, database restart and isolated restore. Review redacted logs. | Hosting and storage charges depend on the approved plan. |
| 4 | After origin verification, sign in to [Netlify](https://app.netlify.com/), authorize this repository only and review the prepared routing configuration for `main`. Confirm the publish directory contains only reviewed assets. Keep automatic public publishing off until approved. | Check the HTTPS address, asset paths, search POST, redirects, session isolation and error responses from a separate client. | Review plan limits before activation. Usage may incur charges. |
| 5 | Review domain, branding, redistribution license, privacy, retention, contact and applicable terms. Approve the exact release and rollback plan before opening access. | Verify DNS and TLS if used, independent access, monitoring, persistence and the launch checklist. | Domain registration and professional review can be paid. |

## Configuration inventory

| Setting or authorization | Source and destination |
| --- | --- |
| `WORTHWAIT_ENV=production`, `FLASK_DEBUG=0` | Ordinary server settings on the Python host. The host also supplies the listening port. |
| `DATABASE_URL` | Private PostgreSQL connection string from the database service, stored only on the Python host. Use a different database for tests. |
| `SECRET_KEY` | Generate a fresh, high-entropy secret for each hosted environment in its secret manager. The application checks a minimum of 32 characters. Never put this value in the browser. |
| Administrator login | Create interactively with `python -m flask --app app create-admin <username>` in the secured console. Keep the password in the owner's password manager. |
| GitHub and Netlify | Use the [Netlify GitHub App](https://docs.netlify.com/build/git-workflows/repo-permissions-linking/) to grant repository access. The proposed setup needs no personal GitHub or Netlify token in the application. Never put database secrets in frontend settings. |
| Retailer or notification credentials | Only after approval of a specific source or delivery provider. Store restricted keys in backend secrets. Manual records do not require a marketplace API token. |

No payment, banking or model-provider credentials are required for the price history application. Provider-specific instructions and costs must be verified again before the corresponding step.
