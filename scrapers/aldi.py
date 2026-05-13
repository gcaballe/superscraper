import urllib.parse

import curl_cffi.requests as ccffi

ALGOLIA_APP_ID = "L9KNU74IO7"
ALGOLIA_API_KEY = "19b0e28f08344395447c7bdeea32da58"
ALGOLIA_URL = f"https://{ALGOLIA_APP_ID.lower()}-dsn.algolia.net/1/indexes/*/queries"

HEADERS = {
    "x-algolia-api-key": ALGOLIA_API_KEY,
    "x-algolia-application-id": ALGOLIA_APP_ID,
    "Content-Type": "application/json",
    "Referer": "https://www.aldi.es/",
    "Origin": "https://www.aldi.es",
}


def search_product(query: str) -> dict | None:
    """Busca un producto en ALDI y devuelve el primer resultado con nombre, precio y precio/unidad."""
    encoded = urllib.parse.quote_plus(query)
    payload = {
        "requests": [
            {
                "indexName": "prod_es_es_es_assortment",
                "params": f"hitsPerPage=1&query={encoded}",
            },
            {
                "indexName": "prod_es_es_es_offers",
                "params": f"hitsPerPage=1&query={encoded}",
            },
        ]
    }

    session = ccffi.Session(impersonate="chrome110")
    response = session.post(ALGOLIA_URL, headers=HEADERS, json=payload, timeout=30)
    response.raise_for_status()

    data = response.json()

    # Use assortment first, fall back to offers
    hit = None
    for result in data.get("results", []):
        hits = result.get("hits", [])
        if hits:
            hit = hits[0]
            break

    if not hit:
        return None

    name = hit.get("productName", "")
    price = hit.get("priceFormatted") or None
    base_price = hit.get("basePriceFormatted") or None
    price_per_kg = f"({base_price})" if base_price else None

    return {"name": name, "price": price, "price_per_kg": price_per_kg}
