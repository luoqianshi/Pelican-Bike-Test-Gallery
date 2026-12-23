from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

output = Path(r".")
with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        headless=True,
        args=["--no-sandbox"],
    )
    page = browser.new_page(viewport={"width": 1200, "height": 720}, device_scale_factor=1)
    page.goto(Path("pelican-bicycle.svg").resolve().as_uri())
    page.evaluate("document.rootElement.pauseAnimations()")
    for t in (0, 1.25, 5):
        page.evaluate(f"document.rootElement.setCurrentTime({t})")
        page.screenshot(path=str(output / f"pelican-{str(t).replace('.', '_')}.png"))
    browser.close()

first = Image.open(output / "pelican-0.png").convert("RGB")
half = Image.open(output / "pelican-1_25.png").convert("RGB")
last = Image.open(output / "pelican-5.png").convert("RGB")
print("0s vs 5s identical:", ImageChops.difference(first, last).getbbox() is None)
print("0s vs 1.25s animated:", ImageChops.difference(first, half).getbbox() is not None)
