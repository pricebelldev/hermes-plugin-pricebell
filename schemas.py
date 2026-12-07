"""Tool schemas (what the model reads) and how each tool maps to the API."""

MARKETPLACES = [
    "us", "gb", "fr", "de", "es", "it", "nl", "be", "at", "ch", "ie", "pt", "pl", "se", "dk", "no", "fi",
    "cz", "hu", "ro", "gr", "ca", "mx", "br", "ar", "cl", "co", "au", "nz", "in", "sg", "ae", "za",
]

MARKETPLACE = {
    "type": "string",
    "enum": MARKETPLACES,
    "description": (
        "Country whose Google Shopping results are read, in its currency: us (USD, default), gb (GBP), "
        "fr, de, es, it, nl, be, at, ie, pt, fi, gr (EUR), ch (CHF), pl (PLN), se (SEK), dk (DKK), no (NOK), "
        "cz (CZK), hu (HUF), ro (RON), ca (CAD), mx (MXN), br (BRL), ar (ARS), cl (CLP), co (COP), au (AUD), "
        "nz (NZD), in (INR), sg (SGD), ae (AED), za (ZAR)."
    ),
}

GOOGLE_PRODUCT_ID = {
    "type": "string",
    "description": "Google Shopping product ID (the catalogid in a Google Shopping link), from pricebell_search_google_shopping.",
}

PRODUCT_ID = {
    "type": "string",
    "description": "product_id of a tracked product, from pricebell_track_product or pricebell_list_tracked.",
}

DAYS = {
    "type": "integer",
    "minimum": 1,
    "maximum": 730,
    "description": "History period in days. Default: 90. The free plan reads the last 30.",
}

INTERVAL = {
    "type": "integer",
    "enum": [5, 30, 60, 360, 720, 1440],
    "description": (
        "Minutes between two price checks: 1440 (daily, default), 720, 360, 60, 30 or 5. Faster than daily "
        "needs a credit pack or a paid plan: 60 with a pack or Starter, 30 with Pro or Business, 5 with Scale, "
        "Volume or Enterprise."
    ),
}

TARGET_PRICE = {
    "type": "number",
    "description": "Email the account owner when the price goes at or below this amount, in the marketplace's currency.",
}

CURRENCY = {
    "type": "string",
    "enum": ["EUR", "USD", "GBP"],
    "description": "Currency the prices are converted into. The comparison keeps the last one chosen.",
}

