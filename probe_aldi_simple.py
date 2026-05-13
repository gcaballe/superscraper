import sys
from playwright.sync_api import sync_playwright

QUERY = "leche"

print("Starting script...")
try:
    with sync_playwright() as p:
        print("Launching browser...")
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        captured = []

        def on_response(response):
            url = response.url
            status = response.status
            if status == 200 and any(k in url.lower() for k in ["api", "search", "product", "catalog", "busqu"]):
                captured.append(url)

        page.on("response", on_response)
        
        print(f"Navigating to: https://www.aldi.es/busqueda.html?q={QUERY}")
        page.goto(f"https://www.aldi.es/busqueda.html?q={QUERY}", wait_until="load", timeout=60000)
        print("Page loaded. Waiting 10s...")
        page.wait_for_timeout(10000)
        
        print(f"Page title: {page.title()}")
        print(f"Captured {len(captured)} interesting responses.")
        for url in captured:
            print(f"  URL: {url}")
        
        browser.close()
        print("Browser closed.")
except Exception as e:
    print(f"Error: {e}")
