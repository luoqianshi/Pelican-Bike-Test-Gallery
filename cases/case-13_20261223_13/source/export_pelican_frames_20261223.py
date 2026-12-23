from pathlib import Path

from playwright.sync_api import sync_playwright

FPS = 30
DURATION = 5
FRAMES = FPS * DURATION
frame_dir = Path(r".\pelican_frames_20261223")
frame_dir.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        headless=True,
        args=["--no-sandbox"],
    )
    page = browser.new_page(
        viewport={"width": 1200, "height": 720},
        device_scale_factor=1,
    )
    page.goto(Path("pelican-bicycle.svg").resolve().as_uri())
    page.evaluate("document.rootElement.pauseAnimations()")

    for index in range(FRAMES):
        page.evaluate(f"document.rootElement.setCurrentTime({index / FPS:.8f})")
        page.screenshot(path=str(frame_dir / f"frame_{index:03d}.png"), type="png")
        if (index + 1) % 30 == 0:
            print(f"Rendered {index + 1}/{FRAMES} frames", flush=True)

    browser.close()

print(frame_dir)
