# WorthWait

WorthWait is a **smart price history and product analysis platform**. It helps a shopper answer a specific question. How does this seller’s current price compare with the same product’s past prices and other sellers’ latest observations?

## From lookup to a decision

1. Search by product, category or a known retailer URL. A link identifies a stored listing. Pasting it never contacts the retailer.
2. Inspect the exact variant, seller, dated chart and underlying observations. Change the period to see how sample coverage affects statistics.
3. Compare other sellers on the same price basis. Check timestamps, stock and source before interpreting a difference.
4. Compare the reduction from MRP with the difference from the historical mean. An advertised reduction alone says little about the usual price.
5. Track a listing or set a target. Optionally open SaveCart for a virtual goal.

The [local application](../README.md) reads the configured catalogue. A fresh installation has no products or price history. Tracking and targets in the connected interface are confined to one tab. Separate offline exercises use fictional values and reset on reload. The [catalogue API](API.md) persists products, sellers and synthetic manual observations through authenticated administrator requests. Public history displays each recorded price with source and UTC timestamps. The [analysis endpoints](API.md#price-analysis-and-seller-comparison) use the full selected window and keep each seller’s evidence separate. Invalidated entries stay in the private audit record. It has no external data collection, notification delivery or forecast.

## Evidence and limits

The low and high show the latest UTC date each amount was observed in the selected seller and period. These are recorded observations only.

A displayed MRP can be unreliable. WorthWait shows its percentage reduction separately from the seller’s observed history. It withholds a historical description below five observations. Missing prices, readings over 24 hours old at the recording cutoff and uncertain stock are excluded from comparison eligibility. This initial freshness rule is for the test catalogue.

Manual observations and validated CSV imports precede automated sources. Real collection requires documented permission. Missing observations stay missing. Forecasts require an evaluated model on sufficient comparable observations. See [data design](DATABASE.md) and [source register](SOURCE_REGISTER.md).

## Optional SaveCart

A shopper selects a product, reviews an amount and confirms a **virtual** allocation. The confirmation shows how much of the sample budget is set aside. No money moves, no bank balance is checked and no purchase, order or delivery occurs. The preview resets on reload.

If the recorded price falls from ₹300 to ₹199, someone who set aside ₹300 could have ₹101 left after a separate purchase. Someone who set aside ₹150 would still need ₹49. The price change alone leaves both allocations unchanged. The calculation excludes shipping.

### Boundaries

The application design separates seller-specific price history from savings history. Historical samples must identify the variant, seller, currency, source and observation time. Estimated savings should always be distinguishable from reported spending.

The design also separates virtual plans from possible future transfers. Any actual transfer would require an authorized regulated partner, explicit consent, confirmed status, safe recovery and independently reviewed controls. WorthWait does not hold customer money. There is no live payment, banking or retailer integration.
