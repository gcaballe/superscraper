import curl_cffi.requests as ccffi

s = ccffi.Session(impersonate="chrome120")

urls = [
    "https://dispoch.com/wp-json/wc/v3/products?search=estrella&per_page=5",
    "https://dispoch.com/wp-admin/admin-ajax.php?action=dgwt_wcas_search&q=estrella&l=es_ES",
    "https://dispoch.com/?dgwt_wcas=1&q=estrella",
    "https://dispoch.com/?s=estrella&post_type=product",
]

headers = {
    "Accept": "application/json, text/html, */*",
    "Accept-Language": "ca-ES,ca;q=0.9,es;q=0.8",
    "Referer": "https://dispoch.com/",
}

for url in urls:
    try:
        r = s.get(url, headers=headers, timeout=15)
        print(f"{r.status_code} | {url[:80]}")
        ct = r.headers.get("content-type", "")
        print(f"  Content-Type: {ct}")
        if "json" in ct:
            print(f"  Body: {r.text[:500]}")
        else:
            found = "ESTRELLA" in r.text
            print(f"  Contains ESTRELLA: {found}")
            print(f"  Body size: {len(r.text)}")
        print()
    except Exception as e:
        print(f"ERROR {url[:60]}: {e}")
        print()
