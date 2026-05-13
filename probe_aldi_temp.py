import curl_cffi.requests as ccffi
import re

HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9",
}

session = ccffi.Session(impersonate="chrome110")

# Test search URLs
urls = [
    "https://www.aldi.es/search?q=leche",
    "https://www.aldi.es/suche/?q=leche",
    "https://api.aldi.es/v1/products/search?q=leche",
    "https://www.aldi.es/buscar.html?q=leche",
]
print("--- Testing Candidate Search URLs ---")
for url in urls:
    try:
        r = session.get(url, headers=HEADERS, timeout=10, allow_redirects=True)
        print(f"{r.status_code} -> {url}")
        if r.status_code == 200:
            print(f"  Content-Type: {r.headers.get('content-type','')}")
            print(f"  First 500 chars: {r.text[:500].strip()}")
    except Exception as e:
        print(f"Error for {url}: {e}")

print("\n--- Inspecting Homepage for Search Clues ---")
try:
    r = session.get("https://www.aldi.es/", headers=HEADERS, timeout=10)
    print(f"Homepage status: {r.status_code}")
    if r.status_code == 200:
        html = r.text
        # Look for search inputs
        inputs = re.findall(r'<input[^>]*>', html)
        search_inputs = [i for i in inputs if "search" in i.lower() or "buscar" in i.lower() or "q" in i.lower()]
        print(f"Found {len(search_inputs)} potential search inputs:")
        for si in search_inputs[:5]:
            print(f"  {si}")
        
        # Look for search scripts
        scripts = re.findall(r'<script[^>]*>.*?</script>', html, re.DOTALL)
        search_scripts = [s for s in scripts if "search" in s.lower() or "buscar" in s.lower() or "api" in s.lower()]
        print(f"Found {len(search_scripts)} potential search scripts (showing first few chars of each):")
        for ss in search_scripts[:3]:
             print(f"  {ss[:200]}...")
except Exception as e:
    print(f"Error fetching homepage: {e}")
