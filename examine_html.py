import curl_cffi.requests as ccffi
import re

HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9",
}

session = ccffi.Session(impersonate="chrome110")

url = "https://www.aldi.es/busqueda.html?q=leche"
r = session.get(url, headers=HEADERS)
print(f"URL: {url}")
print(f"Status: {r.status_code}")

# Extract all occurrences of 'leche' in different casings
matches = re.findall(r'leche', r.text, re.IGNORECASE)
print(f"Case-insensitive 'leche' count: {len(matches)}")

# Look for data-related attributes or JSON in the page
print("Looking for JSON data in page...")
json_scripts = re.findall(r'<script type="application/ld\+json">(.*?)</script>', r.text, re.DOTALL)
print(f"Found {len(json_scripts)} ld+json blocks.")

# Look for any data attributes that might hold results
data_attrs = re.findall(r'data-[a-zA-Z0-9-]+="[^"]+"', r.text)
print(f"Found {len(data_attrs)} data attributes.")

# Print a middle chunk of the HTML to see structure
print("--- HTML Snippet (middle) ---")
print(r.text[len(r.text)//2 : len(r.text)//2 + 1000])
