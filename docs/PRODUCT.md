# WorthWait

WorthWait helps shoppers compare recorded prices and decide how much to set aside for a specific product. The interactive design preview uses a fictional catalogue. Prices come from dated examples and do not represent live offers.

## What saving means

A shopper selects a product, reviews an amount and confirms a **virtual** allocation. The confirmation shows how much of the sample budget is set aside. No money moves, no bank balance is checked and no purchase, order or delivery occurs. The preview resets on reload.

If the recorded price falls from ₹300 to ₹199, someone who set aside ₹300 could have ₹101 left after a separate purchase. Someone who set aside ₹150 would still need ₹49. The price change alone leaves both allocations unchanged. The calculation excludes shipping.

## Scope

The application design separates seller-specific price history from savings history. Historical samples must identify the variant, seller, currency, source and observation time. Estimated savings should always be distinguishable from reported spending.

The design also separates virtual plans from possible future transfers. Any actual transfer would require an authorized regulated partner, explicit consent, confirmed status, safe recovery and independently reviewed controls. WorthWait does not hold customer money. There is no live payment, banking or retailer integration.

[Browse the interactive preview source and setup instructions](https://github.com/geeksaumya/worthwait/tree/codex/milestone-0)
