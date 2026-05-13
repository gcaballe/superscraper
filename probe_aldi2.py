"""Probe ALDI Spain - capture full Algolia API request."""
from playwright.sync_api import sync_playwright
import json

QUERY = "leche"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    captured_requests = []
    captured_responses = []

    def on_request(request):
        url = request.url
        if "algolia" in url.lower():
            captured_requests.append({
                "url": url,
                "method": request.method,
                "headers": dict(request.headers),
                "post_data": request.post_data,
            })

    def on_response(response):
        url = response.url
        if "algolia" in url.lower() and response.status == 200:
            try:
                body = response.json()
                captured_responses.append({"url": url, "body": body})
            except:
                pass

    page.on("request", on_request)
    page.on("response", on_response)
    
    print(f"Navigating to ALDI search for '{QUERY}'...")
    try:
        page.goto(f"https://www.aldi.es/busqueda.html?q={QUERY}", wait_until="networkidle", timeout=60000)
    except Exception as e:
        print(f"Navigation error: {e}")
    page.wait_for_timeout(5000)
    
    print(f"\n=== CAPTURED ALGOLIA REQUESTS ({len(captured_requests)}) ===")
    for req in captured_requests:
        print(f"\nURL: {req['url']}")
        print(f"Method: {req['method']}")
        print(f"Headers: {json.dumps(req['headers'], indent=2)}")
        if req['post_data']:
            print(f"POST Data: {req['post_data'][:2000]}")
    
    print(f"\n=== CAPTURED ALGOLIA RESPONSES ({len(captured_responses)}) ===")
    for resp in captured_responses:
        print(f"\nURL: {resp['url']}")
        body_str = json.dumps(resp['body'], indent=2)
        print(f"Body preview (first 4000 chars): {body_str[:4000]}")
    
    browser.close()
