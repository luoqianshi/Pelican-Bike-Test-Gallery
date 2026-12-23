import subprocess
import time
from pathlib import Path
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
WORK = Path(r".\pelican_svg_work")
SVG = Path(r"./pelican_bicycle.svg")
MP4 = Path(r"./pelican_bicycle.mp4")

FPS = 60
DURATION = 5
TOTAL = FPS * DURATION  # 300 frames, sampled at t = i/60 for i in 0..299 (no duplicate loop frame)
W, H = 960, 600
SCALE = 2  # 1920x1200 output

log_path = WORK / "ffmpeg_encode.log"
cmd = [
    FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
    "-f", "image2pipe", "-vcodec", "png", "-framerate", str(FPS), "-i", "-",
    "-an",
    "-c:v", "libx264", "-preset", "slow", "-crf", "18",
    "-pix_fmt", "yuv420p",
    "-r", str(FPS),
    "-video_track_timescale", "15360",
    "-movflags", "+faststart",
    str(MP4),
]

t0 = time.time()
with open(log_path, "wb") as logf:
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=logf, stderr=logf)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(
            viewport={"width": W, "height": H},
            device_scale_factor=SCALE,
        )
        page.goto(SVG.as_uri())
        page.wait_for_timeout(200)
        page.evaluate("document.querySelector('svg').pauseAnimations()")
        for i in range(TOTAL):
            t = i / FPS
            page.evaluate(
                """(t) => {
                    const svg = document.querySelector('svg');
                    svg.pauseAnimations();
                    svg.setCurrentTime(t);
                }""",
                t,
            )
            png = page.screenshot(type="png", animations="allow")
            proc.stdin.write(png)
            if (i + 1) % 60 == 0:
                print(f"Rendered {i + 1}/{TOTAL} frames ({time.time() - t0:.1f}s)", flush=True)
        browser.close()
    proc.stdin.close()
    ret = proc.wait(timeout=120)

if ret != 0:
    raise RuntimeError(f"ffmpeg failed ({ret}):\n{log_path.read_text(encoding='utf-8', errors='replace')}")

print(f"Saved {MP4} ({MP4.stat().st_size / 1024 / 1024:.2f} MB) in {time.time() - t0:.1f}s")

# Verify stream metadata & frame count
probe = subprocess.run(
    [FFMPEG, "-hide_banner", "-i", str(MP4), "-map", "0:v:0", "-f", "null", "-"],
    capture_output=True, text=True,
)
info_lines = [
    line for line in probe.stderr.splitlines()
    if "Duration" in line or "Stream #" in line or "frame=" in line
]
print("\n".join(info_lines))

# Decode frames around loop boundary & middle to verify seamlessness and content
frames_dir = WORK / "mp4_check"
frames_dir.mkdir(exist_ok=True)
subprocess.run(
    [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
     "-i", str(MP4), "-vsync", "0", str(frames_dir / "f_%03d.png")],
    check=True, capture_output=True,
)
from PIL import Image, ImageChops, ImageStat

def mad(a, b):
    ia = Image.open(a).convert("RGB")
    ib = Image.open(b).convert("RGB")
    return round(sum(ImageStat.Stat(ImageChops.difference(ia, ib)).mean) / 3, 4)

decoded = sorted(frames_dir.glob("f_*.png"))
print(f"Decoded frame files: {len(decoded)}")
print("MAD frame 0 vs 1       :", mad(decoded[0], decoded[1]))
print("MAD frame 298 vs 299   :", mad(decoded[-2], decoded[-1]))
print("MAD frame 299 vs 0(loop):", mad(decoded[-1], decoded[0]))
print("MAD frame 0 vs 299 (non-adjacent sanity):", mad(decoded[0], decoded[-2]))
