# superscraper
Scraper de precios de supermercados para Igualada (y alrededores).

## Cómo funciona

Cada supermercado expone sus productos de forma diferente. DIA usa un renderizado SSR con Next.js: la respuesta HTML ya contiene los productos, por lo que basta con hacer una petición GET y parsear el DOM con BeautifulSoup. Consum, en cambio, es una SPA Angular que consume una API REST JSON interna (`/api/rest/V1.0/catalog/product?q=...`).

El obstáculo principal es la detección de bots. DIA usa Akamai Bot Manager, que bloquea clientes HTTP estándar inspeccionando el fingerprint TLS de la conexión. Para evitarlo, se usa `curl_cffi`, una librería que envuelve libcurl con soporte para impersonar el fingerprint TLS de Chrome real (`impersonate="chrome110"`), haciendo que la petición sea indistinguible de un navegador.

El resultado de cada scraper es un dict normalizado con `name`, `price` y `price_per_kg`.

## Instalación

Requiere Python 3.10+.

```bash
git clone https://github.com/tu-usuario/superscraper.git
cd superscraper
setup.bat
```

`setup.bat` crea el entorno virtual e instala las dependencias automáticamente. Para hacerlo manualmente:

```bash
python -m venv venv
venv\Scripts\pip install -r requirements.txt
```

## Uso

```bash
python run.py <supermercado> "<producto>"
```

**Ejemplos:**

```bash
python run.py dia "crema de cacao"
python run.py consum "yogur griego"
```

**Supermercados disponibles:** `dia`, `consum`

**Salida:**
```
Buscando 'crema de cacao' en Dia...
Producto:     Crema al cacao duo Dia Temptation 400 g
Precio:       1,89 €
Precio/unid.: (4,73 €/KILO)
```
