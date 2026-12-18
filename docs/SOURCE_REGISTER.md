# Data source register

The offline preview uses fictional listings, dated examples and AI-generated imagery. No real marketplace access, retailer imagery, scraping, affiliate links or external notifications are enabled. The working name has no brand clearance. No permissions are inferred from public availability.

| Source | Evidence / terms | Checked | Commercial display / historical retention | Images / cache | Attribution / rate limits | Affiliate / deletion | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fictional stores and products | Local preview fixtures | 2026-12-16, internal review | Prototype only / fixed sample dates | Generated WebP assets / local files only | Label demo data / no API | None / reload clears choices | Enabled for preview only |
| Local manual and CSV simulation | Fictional values supplied in the tab | 2026-12-16 | Preview only / memory until reload | No images / no upload | Manual or CSV label / 100 CSV rows, 64 KiB | None / reload clears data | Enabled for simulated observations only |
| Fictional manual observations | Explicit demo source configured by a local operator | 2026-12-18 | Synthetic demonstrations only / retained with audit history | No images or external requests | Public source label and UTC timestamps / no remote calls | None / invalidate errors, retain original | Enabled for the [manual API](API.md#price-observations) in synthetic stores |
| Real manual entries | Per-record rights and provenance required | Pending | Unknown / unknown | No third-party images / none | Pending / no remote requests | None / policy pending | Disabled |
| Real CSV imports | Per-dataset license and original source required | Pending | Unknown / unknown | No images / none | Pending / file limits required | None / policy pending | Disabled |
| Amazon India | API, terms and robots URLs pending review | Unchecked | Unknown / unknown | Unknown / none | Unknown / unknown | Disabled / unknown | Disabled |
| Flipkart | API, terms and robots URLs pending review | Unchecked | Unknown / unknown | Unknown / none | Unknown / unknown | Disabled / unknown | Disabled |

Add a row per proposed provider, including the exact terms URL, API URL, dated evidence, scope, expiration and reviewer. Before enabling a source, record commercial display rights, price-history retention, permitted fields, imagery, cache TTL, attribution language, rate limits, affiliate disclosures, revocation and deletion workflow. Unknown or expired rights block use. Keep demo observations out of real price histories, notifications and model evaluations. A manually supplied retailer URL is never an instruction to fetch it.

## Image provenance

The [five product images](preview/images) were generated specifically for WorthWait on 16 December 2026 with OpenAI image generation. Text-only prompts described a still life, ivory headphones, a terracotta mug, a red leather tote and a compact film camera. No retailer photographs, logos, third-party reference files or human likenesses were supplied. The local WebP versions are compressed for browser delivery. The hourglass mark is a project SVG. No stock photo attribution or third-party font download is involved.

The basis for using the generated output is the applicable OpenAI agreement. See the content provisions in the [Terms of Use](https://openai.com/policies/terms-of-use/) and [Services Agreement](https://openai.com/policies/services-agreement/). Generated results may be similar to other outputs. No exclusive rights, product authenticity or trademark clearance are claimed. Imagery is illustrative and must never be used as evidence of a real listing.
