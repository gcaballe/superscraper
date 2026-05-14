"""
BonArea scraper — uses the public category page (bonarea-online.com).
Approach: fetch category tree via ShoppingBody POST, match query keywords against
category names, load the best-matching category page, then return the closest
product name match.
"""
import re
import unicodedata
import curl_cffi.requests as ccffi
from bs4 import BeautifulSoup

_BASE = "https://www.bonarea-online.com"
_AJAX_HDRS = {
    "X-Requested-With": "XMLHttpRequest",
    "Content-Type": "application/x-www-form-urlencoded",
}


def _normalize(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _get_categories(session) -> list[tuple[str, str]]:
    """Return flat list of (cat_id, cat_name) for all leaf categories."""
    r = session.post(
        f"{_BASE}/es/shop/ShoppingBody",
        headers=_AJAX_HDRS,
        data={"search": "", "idNivell": ""},
        timeout=15,
    )
    r.raise_for_status()

    def walk(nodes):
        for n in nodes:
            idn = n.get("idNivell") or n.get("identifier", "")
            desc = n.get("descripcio") or n.get("description", "")
            children = n.get("children") or []
            if idn and desc:
                yield (idn, desc)
            if children:
                yield from walk(children)

    return list(walk(r.json().get("nivells", [])))


def _get_products(session, cat_id: str) -> list[tuple[str, str, str]]:
    """Fetch category page and return list of (name, unit_price_text, ref_price_text)."""
    url_id = cat_id.replace("*", "_")
    r = session.get(f"{_BASE}/es/shop/shopping/{url_id}", timeout=15)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    items = soup.find_all(attrs={"data-id": True})
    prices = soup.find_all(class_="price")

    products = []
    for item, price_div in zip(items, prices):
        name = item.get("data-name", "")
        span = price_div.find("span")
        unit_text = span.get_text(strip=True) if span else ""
        # Full text: "5,70 €/u.(0,95 €/l)" — strip the unit-price part to get ref
        full_text = price_div.get_text(separator=" ", strip=True)
        ref_text = full_text.replace(unit_text, "").strip("() ")
        products.append((name, unit_text, ref_text))
    return products


def _parse_price(unit_text: str) -> float:
    """Extract numeric value from '5,70 €/u.' → 5.70"""
    m = re.search(r"[\d]+[,.][\d]+|[\d]+", unit_text)
    if not m:
        return 0.0
    return float(m.group().replace(",", "."))


def search_product(query: str) -> dict | None:
    session = ccffi.Session(impersonate="chrome120")

    # 1. Get category tree
    cats = _get_categories(session)

    # 2. Score each category against query keywords
    query_words = _normalize(query).split()
    best_id = None
    best_score = -1
    for cat_id, cat_name in cats:
        norm = _normalize(cat_name)
        score = sum(1 for w in query_words if w in norm)
        if score > best_score:
            best_score = score
            best_id = cat_id

    if best_id is None or best_score == 0:
        return None

    # 3. Get products from best-matching category
    products = _get_products(session, best_id)
    if not products:
        return None

    # 4. Score each product against query
    best_prod = None
    best_prod_score = -1
    for name, unit_text, ref_text in products:
        norm_name = _normalize(name)
        score = sum(1 for w in query_words if w in norm_name)
        if score > best_prod_score:
            best_prod_score = score
            best_prod = (name, unit_text, ref_text)

    if best_prod is None:
        return None

    name, unit_text, ref_text = best_prod
    price = _parse_price(unit_text)

    return {
        "name": name,
        "description": "",
        "price": price,
        "price_per_kg": ref_text,
    }
