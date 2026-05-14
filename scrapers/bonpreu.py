import urllib.parse

import curl_cffi.requests as ccffi
from bs4 import BeautifulSoup

SEARCH_URL = "https://www.compraonline.bonpreuesclat.cat/search?q={query}"

HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ca-ES,ca;q=0.9",
}


def search_product(query: str) -> dict | None:
    """Busca un producte a BonPreu i retorna el primer resultat amb nom, preu i preu/unitat."""
    url = SEARCH_URL.format(query=urllib.parse.quote_plus(query))

    session = ccffi.Session(impersonate="chrome120")
    response = session.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    card = soup.select_one("div.product-card-container")
    if not card:
        return None

    name_tag = card.select_one("[data-test='fop-title']")
    if not name_tag:
        return None
    name = name_tag.get_text(strip=True)

    size_tag = card.select_one("[data-test='fop-size']")
    # fop-size may be "150g(23,00 € per quilo)" — keep only the weight part
    description = size_tag.get_text(strip=True).split("(")[0].strip() if size_tag else None

    price_tag = card.select_one("[data-test='fop-price']")
    price = price_tag.get_text(strip=True) if price_tag else None

    unit_tag = card.select_one("[data-test='fop-price-per-unit']")
    price_per_kg = unit_tag.get_text(strip=True) if unit_tag else None

    return {
        "name": name,
        "description": description,
        "price": price,
        "price_per_kg": price_per_kg,
    }
