# -*- coding: utf-8 -*-
"""Deterministically render pelican-bicycle.svg (5s loop) to H.264 MP4.
Frames are seeked via SMIL setCurrentTime and captured with Playwright.
"""
import sys, time, subprocess, pathlib
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

SVG = pathlib.Path(r"./pelican-bicycle.svg")
OUT = SVG.with_suffix(".mp4")
LOG = pathlib.Path(r".\pelican_export\ffmpeg.log")
FPS = 30
SECONDS = 5.0
W, H, DSF = 800, 520, 2
N = int(FPS * SECONDS)

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
cmd = [
    ffmpeg, "-y",
    "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
    "-an",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18",
    "-pix_fmt", "yuv420p", "-profile:v", "high",
    "-movflags", "+faststart",
    str(OUT),
]

t0 = time.time()
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=[
        "--force-color-profile=srgb", "--disable-lcd-text",
    ])
    page = browser.new_page(
        viewport={"width": W, "height": H},
        device_scale_factor=DSF,
    )
    page.goto(SVG.as_uri(), wait_until="load")
    page.wait_for_selector("svg")
    page.evaluate("""() => {
        const svg = document.querySelector('svg');
        svg.pauseAnimations();
        svg.setCurrentTime(0);
    }""")

    logf = open(LOG, "wb")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=logf)
    try:
        for i in range(N):
            t = i / FPS
            page.evaluate("(t) => document.querySelector('svg').setCurrentTime(t)", t)
            # ensure the seeked frame has been painted
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            png = page.locator("svg").screenshot(type="png")
            proc.stdin.write(png)
            if i % 30 == 0:
                print(f"frame {i:3d}/{N}  t={t:.2f}s  png={len(png)//1024}KB", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        logf.close()
        browser.close()

print("ffmpeg rc =", rc)
print(f"elapsed {time.time()-t0:.1f}s")
if rc != 0:
    print(LOG.read_text(encoding="utf-8", errors="ignore")[-4000:])
    sys.exit(1)
print("OUT:", OUT, OUT.stat().st_size, "bytes")
