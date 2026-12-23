from playwright.sync_api import sync_playwright

OUT = "./pelican-check"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 800, "height": 500})
    page.goto("http://localhost:8765/pelican-bicycle.svg")
    page.wait_for_load_state("networkidle")
    page.evaluate(
        "() => { const s=document.querySelector('svg');"
        " s.pauseAnimations(); s.style.width='800px'; s.style.height='500px'; }"
    )
    for t in [0.0, 0.625, 1.25, 1.875]:
        page.evaluate(f"() => document.querySelector('svg').setCurrentTime({t})")
        page.screenshot(path=f"{OUT}/frame-{t}.png")
    print("done", page.evaluate("() => location.href"))
    browser.close()