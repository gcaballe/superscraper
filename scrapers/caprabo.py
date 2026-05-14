"""
Caprabo online scraper (capraboacasa.com — Eroski platform).
Search URL: https://www.capraboacasa.com/es/search/results/?q={query}
Products are embedded as data-metrics JSON attributes in the SSR page.
"""
import re
import json
import unicodedata
import curl_cffi.requests as ccffi

_SEARCH_URL = "https://www.capraboacasa.com/es/search/results/"
_HDRS = {
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "es-ES",
    "Referer": "https://www.capraboacasa.com/es/supermercado/",
}


def _normalize(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _unit_price(price: float, name: str) -> str:
    """Compute €/kg or €/l from the product name description."""
    # Patterns: "pack 4x110 g", "brik 1 litro", "tarrina 950 g", "botella 1,5 litros"
    name_l = name.lower()

    # NxM grams/ml/cl
    m = re.search(r'(\d+)\s*x\s*([\d,]+)\s*(g|ml|cl)\b', name_l)
    if m:
        n, qty_s, unit = int(m.group(1)), float(m.group(2).replace(",", ".")), m.group(3)
        total_g = n * qty_s
        if unit == "cl":
            total_g *= 10  # cl → ml
        if total_g >= 100:
            per_kg = price / (total_g / 1000)
            label = "kg" if unit == "g" else "l"
            return f"{per_kg:.2f} €/{label}"

    # N kg / N g
    m = re.search(r'([\d,]+)\s*kg\b', name_l)
    if m:
        kg = float(m.group(1).replace(",", "."))
        if kg > 0:
            return f"{price / kg:.2f} €/kg"

    m = re.search(r'([\d,]+)\s*g\b', name_l)
    if m:
        g = float(m.group(1).replace(",", "."))
        if g >= 10:
            return f"{price / (g / 1000):.2f} €/kg"

    # N litros / N l
    m = re.search(r'([\d,]+)\s*litros?\b', name_l)
    if m:
        l = float(m.group(1).replace(",", "."))
        if l > 0:
            return f"{price / l:.2f} €/l"

    m = re.search(r'([\d,.]+)\s*l\b', name_l)
    if m:
        l = float(m.group(1).replace(",", "."))
        if l > 0:
            return f"{price / l:.2f} €/l"

    return ""


def search_product(query: str) -> dict | None:
    session = ccffi.Session(impersonate="chrome120")
    r = session.get(_SEARCH_URL, params={"q": query}, headers=_HDRS,
                    timeout=20, allow_redirects=True)
    r.raise_for_status()

    # Extract all data-metrics JSON attributes and deduplicate by item_id
    raw_attrs = re.findall(r'data-metrics="([^"]+)"', r.text)
    seen: set[str] = set()
    candidates: list[dict] = []

    for raw in raw_attrs:
        try:
            data = json.loads(raw.replace("&quot;", '"'))
            items = data.get("ecommerce", {}).get("items", [])
            for item in items:
                iid = item.get("item_id", "")
                if iid and iid not in seen:
                    seen.add(iid)
                    candidates.append(item)
        except (json.JSONDecodeError, KeyError):
            continue

    if not candidates:
        return None

    # Pick best match by name similarity to query
    query_words = _normalize(query).split()
    best = max(
        candidates,
        key=lambda it: sum(1 for w in query_words if w in _normalize(it.get("item_name", "")))
    )

    name = best.get("item_name", "")
    price = float(best.get("price", 0))

    return {
        "name": name,
        "description": name,
        "price": price,
        "price_per_kg": _unit_price(price, name),
    }
