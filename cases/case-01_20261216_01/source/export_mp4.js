const puppeteer = require('puppeteer');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const FFMPEG =
  'ffmpeg';
const FPS = 60;
const DURATION = 5;
const TOTAL = FPS * DURATION; // 300 帧 -> 时长恰好 5.000 s

(async () => {
  const svgPath = process.argv[2];
  const outPath = process.argv[3];
  const logPath = path.join(__dirname, 'ffmpeg_export.log');

  const ffArgs = [
    '-y',
    '-hide_banner',
    '-loglevel',
    'info',
    '-f',
    'image2pipe',
    '-framerate',
    String(FPS),
    '-c:v',
    'png',
    '-i',
    '-',
    '-an',
    '-vf',
    'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos,format=yuv420p',
    '-c:v',
    'libx264',
    '-preset',
    'slow',
    '-tune',
    'animation',
    '-crf',
    '16',
    '-x264-params',
    'colorprim=bt709:transfer=bt709:colormatrix=bt709',
    '-g',
    String(FPS),
    '-keyint_min',
    String(FPS),
    '-sc_threshold',
    '0',
    '-r',
    String(FPS),
    '-frames:v',
    String(TOTAL),
    '-color_range',
    'tv',
    '-colorspace',
    'bt709',
    '-color_primaries',
    'bt709',
    '-color_trc',
    'bt709',
    '-movflags',
    '+faststart',
    '-metadata',
    'title=Pelican Cycling - 5s Loop',
    outPath,
  ];

  const ff = spawn(FFMPEG, ffArgs, { stdio: ['pipe', 'ignore', 'pipe'] });
  let ffErr = '';
  ff.stderr.on('data', (d) => {
    ffErr += d.toString();
  });
  const ffDone = new Promise((resolve, reject) => {
    ff.on('error', reject);
    ff.on('close', (code) => {
      if (code === 0) resolve();
      else reject(new Error(`ffmpeg exited with ${code}\n${ffErr.slice(-3000)}`));
    });
  });
  ff.stdin.on('error', () => {});

  const browser = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: 'new',
    args: [
      '--no-sandbox',
      '--disable-gpu',
      '--hide-scrollbars',
      '--force-device-scale-factor=1',
      '--allow-file-access-from-files',
    ],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 960, height: 600, deviceScaleFactor: 1 });
  await page.goto('file:///' + svgPath.replace(/\\/g, '/'), { waitUntil: 'load' });
  await page.evaluate(() => document.documentElement.pauseAnimations());

  const started = Date.now();
  for (let i = 0; i < TOTAL; i++) {
    const t = i / FPS;
    await page.evaluate((time) => {
      document.documentElement.setCurrentTime(time);
    }, t);
    const png = await page.screenshot({
      type: 'png',
      clip: { x: 0, y: 0, width: 960, height: 600 },
      captureBeyondViewport: false,
    });
    if (!ff.stdin.write(png)) {
      await new Promise((r) => ff.stdin.once('drain', r));
    }
    if (i % 30 === 0 || i === TOTAL - 1) {
      const elapsed = ((Date.now() - started) / 1000).toFixed(1);
      console.log(`frame ${String(i + 1).padStart(3)}/${TOTAL}  t=${t.toFixed(3)}s  elapsed=${elapsed}s`);
    }
  }
  ff.stdin.end();
  await browser.close();
  await ffDone;
  fs.writeFileSync(logPath, ffErr, 'utf8');
  const size = fs.statSync(outPath).size;
  console.log(`done: ${outPath} (${(size / 1048576).toFixed(2)} MB, ${TOTAL} frames @ ${FPS} fps, ${((Date.now() - started) / 1000).toFixed(1)}s)`);
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
