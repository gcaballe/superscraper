from playwright.sync_api import sync_playwright
import json
import sys

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        algolia_data = {}

        def on_response(response):
            try:
                url = response.url
                if "algolia" in url.lower() and response.status == 200:
                    body = response.json()
                    if "results" in body:
                        algolia_data['url'] = url
                        algolia_data['headers'] = dict(response.request.headers)
                        algolia_data['post_data'] = response.request.post_data
                        algolia_data['body'] = body
            except Exception:
                pass

        page.on("response", on_response)
        print("Navigating...")
        try:
            page.goto("https://www.aldi.es/busqueda.html?q=leche", wait_until="load", timeout=60000)
            print("Page loaded, waiting for data...")
            page.wait_for_timeout(10000)
        except Exception as e:
            print(f"Navigation Error: {e}")

        if not algolia_data:
            print("No Algolia data captured.")
        else:
            print("=== ALGOLIA REQUEST URL ===")
            print(algolia_data.get('url', 'NOT FOUND'))
            
            print("\n=== REQUEST HEADERS ===")
            print(json.dumps(algolia_data.get('headers', {}), indent=2))
            
            print("\n=== POST DATA ===")
            print(algolia_data.get('post_data', 'none'))
            
            print("\n=== FIRST HIT ===")
            results = algolia_data.get('body', {}).get('results', [])
            if results and results[0].get('hits'):
                print(json.dumps(results[0]['hits'][0], indent=2, ensure_ascii=False))
            else:
                print("No hits found")
                print("Body keys:", list(algolia_data.get('body', {}).keys()))
        
        browser.close()

if __name__ == "__main__":
    run()
