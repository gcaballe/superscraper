import urllib.parse

import curl_cffi.requests as ccffi

SEARCH_URL = (
    "https://tienda.consum.es/api/rest/V1.0/catalog/product"
    "?page=1&limit=1&offset=0&orderById=13&showProducts=true"
    "&originProduct=undefined&showRecommendations=false&showRecipes=true&q={query}"
)

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "es-ES,es;q=0.9",
    "Referer": "https://tienda.consum.es/",
    "Origin": "https://tienda.consum.es",
}


def search_product(query: str) -> dict | None:
    """Busca un producto en Consum y devuelve el primer resultado con nombre, precio y precio/unidad."""
    url = SEARCH_URL.format(query=urllib.parse.quote_plus(query))

    session = ccffi.Session(impersonate="chrome110")
    response = session.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()

    data = response.json()
    products = data.get("products", [])
    if not products:
        return None

    p = products[0]
    name = p["productData"]["name"]
    description = p["productData"].get("description", "")

    prices = p.get("priceData", {}).get("prices", [])
    if not prices:
        return {"name": name, "description": description, "price": None, "price_per_kg": None}

    price_val = prices[0]["value"]["centAmount"]
    unit_price_val = prices[0]["value"]["centUnitAmount"]
    unit_type = p["priceData"].get("unitPriceUnitType", "")

    price = f"{price_val:.2f} €"
    price_per_kg = f"{unit_price_val:.2f} €/{unit_type}" if unit_type else f"{unit_price_val:.2f} €"

    return {
        "name": name,
        "description": description,
        "price": price,
        "price_per_kg": price_per_kg,
    }
