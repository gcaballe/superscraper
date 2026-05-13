# -*- coding: utf-8 -*-
import curl_cffi.requests as ccffi

HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9",
}

session = ccffi.Session(impersonate="chrome110")

url = "https://www.aldi.es/busqueda.html?q=leche"
print(f"Testing: {url}")
try:
    r = session.get(url, headers=HEADERS, timeout=10)
    print(f"Status Code: {r.status_code}")
    if r.status_code == 200:
        count = r.text.lower().count("leche")
        print(f"Occurrences of 'leche': {count}")
        if "product" in r.text.lower() or "articulo" in r.text.lower():
             print("Found product keywords in HTML.")
        if "mod-search-results" in r.text or "product-grid" in r.text:
            print("Found search result containers.")
except Exception as e:
    print(f"Error: {e}")
