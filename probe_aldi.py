"""Probe ALDI Spain - intercept API calls during product search."""
from playwright.sync_api import sync_playwright

QUERY = "leche"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    captured = []

    def on_response(response):
        url = response.url
        status = response.status
        if status == 200 and any(k in url.lower() for k in ["api", "search", "product", "catalog", "busqu", "solr", "algolia", "elastic"]):
            try:
                ct = response.headers.get("content-type", "")
                if "json" in ct:
                    body = response.json()
                    captured.append({"url": url, "body": str(body)[:1000]})
                else:
                    captured.append({"url": url, "body": ""})
            except:
                captured.append({"url": url, "body": "(non-json)"})

    page.on("response", on_response)
    
    print(f"Navigating to ALDI search page for '{QUERY}'...")
    page.goto(f"https://www.aldi.es/busqueda.html?q={QUERY}", wait_until="networkidle", timeout=30000)
    page.wait_for_timeout(5000)
    
    # Also check the page title and look for product elements
    title = page.title()
    print(f"Page title: {title}")
    
    # Look for product cards
    products = page.query_selector_all("[class*='product'], [class*='Product'], [class*='item'], article")
    print(f"Found {len(products)} potential product elements")
    
    # Print all captured API calls
    print(f"\nCaptured {len(captured)} API calls:")
    for c in captured:
        print(f"\n  URL: {c['url']}")
        if c['body'] != "":
            print(f"  Body preview: {c['body'][:500]}")
    
    # Also capture ALL requests URLs for inspection
    all_captured = []
    page2 = browser.new_page()
    def on_request(request):
        all_captured.append(request.url)
    page2.on("request", on_request)
    page2.goto(f"https://www.aldi.es/busqueda.html?q={QUERY}", wait_until="networkidle", timeout=30000)
    page2.wait_for_timeout(3000)
    
    print("\n\nAll requests made (filtered for interesting ones):")
    for u in all_captured:
        if any(k in u.lower() for k in ["api", "search", "json", "product", "catalog", "query", "busqu"]):
            print(f"  {u}")
    
    browser.close()
