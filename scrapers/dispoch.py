import re
import time
import urllib.parse

import curl_cffi.requests as ccffi
from bs4 import BeautifulSoup

SEARCH_URL = "https://dispoch.com/?s={query}&post_type=product"

HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ca-ES,ca;q=0.9,es;q=0.8",
}


def search_product(query: str) -> list[dict] | None:
    """Busca un producte a Dispoch i retorna tots els resultats amb nom, unitats i preu."""
    session = ccffi.Session(impersonate="chrome120")

    # Visit homepage first to obtain session cookies and bypass bot protection
    session.get("https://dispoch.com/", headers=HEADERS, timeout=30)
    time.sleep(0.5)

    url = SEARCH_URL.format(query=urllib.parse.quote_plus(query))
    response = session.get(url, headers={**HEADERS, "Referer": "https://dispoch.com/"}, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    items = soup.select("li.product")
    if not items:
        return None

    results = []
    for item in items:
        name_tag = item.select_one("h2.woocommerce-loop-product__title a")
        if not name_tag:
            continue
        name = name_tag.get_text(strip=True)

        units_tag = item.select_one("small.product-subtitle")
        units = units_tag.get_text(strip=True) if units_tag else None

        price_tag = item.select_one("span.woocommerce-Price-amount bdi")
        if price_tag:
            # Strip the currency symbol child and keep just the number, then append €
            price_text = price_tag.get_text(strip=True).replace("\xa0", " ")
            # Remove any non-numeric chars except comma/dot/space at the end
            price_num = re.sub(r"[^\d,\.]", "", price_text.strip())
            price = f"{price_num} €" if price_num else None
        else:
            price = None

        # Compute price per unit if possible
        price_per_unit = None
        if price and units:
            match_units = re.search(r"(\d+)", units)
            match_price = re.search(r"[\d,\.]+", price)
            if match_units and match_price:
                try:
                    n_units = int(match_units.group(1))
                    n_price = float(match_price.group().replace(",", "."))
                    price_per_unit = f"{n_price / n_units:.2f} €/unitat"
                except (ValueError, ZeroDivisionError):
                    pass

        results.append({
            "name": name,
            "description": units,
            "price": price,
            "price_per_kg": price_per_unit,
        })

    return results if results else None
