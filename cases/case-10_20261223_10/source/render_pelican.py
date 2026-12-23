import os
import subprocess
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

SVG = r"./pelican-bicycle.svg"
OUT = r"./pelican-bicycle.mp4"
FRAMES = r".\pelican_frames"
FPS = 30
DUR = 5
W, H = 1600, 1000

os.makedirs(FRAMES, exist_ok=True)
url = "file:///" + SVG.replace("\\", "/")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
    page.goto(url)
    page.evaluate(
        """([w, h]) => {
            const s = document.documentElement;
            s.setAttribute('width', w); s.setAttribute('height', h);
            s.pauseAnimations();
        }""",
        [W, H],
    )
    for i in range(FPS * DUR):
        page.evaluate("t => document.documentElement.setCurrentTime(t)", i / FPS)
        page.screenshot(path=os.path.join(FRAMES, f"frame_{i:03d}.png"))
    browser.close()

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run(
    [
        ffmpeg, "-y", "-framerate", str(FPS),
        "-i", os.path.join(FRAMES, "frame_%03d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        "-movflags", "+faststart", OUT,
    ],
    check=True,
)
print("ok", OUT, os.path.getsize(OUT))
