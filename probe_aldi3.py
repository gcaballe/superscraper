import curl_cffi.requests as ccffi
import json
import re

session = ccffi.Session(impersonate="chrome110")
print("Extracting Algolia config from search page...")
try:
    res = session.get("https://www.aldi.es/busqueda.html?q=leche", timeout=15)
    # The config is often in a script tag as window.searchConfig or similar
    # Searching for appId and apiKey patterns
    match_id = re.search(r"appId\s*:\s*'([^']+)'", res.text)
    match_key = re.search(r"apiKey\s*:\s*'([^']+)'", res.text)
    match_index = re.search(r"indexName\s*:\s*'([^']+)'", res.text)
    
    if match_id and match_key:
        APP_ID = match_id.group(1)
        API_KEY = match_key.group(1)
        INDEX = match_index.group(1) if match_index else "prod_es_es_es_searchable_posts"
        print(f"Found APP_ID: {APP_ID}, INDEX: {INDEX}")
        
        url = f"https://{APP_ID.lower()}-dsn.algolia.net/1/indexes/*/queries"
        headers = {
            "x-algolia-api-key": API_KEY,
            "x-algolia-application-id": APP_ID,
            "Content-Type": "application/json",
        }
        payload = {"requests": [{"indexName": INDEX, "params": "hitsPerPage=1&query=leche"}]}
        
        r = session.post(url, headers=headers, json=payload, timeout=15)
        print(f"Status: {r.status_code}")
        data = r.json()
        hits = data.get("results", [{}])[0].get("hits", [])
        if hits:
            print(json.dumps(hits[0], indent=2, ensure_ascii=False))
        else:
            print("No hits found.")
    else:
        print("Could not find config in page.")
        # Print a snippet of the page to debug
        print(res.text[:1000])

except Exception as e:
    print(f"Error: {e}")
