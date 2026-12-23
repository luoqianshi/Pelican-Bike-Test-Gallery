import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
import imageio_ffmpeg

SVG = Path("pelican-bicycle.svg").resolve().as_uri()
FRAMES = Path("./pelican-check/frames")
OUT = Path("./pelican-bicycle.mp4")
FPS = 30
DUR = 5
N = FPS * DUR

FRAMES.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 1000})
    page.goto(SVG)
    page.wait_for_load_state("networkidle")
    page.evaluate(
        "() => { const s=document.querySelector('svg');"
        " s.pauseAnimations(); s.style.width='1600px'; s.style.height='1000px'; }"
    )
    for i in range(N):
        t = i / FPS
        page.evaluate(f"() => document.querySelector('svg').setCurrentTime({t})")
        page.screenshot(path=str(FRAMES / f"f-{i:04d}.png"))
    browser.close()
print(f"captured {N} frames")

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
cmd = [
    ffmpeg, "-y",
    "-framerate", str(FPS),
    "-i", str(FRAMES / "f-%04d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "-crf", "18", "-preset", "medium",
    "-movflags", "+faststart",
    str(OUT),
]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    print(r.stderr[-3000:])
    raise SystemExit(1)
print("encoded:", OUT, OUT.stat().st_size, "bytes")