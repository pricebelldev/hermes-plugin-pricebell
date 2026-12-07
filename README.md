# PriceBell for Hermes Agent

Google Shopping prices in 33 countries for [Hermes Agent](https://hermes-agent.nousresearch.com), through the [PriceBell](https://www.pricebell.dev) API.

- **Find a product** on Google Shopping in one country and get its product ID.
- **Know if a price is good**: the product's price history with its lowest, highest and average price, and who sells it at what price.
- **Compare countries**: the same product tracked in several countries, with prices converted into EUR, USD or GBP and the gap to the cheapest.
- **Watch prices for you**: add products to a watchlist, set a target price, and PriceBell checks them on a schedule and emails you when the price drops or the product is offered again. Hermes can add, adjust, check and remove them in conversation.

Countries: us, gb, fr, de, es, it, nl, be, at, ch, ie, pt, pl, se, dk, no, fi, cz, hu, ro, gr, ca, mx, br, ar, cl, co, au, nz, in, sg, ae, za. Prices are in each country's currency.

## Contents

- [Install](#install)
- [How it works](#how-it-works)
- [Tools](#tools)
- [Is this a good price?](#is-this-a-good-price)
- [The watchlist](#the-watchlist)
- [Comparing countries](#comparing-countries)
- [Example prompts](#example-prompts)
- [Credits and errors](#credits-and-errors)
- [What it does on your machine](#what-it-does-on-your-machine)

## Install

```sh
hermes plugins install pricebell
```

Hermes asks for `PRICEBELL_API_KEY` during the install. Create a key in the **Extension & API** tab of the [PriceBell dashboard](https://www.pricebell.dev/app#api); keys start with `pb_`.

Answer yes to `Enable 'pricebell' now?`, or run `hermes plugins enable pricebell` later. The tools join the `pricebell` toolset, which is on by default; turn it on or off in `hermes tools` like any other toolset. They stay hidden from the model until the API key is set.

## How it works

Each tool is one HTTPS call to `https://www.pricebell.dev/api/v1`, authenticated with your key. PriceBell reads prices from Google Shopping on a schedule and keeps every price it reads. Because that history is shared, a product someone else already tracks comes with months of prices the day you look at it.

```
Hermes  ──tool call──▶  plugin  ──/api/v1/...──▶  pricebell.dev  ──scheduled checks──▶  Google Shopping
        ◀──JSON──────          ◀──JSON──────────             ──email alerts──▶  you
```

Most tools only read what PriceBell already knows and are free. Each price check of a tracked product (scheduled, or `pricebell_check_now`) costs 1 credit.

## Tools

| Tool | What it does | Input | Credits |
|---|---|---|---|
| `pricebell_search_google_shopping` | Search Google Shopping in one country (sponsored results included) to find a product ID. Up to 30 searches per hour. | `query` | free |
| `pricebell_price_history` | Every price PriceBell has read for the product ID in one country over the period (90 days by default), with the lowest, highest and average. Up to 600 reads per hour. | `google_product_id` | free |
| `pricebell_track_product` | Adds a product to the watchlist by product ID or Google Shopping link, in one country, with an optional target price and check interval. | `product` | 1 per check |
| `pricebell_list_tracked` | The watchlist with current prices and trends. Filters: `drops`, `target`, `out_of_stock`, `attention`, `paused`. | none | free |
| `pricebell_tracked_product` | One tracked product: price, stock, target, check interval, last error and full price history. | `product_id` | free |
| `pricebell_update_tracking` | Changes the target price, drop alerts, check interval, or pauses and resumes checks. | `product_id` | free |
| `pricebell_check_now` | Checks the price right away, at most once every 5 minutes. | `product_id` | 1 |
| `pricebell_stop_tracking` | Removes the product and its price history from the watchlist. | `product_id` | free |
| `pricebell_sellers` | The sellers of a tracked product at its latest check, cheapest first, with their prices. | `product_id` | free |
| `pricebell_compare_countries` | The product's price in every country it is tracked in, converted into one currency, with the gap to the cheapest. | `product_id` | free |
| `pricebell_track_in_countries` | Also tracks the product in other countries, which join its comparison. | `product_id`, `regions` | 1 per check, per country |
| `pricebell_update_comparison` | Sets the comparison's currency and its "cheaper in another country" alert. | `product_id` | free |
| `pricebell_leave_comparison` | Takes the product out of its comparison; it stays tracked on its own. | `product_id` | free |
| `pricebell_account` | Plan, credits left, tracked products and their monthly credit use, alert email cost, readable history, requests left on the free plan. | none | free |

## Is this a good price?

Ask Hermes and it combines free calls:

1. `pricebell_search_google_shopping` finds the product ID if you gave a name.
2. `pricebell_price_history` shows where today's price sits between the lowest, highest and average of the last months.
3. For a product you track, `pricebell_sellers` shows who sells it and at what price.

When the product has no history yet, `pricebell_track_product` starts one.

## The watchlist

- **Adding:** `pricebell_track_product` adds a product by product ID or Google Shopping link, in one country (`marketplace`, us by default). A product ID alone works only for a product PriceBell already knows in that country, such as a search result; otherwise send the link. The first check runs within seconds; `wait: true` returns its result in the same answer.
- **Alerts:** with `target_price`, PriceBell emails the account owner when the price reaches it. With `alert_on_drop`, it emails on every drop and when the product is offered again. Each alert email costs 1 credit; on the free plan, only the first 5 products with an alert send emails.
- **Interval:** `interval_minutes` is 1440 (daily) by default. Faster checks need a credit pack or a paid plan: every 60 minutes with a pack or Starter, 30 with Pro or Business, 5 with Scale, Volume or Enterprise.
- **Cost:** each check costs 1 credit, so a product checked daily uses about 30 credits a month. Failed checks are refunded. `paused: true` stops the checks and the cost without losing the history.
- **Removing:** `pricebell_stop_tracking` deletes the product and its history; its description tells the model to ask you first.

## Comparing countries

`pricebell_track_in_countries` tracks the same product in other countries (searched there with the product's title), each one a product of your watchlist with its own checks and credits. `pricebell_compare_countries` then lists every country's local price and the price converted into EUR, USD or GBP at the day's reference exchange rates, cheapest first. Converted prices compare list prices: taxes, shipping and warranty differ from one country to another. `pricebell_update_comparison` turns on an email when another country gets at least `alert_percent` cheaper than the home country.

## Example prompts

- "Is €229 a good price for the Sony WH-1000XM5 on Google Shopping in France right now?"
- "Show me the price history of Google Shopping product 6883422599141817139 in the US over the last 90 days."
- "Track this link and tell me when it drops under $300: https://www.google.com/search?udm=28&prds=catalogid:…"
- "Who sells the headphones I track, and who is cheapest?"
- "Also track it in Germany, the UK and Canada, and tell me where it is cheapest in euros."
- "How many PriceBell credits do I have left?"

## Credits and errors

- Searching, history, sellers, comparisons, the watchlist and the account are free. Price checks cost 1 credit each, alert emails 1 credit each. The cost is in each tool's description, so the model knows it before it calls. The free plan includes 200 API requests a month and reads the last 30 days of history; a plan or a credit pack lifts both. Plans and prices: [pricebell.dev/pricing](https://www.pricebell.dev/pricing).
- Errors come back to the model as `{"error": "PriceBell: <message>"}` with the API's own message (invalid key, no credits left, rate limit), so it can fix the input instead of stopping. When a scheduled check fails, the reason is in the product's `last_error`.
- Calls time out after 60 seconds.

## What it does on your machine

- **Network:** calls `https://www.pricebell.dev/api/v1` only, with your `PRICEBELL_API_KEY`, and refuses a redirect to any other address, so the key never leaves that host. Some calls use credits on your PriceBell account.
- **Credentials:** reads the key only through Hermes's secret scope. It stores nothing.
- **Nothing else:** no files written, no processes started, no telemetry, no self-update. Standard library only, no dependencies.

## Development

```sh
python -m pytest
```

The tests mock the network and run without Hermes installed.

## Contact

- Source: https://github.com/pricebelldev/hermes-plugin-pricebell
- PriceBell: https://www.pricebell.dev
- Issues: https://github.com/pricebelldev/hermes-plugin-pricebell/issues

## License

MIT

Google Shopping is a trademark of Google LLC. PriceBell is an independent service, not affiliated with, endorsed or sponsored by Google.