# name: (description, JSON schema of the arguments, "METHOD /path" ("/path" alone is a GET), {argument: API parameter}, fixed parameters)
TOOLS = {
    'pricebell_search_google_shopping': (
        ("Search Google Shopping in one country (sponsored results included) to find a product's Google Shopping "
         "product ID. Free, up to 30 searches per hour."),
        {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search keywords."},
                "marketplace": MARKETPLACE,
            },
            "required": ["query"],
        },
        '/search',
        {'query': 'query', 'marketplace': 'marketplace'},
        {},
    ),
    'pricebell_price_history': (
        ("Price history of a Google Shopping product in one country: every price PriceBell has read for this "
         "product ID, oldest first, with the lowest, highest and average over the period (90 days by default). "
         "Free, up to 600 reads per hour; the free plan reads the last 30 days. Empty when nobody tracks the "
         "product there yet: pricebell_track_product starts the history."),
        {
            "type": "object",
            "properties": {
                "google_product_id": GOOGLE_PRODUCT_ID,
                "marketplace": MARKETPLACE,
                "days": DAYS,
            },
            "required": ["google_product_id"],
        },
        '/history',
        {'google_product_id': 'google_product_id', 'marketplace': 'marketplace', 'days': 'days'},
        {},
    ),
    'pricebell_track_product': (
        ("Add a Google Shopping product to the watchlist (by product ID or Google Shopping link) so PriceBell "
         "checks its price in one country on a schedule and emails on drops, when it is offered again, or when "
         "it reaches a target price. A product ID alone works only for a product PriceBell already knows in that "
         "country (a search result); otherwise send its Google Shopping link. Each check costs 1 credit (about 30 "
         "credits a month when checked daily) and each alert email 1 credit; on the free plan only the first 5 "
         "products with an alert send emails. The first check runs within seconds; set wait to get its result in "
         "the answer."),
        {
            "type": "object",
            "properties": {
                "product": {
                    "type": "string",
                    "description": "Google Shopping product ID (6883422599141817139) or Google Shopping product link.",
                },
                "marketplace": MARKETPLACE,
                "target_price": TARGET_PRICE,
                "interval_minutes": INTERVAL,
                "wait": {"type": "boolean", "description": "Answer once the first check is done (up to 45 seconds)."},
            },
            "required": ["product"],
        },
        'POST /products',
        {'product': 'product', 'marketplace': 'marketplace', 'target_price': 'target_price',
         'interval_minutes': 'interval_minutes', 'wait': 'wait'},
        {},
    ),
    'pricebell_list_tracked': (
        ("List the products on the PriceBell watchlist, newest first, with each one's current price, stock, target "
         "and recent price trend. Filter by product ID (and marketplace) to know whether a product is tracked, or "
         "with filter: drops, target, out_of_stock, attention, paused. Free."),
        {
            "type": "object",
            "properties": {
                "google_product_id": {"type": "string", "description": "Only this Google Shopping product ID."},
                "marketplace": {"type": "string", "enum": MARKETPLACES, "description": "Only products tracked in this country."},
                "filter": {
                    "type": "string",
                    "enum": ["all", "drops", "target", "out_of_stock", "attention", "paused"],
                    "description": (
                        "Which products: all (default), drops (cheaper than when added), target (at or below the "
                        "target price), out_of_stock (no offer at the last check), attention (last check failed) "
                        "or paused."
                    ),
                },
                "page": {"type": "integer", "minimum": 1, "description": "Page number. Default: 1."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100, "description": "Products per page. Default: 20."},
            },
            "required": [],
        },
        '/products',
        {'google_product_id': 'google_product_id', 'marketplace': 'marketplace', 'filter': 'filter',
         'page': 'page', 'limit': 'limit'},
        {},
    ),
    'pricebell_tracked_product': (
        ("Get one tracked product: its latest state (price, stock, target price, check interval, last error) and "
         "every price read over the period (90 days by default), including reads made before it was added. Free."),
        {
            "type": "object",
            "properties": {"product_id": PRODUCT_ID, "days": DAYS},
            "required": ["product_id"],
        },
        '/products/{id}',
        {'product_id': 'id', 'days': 'days'},
        {},
    ),
    'pricebell_update_tracking': (
        ("Change how a tracked product is watched: target price (or remove it), email on price drops and when it "
         "is offered again, check interval, or pause and resume checks (a paused product uses no credits). Send "
         "only what changes. Free."),
        {
            "type": "object",
            "properties": {
                "product_id": PRODUCT_ID,
                "target_price": TARGET_PRICE,
                "alert_on_drop": {
                    "type": "boolean",
                    "description": "Email when the price drops or the product is offered again.",
                },
                "interval_minutes": INTERVAL,
                "paused": {"type": "boolean", "description": "true stops the checks for now; false resumes them."},
                "remove_target_price": {"type": "boolean", "description": "true removes the target price."},
            },
            "required": ["product_id"],
        },
        'PATCH /products/{id}',
        {'product_id': 'id', 'target_price': 'target_price', 'alert_on_drop': 'alert_on_drop',
         'interval_minutes': 'interval_minutes', 'paused': 'paused', 'remove_target_price': 'remove_target_price'},
        {},
    ),
    'pricebell_check_now': (
        ("Check a tracked product's price right away instead of waiting for its schedule. Costs 1 credit, at most "
         "once every 5 minutes (earlier calls return the product unchanged). A paused product must be resumed "
         "first. Set wait to get the new price in the answer."),
        {
            "type": "object",
            "properties": {
                "product_id": PRODUCT_ID,
                "wait": {"type": "boolean", "description": "Answer once the check is done (up to 45 seconds)."},
            },
            "required": ["product_id"],
        },
        'POST /products/{id}/check',
        {'product_id': 'id', 'wait': 'query:wait'},
        {},
    ),
    'pricebell_stop_tracking': (
        "Remove a product from the watchlist, with its price history. Free. Ask the user before calling it.",
        {
            "type": "object",
            "properties": {"product_id": PRODUCT_ID},
            "required": ["product_id"],
        },
        'DELETE /products/{id}',
        {'product_id': 'id'},
        {},
    ),
    'pricebell_sellers': (
        ("The sellers of a tracked product at its latest check, cheapest first: each new offer of the product, who "
         "sells it, its price and struck-through price, with the seller count and median price. Free: nothing is "
         "read again; pricebell_check_now refreshes it."),
        {
            "type": "object",
            "properties": {"product_id": PRODUCT_ID},
            "required": ["product_id"],
        },
        '/products/{id}/sellers',
        {'product_id': 'id'},
        {},
    ),
    'pricebell_compare_countries': (
        ("Compare a tracked product across the countries it is tracked in, cheapest first: each country's local "
         "price, the price converted into one currency at the day's reference rates, and how much dearer it is "
         "than the cheapest. Converted prices compare list prices, not taxes or shipping. A product in no "
         "comparison returns its own row alone. Free."),
        {
            "type": "object",
            "properties": {"product_id": PRODUCT_ID, "currency": CURRENCY},
            "required": ["product_id"],
        },
        '/products/{id}/compare',
        {'product_id': 'id', 'currency': 'currency'},
        {},
    ),
    'pricebell_track_in_countries': (
        ("Also track a product in other countries, so they join its comparison. Each country becomes a product of "
         "the watchlist, searched there with the product's title, with its own checks and credits (1 per check) "
         "and the same drop alerts and check interval; all of them fit the plan's product limit, or none is added."),
        {
            "type": "object",
            "properties": {
                "product_id": PRODUCT_ID,
                "regions": {
                    "type": "array",
                    "items": {"type": "string", "enum": MARKETPLACES},
                    "minItems": 1,
                    "description": "Countries (marketplace codes, such as de, gb, ca) to also track the product in.",
                },
                "currency": CURRENCY,
            },
            "required": ["product_id", "regions"],
        },
        'POST /products/{id}/compare',
        {'product_id': 'id', 'regions': 'regions', 'currency': 'currency'},
        {},
    ),
    'pricebell_update_comparison': (
        ("Set a comparison's currency and its \"cheaper in another country\" alert: an email when another "
         "country's converted price is at least alert_percent below the home country's. Each alert email costs "
         "1 credit. Send only what changes."),
        {
            "type": "object",
            "properties": {
                "product_id": PRODUCT_ID,
                "currency": CURRENCY,
                "alert": {"type": "boolean", "description": "Turn the alert on or off."},
                "alert_percent": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 90,
                    "description": "How much cheaper, in %, another country has to be. Default: 10.",
                },
            },
            "required": ["product_id"],
        },
        'PATCH /products/{id}/compare',
        {'product_id': 'id', 'currency': 'currency', 'alert': 'alert', 'alert_percent': 'alert_percent'},
        {},
    ),
    'pricebell_leave_comparison': (
        "Take a product out of its comparison. It stays tracked on its own. Free.",
        {
            "type": "object",
            "properties": {"product_id": PRODUCT_ID},
            "required": ["product_id"],
        },
        'DELETE /products/{id}/compare',
        {'product_id': 'id'},
        {},
    ),
    'pricebell_account': (
        ("Your PriceBell account: plan, credits left (monthly allowance and packs), how many products you track "
         "and the credits they use each month, the credits each alert email costs, the days of history you can "
         "read and, on the free plan (200 API requests a month), the requests left this month. Free and not "
         "counted as a request."),
        {"type": "object", "properties": {}, "required": []},
        '/account',
        {},
        {},
    ),
}
