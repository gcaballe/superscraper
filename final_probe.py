import curl_cffi.requests as ccffi
import re

HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9",
}

session = ccffi.Session(impersonate="chrome110")

# Look for more script references on the homepage that might be relevant
r = session.get("https://www.aldi.es/", headers=HEADERS)
print("--- Found Scripts on Homepage ---")
scripts = re.findall(r'src="([^"]+\.js)"', r.text)
for s in scripts:
    if "search" in s or "api" in s or "vendor" in s or "main" in s:
        print(f"  {s}")

# Check the search.xxx.js content for common API patterns like 'algolia', 'elastic', 'solr', 'graphql', or '/v1/'
search_scripts = [s for s in scripts if "search" in s]
if search_scripts:
    s_url = search_scripts[0]
    if not s_url.startswith('http'):
        s_url = "https://www.aldi.es" + s_url
    print(f"\nProbing search script: {s_url}")
    rs = session.get(s_url, headers=HEADERS)
    for term in ["algolia", "elastic", "solr", "graphql", "api.aldi", "query", "endpoint"]:
        if term in rs.text:
            print(f"Found term '{term}' in search JS.")

# Final check: search query could be passed as a fragment if it's purely client side
# e.g. /busqueda.html#q=leche
