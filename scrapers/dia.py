import urllib.parse

import curl_cffi.requests as ccffi
from bs4 import BeautifulSoup

SEARCH_URL = "https://www.dia.es/search?q={query}"

HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
}


def search_product(query: str) -> dict | None:
    """Busca un producto en DIA y devuelve el primero resultado con nombre, precio y precio/kg."""
    url = SEARCH_URL.format(query=urllib.parse.quote_plus(query))

    session = ccffi.Session(impersonate="chrome110")
    response = session.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    name_tag = soup.find("a", {"data-test-id": "search-product-card-name"})
    if not name_tag:
        return None

    name = name_tag.get_text(strip=True)

    price_tag = soup.find("p", {"data-test-id": "search-product-card-unit-price"})
    price = price_tag.get_text(strip=True) if price_tag else None

    kilo_tag = soup.find("p", {"data-test-id": "search-product-card-kilo-price"})
    price_per_kg = kilo_tag.get_text(strip=True) if kilo_tag else None

    return {"name": name, "price": price, "price_per_kg": price_per_kg}
