"""
Mercadona scraper — uses the public categories API.
Approach: match query keywords against subcategory names, fetch products from the
best-matching subcategory, then return the closest product match.
"""
import re
import unicodedata
import curl_cffi.requests as ccffi

_BASE = "https://tienda.mercadona.es/api"
_HDRS = {"Accept": "application/json", "Accept-Language": "es-ES"}


def _normalize(text: str) -> str:
    """Lowercase + strip accents."""
    nfkd = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _get_subcategories(session) -> list[tuple[int, str]]:
    """Return list of (subcat_id, subcat_name) for all Mercadona subcategories."""
    r = session.get(f"{_BASE}/categories/", headers=_HDRS, timeout=15)
    r.raise_for_status()
    cats = []
    for top in r.json()["results"]:
        for sub in top.get("categories", []):
            cats.append((sub["id"], sub["name"]))
    return cats


def _get_products(session, cat_id: int) -> list[dict]:
    """Return list of product dicts from a subcategory."""
    r = session.get(f"{_BASE}/categories/{cat_id}/", headers=_HDRS, timeout=15)
    r.raise_for_status()
    products = []
    for section in r.json().get("categories", []):
        products.extend(section.get("products", []))
    return products


def _unit_price_str(pi: dict) -> str:
    """Format reference_price + reference_format as €/unit string."""
    ref = pi.get("reference_price")
    fmt = pi.get("reference_format", "")
    if ref and fmt:
        try:
            val = float(ref)
            return f"{val:.2f} €/{fmt}"
        except (ValueError, TypeError):
            pass
    return ""


def search_product(query: str) -> dict | None:
    session = ccffi.Session(impersonate="chrome120")

    # 1. Get all subcategories
    subcats = _get_subcategories(session)

    # 2. Score each subcategory against the query keywords
    query_words = _normalize(query).split()

    best_id = None
    best_score = -1
    for cat_id, cat_name in subcats:
        norm_name = _normalize(cat_name)
        score = sum(1 for w in query_words if w in norm_name)
        if score > best_score:
            best_score = score
            best_id = cat_id

    if best_id is None or best_score == 0:
        return None

    # 3. Get products from best-matching subcategory
    products = _get_products(session, best_id)
    if not products:
        return None

    # 4. Score each product against the query
    norm_query = _normalize(query)
    best_prod = None
    best_prod_score = -1
    for prod in products:
        name = prod.get("display_name", "")
        norm_name = _normalize(name)
        score = sum(1 for w in query_words if w in norm_name)
        if score > best_prod_score:
            best_prod_score = score
            best_prod = prod

    if best_prod is None:
        return None

    pi = best_prod.get("price_instructions", {})
    # unit_price = price you pay (full pack price if multi-pack, else single-item price)
    price_raw = pi.get("unit_price") or pi.get("bulk_price", "0")
    try:
        price = float(price_raw)
    except (ValueError, TypeError):
        price = 0.0

    return {
        "name": best_prod.get("display_name", ""),
        "description": f"{pi.get('unit_name', '')} × {pi.get('total_units', '')}".strip(" ×"),
        "price": price,
        "price_per_kg": _unit_price_str(pi),
    }
