# WorthWait — Manual Actions Checklist

This file tracks every action that requires your personal accounts, approvals, credentials, payments, legal/data decisions, or manual verification.

> **Security rule:** Never paste passwords, API keys, `SECRET_KEY`, database connection strings, or private tokens into chat or commit them to Git. Enter secrets only inside the hosting provider's environment settings or your local untracked `.env` file.

We complete these **one prioritised action at a time**.

---

## Summary Queue

| Priority | Action | Status | Cost |
| ---: | --- | --- | --- |
| 1 | Clean up remote GitHub branches & approve pushing `development` | **Next action** | Free |
| 2 | Create a Netlify account & deploy the static preview (`docs/preview`) | Pending (#1) | Free tier |
| 3 | Approve backend hosting & managed PostgreSQL provider | Pending (#2/#3) | Free tier / potentially paid at scale |
| 4 | Configure production environment variables in hosting dashboard | Pending (#3) | Free |
| 5 | Confirm local ignored file cleanup & default branch rules | Optional / anytime | Free |
| 6 | Approve real data sources & verify reuse permissions | Pending (before real data) | Free to review; APIs may be paid |
| 7 | Check domain name, branding, privacy policy & legal review | Pending (before public launch) | Paid for domain / potentially paid for legal |

---

## 1. Clean up remote GitHub branches
**Status:** Next action · **Cost:** Free

- **What you need to do:**
  Approve pushing the local `development` branch (`018fce3`) to GitHub and deleting the six merged remote `codex/milestone-0` through `codex/milestone-5` branches (or delete those six branches directly in GitHub).
- **Why it is necessary:**
  Local branches are already cleaned up (`main` and `development` only), and CI triggers are updated in `018fce3`. GitHub still shows the old tool-branded branch names until they are removed remotely, and GitHub won't run CI on `development` until it is pushed.
- **Where you need to do it:**
  Either confirm here so I can push `development` and remove the merged remote branches for you, **or** do it in your browser at `https://github.com/geeksaumya/worthwait/branches`.
- **Exact instructions (browser option):**
  1. Open `https://github.com/geeksaumya/worthwait/branches`.
  2. Confirm `main` is marked as the **Default** branch (pointing at `20f3683`).
  3. Click the trash/delete icon next to each of these six already-merged branches:
     - `codex/milestone-0`
     - `codex/milestone-1`
     - `codex/milestone-2`
     - `codex/milestone-3`
     - `codex/milestone-4`
     - `codex/milestone-5`
  4. Do **not** delete `main`.
  5. Reply here once done (or reply asking me to run the push + remote branch deletions for you).

---

## 2. Deploy the static preview demo on Netlify
**Status:** Pending (#1) · **Cost:** Free (Netlify Starter tier; paid only if you exceed free usage limits or buy add-ons)

- **What you need to do:**
  Create or sign into a Netlify account and connect the `geeksaumya/worthwait` repository to deploy `docs/preview`.
- **Why it is necessary:**
  Gives you a live, shareable HTTPS URL for the existing interactive preview UI with zero backend cost or risk while we finish connecting and hosting the Flask backend.
- **Where you need to do it:**
  `https://app.netlify.com`
- **Exact instructions:**
  1. Sign up or log in to Netlify (using your GitHub account is simplest).
  2. Choose **Add new site → Import an existing project → Deploy with GitHub**.
  3. Select the `geeksaumya/worthwait` repository.
  4. Configure:
     - **Branch to deploy:** `main`
     - **Base directory:** *(leave blank)*
     - **Build command:** *(leave blank)*
     - **Publish directory:** `docs/preview`
  5. Click **Deploy site**.
  6. Open the generated `https://...netlify.app` URL on desktop and phone and share the URL here so we can verify it together.

---

## 3. Select and create backend hosting + PostgreSQL database
**Status:** Pending · **Cost:** Free tier options exist (e.g. Render/Neon/Supabase free plans with sleep/storage limits); potentially paid for always-on production hosting

- **What you need to do:**
  Approve which platform we will use for the Flask/Gunicorn backend and managed PostgreSQL database, then create the account.
- **Why it is necessary:**
  WorthWait's real API, admin authentication, migrations, and price history require a persistent Python web server and PostgreSQL database (Netlify only hosts static files cleanly).
- **Where you need to do it:**
  Provider dashboard (we will compare exact current free-tier limits together before you sign up).
- **Exact instructions:**
  To be provided once we finish Stages 1–3 and compare options together.

---

## 4. Configure production environment variables
**Status:** Pending (#3) · **Cost:** Free

- **What you need to do:**
  Set the required environment variables directly in the backend hosting dashboard:
  - `WORTHWAIT_ENV=production`
  - `DATABASE_URL` (provided by the managed PostgreSQL service)
  - `SECRET_KEY` (a fresh random string of at least 32 characters)
- **Why it is necessary:**
  Keeps credentials out of Git and chat while allowing Flask to connect to PostgreSQL and sign administrator sessions securely.
- **Where you need to do it:**
  Backend hosting dashboard → **Environment** settings.
- **Exact instructions:**
  To be provided once the hosting provider is selected in Action #3. Never paste the actual values into chat.

---

## 5. Optional local hygiene & GitHub branch protection
**Status:** Anytime · **Cost:** Free

- **What you need to do:**
  1. Decide whether to rename or delete the local ignored `START_CODEX.md` file in your project root and remove its line from `.gitignore`.
  2. Optionally configure a GitHub branch ruleset on `main` requiring CI checks (`preview`, `api`, `audit`) to pass before merging pull requests.
- **Why it is necessary:**
  Prevents accidental broken merges to `main` and finishes removing the last local filename reference.
- **Where you need to do it:**
  Local folder (for `START_CODEX.md`) and `https://github.com/geeksaumya/worthwait/settings/branches` (for rules).

---

## 6. Approve real product & price data sources
**Status:** Pending (before replacing sample data) · **Cost:** Free to review; official APIs/data feeds may be paid

- **What you need to do:**
  Decide which real data sources to pursue first (manual entry, licensed CSV, or official marketplace APIs) and confirm written reuse permissions before any integration is enabled.
- **Why it is necessary:**
  Scraping without permission creates legal and reliability risks. `docs/SOURCE_REGISTER.md` tracks permissions and blocks unknown sources by default.
- **Where you need to do it:**
  Discuss and approve here; apply for official API access directly on the respective marketplace developer portal if selected.

---

## 7. Pre-launch brand, domain, privacy & legal review
**Status:** Pending (before public commercial launch) · **Cost:** Paid for a custom domain; potentially paid for qualified legal advice

- **What you need to do:**
  Check availability of the "WorthWait" name/trademark/domain, decide on a custom domain and open-source/redistribution license, and review privacy/terms disclosures (plus legal/RBI review if real SaveCart transfers are ever pursued).
- **Why it is necessary:**
  Protects the public product name, user privacy, and regulatory compliance before opening to real users.
- **Where you need to do it:**
  Domain registrar, trademark search, and qualified legal advisor.
