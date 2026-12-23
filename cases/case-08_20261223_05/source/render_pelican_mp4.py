import pathlib
import subprocess
import sys

from playwright.sync_api import sync_playwright
import imageio_ffmpeg

SVG = pathlib.Path(r"./pelican-cycling.svg")
FRAMES = pathlib.Path(r".\pelican_frames")
OUT = pathlib.Path(r"./pelican-cycling.mp4")

FPS = 25
DUR = 5.0
N = int(FPS * DUR)  # 125 frames, frame 125 == frame 0 (perfect loop)

FRAMES.mkdir(exist_ok=True)
for old in FRAMES.glob("frame_*.png"):
    old.unlink()

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 800, "height": 500},
                            device_scale_factor=2)
    page.goto(SVG.as_uri())
    page.wait_for_timeout(300)
    for i in range(N):
        t = i / FPS
        page.evaluate(
            "t => { const s = document.querySelector('svg');"
            "s.pauseAnimations(); s.setCurrentTime(t); }", t)
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        page.screenshot(path=str(FRAMES / f"frame_{i:03d}.png"))
        if i % 25 == 0:
            print(f"frame {i}/{N}", flush=True)
    browser.close()

ffexe = imageio_ffmpeg.get_ffmpeg_exe()
cmd = [ffexe, "-y", "-framerate", str(FPS), "-i", "frame_%03d.png",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
       "-preset", "slow", "-movflags", "+faststart", str(OUT)]
r = subprocess.run(cmd, cwd=str(FRAMES), capture_output=True, text=True)
print("ffmpeg rc:", r.returncode)
if r.returncode != 0:
    print(r.stderr[-2000:])
    sys.exit(1)
print("size:", OUT.stat().st_size, "bytes ->", OUT)
