import sys
import re
import importlib
from concurrent.futures import ThreadPoolExecutor, as_completed


def _fmt_unit_price(raw: str) -> str:
    """Normalize any price-per-unit string to 'X.XX €/kg' or 'X.XX €/L'."""
    if not raw or raw == "-":
        return "-"
    s = raw.strip().lower()

    # Extract the first decimal or integer number
    m = re.search(r"\d+[,.]\d+|\d+", s)
    if not m:
        return "-"
    try:
        value = float(m.group().replace(",", "."))
    except ValueError:
        return "-"

    # Detect unit — order matters (check longer tokens first)
    if "100 ml" in s or "/100ml" in s or "100ml" in s:
        value *= 10          # → €/L
        unit = "L"
    elif "100 g" in s or "/100g" in s or "100g" in s:
        value *= 10          # → €/kg
        unit = "kg"
    elif any(u in s for u in ["kilo", "quilo", "/kg", "= kg", "kg =", " kg"]):
        unit = "kg"
    elif any(u in s for u in ["litre", "litro", "/l", "= l", "l ="]):
        unit = "L"
    elif s.endswith("l") or " l " in s:
        unit = "L"
    else:
        return "-"           # per-article or unknown — not comparable

    return f"{value:.2f} €/{unit}"


SCRAPERS = {
    "dia": "scrapers.dia",
    "consum": "scrapers.consum",
    "aldi": "scrapers.aldi",
    "dispoch": "scrapers.dispoch",
    "bonpreu": "scrapers.bonpreu",
    "lidl": "scrapers.lidl",
    "mercadona": "scrapers.mercadona",
    "caprabo": "scrapers.caprabo",
    "bonarea": "scrapers.bonarea",
    "lasirena": "scrapers.lasirena",
}

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python run.py <supermercado|all> \"nombre del producto\"")
        print(f"Supermercados disponibles: all, {', '.join(SCRAPERS)}")
        sys.exit(1)

    supermarket = sys.argv[1].lower()
    query = sys.argv[2]

    # ── ALL mode: query every scraper in parallel ──────────────────────────────
    if supermarket == "all":
        print(f"Buscando '{query}' en todos los supermercados...\n")

        def _fetch(name, module_path):
            mod = importlib.import_module(module_path)
            try:
                result = mod.search_product(query)
                if isinstance(result, list):
                    result = result[0] if result else None
                return name, result, None
            except Exception as e:
                return name, None, str(e)

        rows = []
        with ThreadPoolExecutor(max_workers=len(SCRAPERS)) as executor:
            futures = {
                executor.submit(_fetch, name, path): name
                for name, path in SCRAPERS.items()
            }
            for future in as_completed(futures):
                rows.append(future.result())

        def _unit_float(r):
            if r[1] is None:
                return float("inf")
            fmt = _fmt_unit_price(str(r[1].get("price_per_kg") or ""))
            m = re.search(r"\d+[,.]\d+|\d+", fmt)
            return float(m.group().replace(",", ".")) if m else float("inf")

        rows.sort(key=lambda r: (r[1] is None, _unit_float(r)))

        # compute mean of rows that have a valid unit price
        unit_vals = [_unit_float(r) for r in rows if _unit_float(r) != float("inf")]
        mean_val  = sum(unit_vals) / len(unit_vals) if unit_vals else None

        col_m, col_u, col_d, col_p, col_pr = 10, 12, 8, 32, 8
        header = f"{'Mercado':<{col_m}}  {'€/kg·L':>{col_u}}  {'vs media':>{col_d}}  {'Producto':<{col_p}}  {'Precio':>{col_pr}}"
        print(header)
        print("-" * len(header))
        for name, result, err in rows:
            if result:
                p_raw = result["price"]
                try:
                    price_s = f"{float(str(p_raw).replace('€','').replace(',','.').strip()):.2f} €"
                except (ValueError, TypeError):
                    price_s = str(p_raw)
                unit_s  = _fmt_unit_price(str(result.get("price_per_kg") or ""))
                uval    = _unit_float((name, result, err))
                if mean_val and uval != float("inf"):
                    diff    = (uval - mean_val) / mean_val * 100
                    diff_s  = f"{diff:+.0f}%"
                else:
                    diff_s  = "-"
                prod_s = result["name"][:col_p]
                print(f"{name.capitalize():<{col_m}}  {unit_s:>{col_u}}  {diff_s:>{col_d}}  {prod_s:<{col_p}}  {price_s:>{col_pr}}")
            else:
                detail = f"({err})" if err else "(sin resultados)"
                print(f"{name.capitalize():<{col_m}}  {'':>{col_u}}  {'':>{col_d}}  {detail}")
        sys.exit(0)

    # ── single supermarket mode ────────────────────────────────────────────────
    if supermarket not in SCRAPERS:
        print(f"Supermercado '{supermarket}' no reconocido. Disponibles: all, {', '.join(SCRAPERS)}")
        sys.exit(1)

    scraper = importlib.import_module(SCRAPERS[supermarket])

    print(f"Buscando '{query}' en {supermarket.capitalize()}...")
    product = scraper.search_product(query)

    if not product:
        print("No se encontraron productos.")
    elif isinstance(product, list):
        for i, p in enumerate(product, 1):
            desc = p.get("description", "")
            name_line = f"{p['name']} - {desc}" if desc else p['name']
            print(f"[{i}] {name_line}")
            print(f"    Precio:       {p['price']}")
            print(f"    Precio/unid.: {p['price_per_kg']}")
    else:
        desc = product.get("description", "")
        name_line = f"{product['name']} - {desc}" if desc else product['name']
        print(f"Producto:     {name_line}")
        print(f"Precio:       {product['price']}")
        print(f"Precio/unid.: {product['price_per_kg']}")
