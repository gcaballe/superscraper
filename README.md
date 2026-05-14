# superscraper
Scraper de precios de supermercados para Igualada (y alrededores).

## Instalación

Requiere Python 3.10+.

```bash
git clone https://github.com/tu-usuario/superscraper.git
cd superscraper
setup.bat
```

`setup.bat` crea el entorno virtual e instala las dependencias automáticamente.

## Uso

```bash
venv\Scripts\python run.py <supermercado> "<producto>"
```

**Supermercados disponibles:** `dia`, `consum`, `aldi`, `dispoch`, `bonpreu`, `lidl`, `mercadona`, `caprabo`, `bonarea`

**Salida:**
```
Buscando 'leche semidesnatada' en Mercadona...
Producto:     Leche semidesnatada Hacendado - briks × 6
Precio:       5.04
Precio/unid.: 0.84 €/L
```

## Técnica por supermercado

Todos los scrapers usan `curl_cffi` con `impersonate="chrome120"` para evadir la detección de bots por TLS fingerprint. Cada scraper devuelve un dict con `name`, `description`, `price` y `price_per_kg`.

| Supermercado | Método |
|---|---|
| **DIA** | GET SSR (Next.js). Productos embebidos en HTML; parseo con BeautifulSoup. |
| **Consum** | API REST JSON interna (`/api/rest/V1.0/catalog/product?q=`). |
| **ALDI** | API Algolia (`/1/indexes/*/queries`) con credenciales públicas embebidas en el HTML. |
| **Dispoch** | GET SSR. Productos en HTML; parseo con BeautifulSoup + regex de precio. |
| **BonPreu** | GET SSR. Página de búsqueda HTML; parseo con BeautifulSoup. |
| **Lidl** | API interna JSON (`/api/grid/products?q=`). |
| **Mercadona** | API pública de categorías (`/api/categories/{id}/`). Se puntúa cada subcategoría por solapamiento de keywords y se busca el mejor producto dentro de ella. |
| **Caprabo** | GET SSR (capraboacasa.com). Productos embebidos como atributos `data-metrics` JSON en el HTML; parseo con regex + `json.loads`. |
| **BonArea** | GET SSR (bonarea-online.com). Se obtiene el árbol de categorías vía POST a `/es/shop/ShoppingBody`, se puntúa la mejor categoría por keywords y se parsean los productos con BeautifulSoup desde la página de categoría. |
