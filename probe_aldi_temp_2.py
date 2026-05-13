import curl_cffi.requests as ccffi
import re

HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9",
}

session = ccffi.Session(impersonate="chrome110")

print("--- Checking for Search Query Parameters ---")
# Try a more standard search path if found in script
urls_to_test = [
    "https://www.aldi.es/busqueda.html?q=leche",
    "https://www.aldi.es/resultados-de-busqueda.html?q=leche"
]
for url in urls_to_test:
    r = session.get(url, headers=HEADERS)
    print(f"{r.status_code} -> {url}")

print("\n--- Inspecting scripts for search endpoints ---")
r = session.get("https://www.aldi.es/", headers=HEADERS)
scripts = re.findall(r"https://cdn-fe-service\.prod\.an-cms\.com/js/search\.[a-z0-9]+\.js", r.text)
if scripts:
    script_url = scripts[0]
    print(f"Fetching script: {script_url}")
    rs = session.get(script_url, headers=HEADERS)
    # Look for API endpoints or URL patterns in the JS
    matches = re.findall(r"/(?:[a-zA-Z0-9_-]+/)*search[^\s'\"]*", rs.text)
    print("Found 'search' strings in JS:")
    for m in set(matches[:10]):
        print(f"  {m}")
