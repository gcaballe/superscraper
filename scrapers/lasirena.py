import json
import re

import curl_cffi.requests as ccffi

SEARCH_URL = (
    "https://www.lasirena.es/api/catalog_system/pub/products/search"
    "?ft={query}&_from=0&_to=10"
)

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "es-ES,es;q=0.9",
    "Referer": "https://www.lasirena.es/",
}


def _price_per_kg(price: float, item: dict, product: dict) -> str | None:
    """Compute price per kg/L from VTEX item data."""
    unit = item.get("measurementUnit", "un").lower()
    multiplier = float(item.get("unitMultiplier") or 1)

    if unit in ("kg", "l", "lt"):
        per = price / multiplier if multiplier else None
        label = "€/kg" if unit == "kg" else "€/L"
        return f"{per:.2f} {label}" if per else None

    # Try to get weight from the "Información complementaria" custom field
    info_raw = product.get("Información complementaria") or product.get("Información complementaria CA")
    if info_raw and isinstance(info_raw, list) and info_raw[0]:
        try:
            info = json.loads(info_raw[0])
            grams = info.get("netAmountGrams")
            if grams and float(grams) > 0:
                kg = float(grams)
                return f"{price / kg:.2f} €/kg"
        except (json.JSONDecodeError, ValueError, TypeError):
            pass

    # Try to extract weight from product name/description
    text = f"{product.get('productName', '')} {product.get('description', '')}"
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(kg|l\b|lt\b|litro)", text, re.I)
    if m:
        try:
            qty = float(m.group(1).replace(",", "."))
            unit_str = m.group(2).lower()
            label = "€/kg" if unit_str == "kg" else "€/L"
            per = price / qty
            return f"{per:.2f} {label}"
        except (ValueError, ZeroDivisionError):
            pass

    return None


def search_product(query: str) -> dict | None:
    """Search La Sirena via the VTEX catalog REST API."""
    url = SEARCH_URL.format(query=query.replace(" ", "%20"))

    session = ccffi.Session(impersonate="chrome120")
    response = session.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()

    products = response.json()
    if not products:
        return None

    for product in products:
        items = product.get("items", [])
        if not items:
            continue
        item = items[0]
        sellers = item.get("sellers", [])
        if not sellers:
            continue
        offer = sellers[0].get("commertialOffer", {})
        price = offer.get("Price")
        available = offer.get("AvailableQuantity", 0)
        if not price or available == 0:
            continue

        name = product.get("productName", "")
        description = product.get("description", "")
        ppkg = _price_per_kg(float(price), item, product)

        return {
            "name": name,
            "description": description,
            "price": f"{float(price):.2f} €",
            "price_per_kg": ppkg or "-",
        }

    return None
