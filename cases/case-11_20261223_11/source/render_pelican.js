// 逐帧渲染 SVG 动画（暂停 SMIL 时间轴后按帧定位），输出 PNG 序列
// 用法: node render_pelican.js <svg路径> <输出目录> [fps=60]
const path = require('path');
const fs = require('fs');
const PW = 'playwright-core';
const { chromium } = require(PW);

const svg = process.argv[2];
const outDir = process.argv[3];
const fps = Number(process.argv[4] || 60);
const seconds = 5;
const W = 800, H = 520, SCALE = 2;

(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  let browser;
  try {
    browser = await chromium.launch({ headless: true });
  } catch (e) {
    browser = await chromium.launch({ headless: true, executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe' });
  }
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: SCALE });
  const page = await ctx.newPage();
  await page.goto('file:///' + svg.replace(/\\/g, '/'));
  await page.evaluate(() => document.documentElement.pauseAnimations());

  const total = fps * seconds;
  for (let i = 0; i < total; i++) {
    const t = i / fps;
    await page.evaluate(async (t) => {
      const r = document.documentElement;
      r.setCurrentTime(t);
      await new Promise((res) => requestAnimationFrame(() => requestAnimationFrame(res)));
    }, t);
    await page.screenshot({ path: path.join(outDir, `f${String(i).padStart(4, '0')}.png`) });
  }
  await browser.close();
  console.log('frames:', total, 'fps:', fps);
})().catch((e) => { console.error(e); process.exit(1); });
