import sys

SCRAPERS = {
    "dia": "scrapers.dia",
    "consum": "scrapers.consum",
    "aldi": "scrapers.aldi",
    "dispoch": "scrapers.dispoch",
}

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python run.py <supermercado> \"nombre del producto\"")
        print(f"Supermercados disponibles: {', '.join(SCRAPERS)}")
        sys.exit(1)

    supermarket = sys.argv[1].lower()
    query = sys.argv[2]

    if supermarket not in SCRAPERS:
        print(f"Supermercado '{supermarket}' no reconocido. Disponibles: {', '.join(SCRAPERS)}")
        sys.exit(1)

    import importlib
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
