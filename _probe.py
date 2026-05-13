"""Probe Bonpreu - interceptar la API de búsqueda con Playwright."""
from playwright.sync_api import sync_playwright

QUERY = "yogur griego"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    captured = []

    def on_response(response):
        url = response.url
        if response.status == 200 and any(k in url for k in ["api", "search", "product", "catalog"]):
            captured.append(url)

    page.on("response", on_response)
    page.goto("https://www.bonpreuesclat.cat/ca/home", wait_until="networkidle", timeout=30000)
    page.wait_for_timeout(3000)

    # Buscar el input de búsqueda
    search_input = page.query_selector(
        "input[type='search'], input[placeholder*='Cerca'], input[placeholder*='Busca'], header input"
    )
    if search_input:
        print("Input encontrado, buscando...")
        search_input.fill(QUERY)
        search_input.press("Enter")
        page.wait_for_timeout(8000)
    else:
        print("No input encontrado. Inputs disponibles:")
        for inp in page.query_selector_all("input"):
            print(f"  type={inp.get_attribute('type')} placeholder={inp.get_attribute('placeholder')}")

    browser.close()

print("\nAPI calls:")
for url in captured:
    print(" ", url)
