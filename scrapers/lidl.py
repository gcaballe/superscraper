import json
import re
import urllib.parse

import curl_cffi.requests as ccffi
from bs4 import BeautifulSoup

SEARCH_URL = "https://www.lidl.es/q/search?q={query}"

HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9",
}


def _unit_price(price: float, packaging: str) -> str | None:
    """Compute price per kg or per litre from packaging text, e.g. '16x125 g', '1 l'."""
    s = packaging.lower().strip()

    # NxM unit  (e.g. "16x125 g", "6x1 l")
    m = re.match(r"(\d+)\s*x\s*(\d+(?:[.,]\d+)?)\s*(g|kg|ml|cl|l)\b", s)
    if m:
        count = float(m.group(1))
        amount = float(m.group(2).replace(",", "."))
        unit = m.group(3)
        total = count * amount
    else:
        # Simple "N unit" (e.g. "500 g", "1 l", "1,5 l")
        m = re.match(r"(\d+(?:[.,]\d+)?)\s*(g|kg|ml|cl|l)\b", s)
        if not m:
            return None
        total = float(m.group(1).replace(",", "."))
        unit = m.group(2)

    if unit == "g":
        ppu = price / (total / 1000)
        return f"{ppu:.2f} €/kg".replace(".", ",")
    if unit == "kg":
        ppu = price / total
        return f"{ppu:.2f} €/kg".replace(".", ",")
    if unit == "ml":
        ppu = price / (total / 1000)
        return f"{ppu:.2f} €/l".replace(".", ",")
    if unit == "cl":
        ppu = price / (total / 100)
        return f"{ppu:.2f} €/l".replace(".", ",")
    if unit == "l":
        ppu = price / total
        return f"{ppu:.2f} €/l".replace(".", ",")
    return None


def search_product(query: str) -> dict | None:
    """Busca un producto en LIDL España y devuelve el primer resultado con precio."""
    url = SEARCH_URL.format(query=urllib.parse.quote_plus(query))

    session = ccffi.Session(impersonate="chrome120")
    response = session.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    for card in soup.select("[data-grid-data]"):
        data = json.loads(card["data-grid-data"])

        if not data.get("havingPrice"):
            continue

        title = data.get("title") or data.get("fullTitle")
        if not title:
            continue

        price_obj = data.get("price", {})
        price_value = price_obj.get("price")
        if price_value is None:
            continue

        packaging = (price_obj.get("packaging") or {}).get("text") or ""
        price_str = f"{price_value:.2f} €".replace(".", ",")
        unit_price = _unit_price(price_value, packaging) if packaging else None

        return {
            "name": title,
            "description": packaging or None,
            "price": price_str,
            "price_per_kg": unit_price,
        }

    return None
