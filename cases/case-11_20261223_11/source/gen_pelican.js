// 生成器：鹈鹕骑自行车 SVG（纯 SVG + SMIL，5 秒无缝循环）
// 用法: node gen_pelican.js <输出路径>
const fs = require('fs');
const out = process.argv[2];
if (!out) { console.error('usage: node gen_pelican.js <out.svg>'); process.exit(1); }

const f = (n) => String(Math.round(n * 100) / 100);

// ---------- 几何 ----------
const W = 800, H = 520;
const GROUND = 440;
const R = { x: 255, y: 350 };      // 后轮轴
const F = { x: 545, y: 350 };      // 前轮轴
const WR = 90;                     // 车轮外半径
const C = { x: 390, y: 358 };      // 中轴
const CR = 42;                     // 曲柄长
const RING = 24.3;                 // 牙盘半径
const COG = 11;                    // 飞轮半径
const L1 = 80, L2 = 80;            // 大腿 / 小腿
const ANK = { dx: -4, dy: -10 };   // 踝相对踏板轴
const N = 48;                      // 每圈关键帧段数

const T_CRANK = 2.5;               // 曲柄周期（5s 内 2 圈）
const T_WHEEL = 1.25;              // 车轮周期（5s 内 4 圈，传动比 2:1）
const WHEEL_SPEED = (2 * Math.PI * WR) / T_WHEEL; // px/s

function ik(Hp, ax, ay) {
  const dx = ax - Hp.x, dy = ay - Hp.y;
  const d = Math.hypot(dx, dy);
  const a = Math.acos(Math.min(1, Math.max(-1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))));
  const base = Math.atan2(dy, dx);
  const k1 = { x: Hp.x + L1 * Math.cos(base - a), y: Hp.y + L1 * Math.sin(base - a) };
  const k2 = { x: Hp.x + L1 * Math.cos(base + a), y: Hp.y + L1 * Math.sin(base + a) };
  return k1.x > k2.x ? k1 : k2; // 膝盖朝车头方向
}

function legValues(Hp, phaseDeg) {
  const vals = [];
  for (let i = 0; i <= N; i++) {
    const th = ((i / N) * 2 * Math.PI) + (phaseDeg * Math.PI) / 180;
    const ax = C.x + CR * Math.cos(th) + ANK.dx;
    const ay = C.y + CR * Math.sin(th) + ANK.dy;
    const k = ik(Hp, ax, ay);
    vals.push(`M${f(Hp.x)} ${f(Hp.y)}L${f(k.x)} ${f(k.y)}L${f(ax)} ${f(ay)}`);
  }
  vals[N] = vals[0];
  return vals.join(';');
}

function spokes(n, r0, r1) {
  let s = '';
  for (let i = 0; i < n; i++) {
    const a = (i / n) * 2 * Math.PI;
    s += `<line x1="${f(r0 * Math.cos(a))}" y1="${f(r0 * Math.sin(a))}" x2="${f(r1 * Math.cos(a))}" y2="${f(r1 * Math.sin(a))}"/>`;
  }
  return s;
}

function wheel(p) {
  const tireR = WR - 4;
  const tread = (2 * Math.PI * tireR) / 24;
  return `
  <g transform="translate(${p.x} ${p.y})">
    <circle r="${tireR}" fill="none" stroke="#1F2937" stroke-width="8"/>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="${T_WHEEL}s" repeatCount="indefinite"/>
      <circle r="${tireR}" fill="none" stroke="#4B5563" stroke-width="8" stroke-dasharray="6 ${f(tread - 6)}"/>
      <circle r="${WR - 11}" fill="none" stroke="#9CA3AF" stroke-width="3"/>
      <g stroke="#9CA3AF" stroke-width="1.6" stroke-linecap="round">${spokes(10, 7, WR - 12)}</g>
      <rect x="-11" y="-${WR - 24}" width="22" height="7" rx="3.5" fill="#F59E0B"/>
    </g>
    <circle r="8" fill="#6B7280" stroke="#1F2937" stroke-width="2"/>
  </g>`;
}

function crankSet(phase, far) {
  const arm = far ? '#4B5563' : '#374151';
  const foot = far ? '#D97706' : '#F59E0B';
  const pedal = far ? '#374151' : '#1F2937';
  const to = phase + 360;
  const ring = far ? '' : `
      <circle r="${RING}" fill="#E5E7EB" fill-opacity="0.55" stroke="#4B5563" stroke-width="3"/>
      <circle r="${RING}" fill="none" stroke="#374151" stroke-width="4" stroke-dasharray="3.8 ${f((2 * Math.PI * RING) / 20 - 3.8)}"/>
      <g stroke="#4B5563" stroke-width="2.4" stroke-linecap="round">${spokes(5, 0, RING - 2)}</g>`;
  return `
  <g transform="translate(${C.x} ${C.y})">
    <g>
      <animateTransform attributeName="transform" type="rotate" from="${phase}" to="${to}" dur="${T_CRANK}s" repeatCount="indefinite"/>${ring}
      <line x1="0" y1="0" x2="${CR}" y2="0" stroke="${arm}" stroke-width="7" stroke-linecap="round"/>
      <circle r="6" fill="${arm}"/>
      <g transform="translate(${CR} 0)">
        <g>
          <animateTransform attributeName="transform" type="rotate" from="0" to="-360" dur="${T_CRANK}s" repeatCount="indefinite"/>
          <rect x="-16" y="1" width="32" height="6" rx="2" fill="${pedal}"/>
          <path d="M-9 -14 L-1 -6 L27 -5 L27 -1 L-11 -1 L-13 -9 Z" fill="${foot}" stroke="#1F2937" stroke-width="2" stroke-linejoin="round"/>
        </g>
      </g>
    </g>
  </g>`;
}

const HIP_N = { x: 362, y: 240 };
const HIP_F = { x: 356, y: 240 };

const dashGap = WHEEL_SPEED * 0.5 - 56; // 地面虚线：0.5s 一个间距
const cloudGap = 800; // 云的重复间距（两朵不同的云为一组）
const pebbleGap = WHEEL_SPEED * 1; // 1s

function pebbles() {
  let s = '';
  for (let i = 0; i < 4; i++) {
    const x = 60 + i * pebbleGap;
    s += `
      <ellipse cx="${f(x)}" cy="462" rx="7" ry="3" fill="#D1D5DB"/>
      <ellipse cx="${f(x + 150)}" cy="500" rx="10" ry="4" fill="#D1D5DB"/>
      <path d="M${f(x + 250)} 512 q-3 -8 -8 -13 M${f(x + 250)} 512 q0 -9 1 -18 M${f(x + 250)} 512 q3 -8 9 -12" stroke="#10B981" stroke-width="2.5" stroke-linecap="round" fill="none"/>`;
  }
  return s;
}

function clouds() {
  const base = (x, y, s) => `
      <g transform="translate(${x} ${y}) scale(${s})" fill="#FFFFFF">
        <ellipse cx="0" cy="0" rx="46" ry="15"/>
        <circle cx="-16" cy="-10" r="15"/>
        <circle cx="8" cy="-16" r="20"/>
        <circle cx="30" cy="-6" r="12"/>
      </g>`;
  let s = '';
  for (let i = 0; i < 4; i++) {
    const x = 120 + i * (cloudGap / 2);
    s += base(x, 78 + (i % 2) * 46, 1 - (i % 2) * 0.25);
  }
  return s;
}

function waves() {
  let s = '';
  for (let i = 0; i < 6; i++) {
    const x = 20 + i * 240;
    s += `<path d="M${x} 352 q12 -6 24 0 t24 0" /><path d="M${x + 110} 376 q14 -7 28 0 t28 0" /><path d="M${x + 40} 392 q10 -5 20 0 t20 0"/>`;
  }
  return s;
}

const chainLen = 200; // pathLength
const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-labelledby="t d">
  <title id="t">鹈鹕骑自行车</title>
  <desc id="d">一只侧身的鹈鹕骑着自行车，双脚交替踩踏，车轮同步转动。5 秒无缝循环，固定镜头。</desc>
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#E0F2FE"/>
      <stop offset="1" stop-color="#F8FAFC"/>
    </linearGradient>
    <clipPath id="frame"><rect width="${W}" height="${H}"/></clipPath>
  </defs>

  <g clip-path="url(#frame)">
    <!-- 背景：天空 / 太阳 / 云 / 海 / 地面 -->
    <rect width="${W}" height="336" fill="url(#sky)"/>
    <circle cx="668" cy="84" r="50" fill="#FEF3C7"/>
    <circle cx="668" cy="84" r="34" fill="#FDE68A"/>
    <g>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-${cloudGap} 0" dur="5s" repeatCount="indefinite"/>${clouds()}
    </g>
    <rect y="336" width="${W}" height="72" fill="#BAE6FD"/>
    <g fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" opacity="0.85">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-240 0" dur="5s" repeatCount="indefinite"/>${waves()}
    </g>
    <rect y="404" width="${W}" height="26" fill="#FDF3D7"/>
    <rect y="426" width="${W}" height="94" fill="#EDF1F5"/>
    <line x1="0" y1="426" x2="${W}" y2="426" stroke="#D1D5DB" stroke-width="2"/>
    <line x1="0" y1="484" x2="${W + 400}" y2="484" stroke="#FFFFFF" stroke-width="5" stroke-dasharray="56 ${f(dashGap)}">
      <animate attributeName="stroke-dashoffset" from="0" to="${f(WHEEL_SPEED * 0.5)}" dur="0.5s" repeatCount="indefinite"/>
    </line>
    <g>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-${f(pebbleGap)} 0" dur="1s" repeatCount="indefinite"/>${pebbles()}
    </g>
    <ellipse cx="400" cy="${GROUND + 4}" rx="196" ry="9" fill="#1F2937" opacity="0.1"/>

    <!-- 远侧：腿 / 曲柄 / 踏板 / 握把的翅膀 -->
    <path d="${legValues(HIP_F, 180).split(';')[0]}" fill="none" stroke="#D97706" stroke-width="8" stroke-linecap="round" stroke-linejoin="round">
      <animate attributeName="d" dur="${T_CRANK}s" repeatCount="indefinite" values="${legValues(HIP_F, 180)}"/>
    </path>
    ${crankSet(180, true)}
    <g stroke="#1F2937" stroke-width="3" stroke-linejoin="round">
      <path d="M396 184 C424 178 458 196 492 208 L494 222 C458 216 424 212 398 208 Z" fill="#C3CEDD"/>
      <path d="M486 204 C496 202 506 207 506 215 C506 223 496 226 486 223 Z" fill="#C3CEDD"/>
    </g>

    <!-- 车轮 -->
    ${wheel(R)}
    ${wheel(F)}

    <!-- 车架 -->
    <g fill="none" stroke="#10B981" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">
      <path d="M${R.x} ${R.y} L${C.x} ${C.y} L350 264 L${R.x} ${R.y}"/>
      <path d="M352 268 L514 248"/>
      <path d="M${C.x} ${C.y} L519 274"/>
      <path d="M519 274 Q530 318 ${F.x} ${F.y}"/>
    </g>
    <line x1="511" y1="238" x2="521" y2="277" stroke="#059669" stroke-width="10" stroke-linecap="round"/>
    <line x1="350" y1="264" x2="347" y2="252" stroke="#6B7280" stroke-width="5" stroke-linecap="round"/>
    <path d="M314 246 h56 a7 7 0 0 1 0 14 h-44 l-12 -7 Z" fill="#374151"/>
    <path d="M511 238 L506 218 L488 214" fill="none" stroke="#374151" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>

    <!-- 传动：飞轮 / 链条 -->
    <circle cx="${R.x}" cy="${R.y}" r="${COG}" fill="#6B7280" stroke="#374151" stroke-width="2"/>
    <path d="M${R.x} ${R.y - COG} L${C.x} ${f(C.y - RING)} A${RING} ${RING} 0 0 1 ${C.x} ${f(C.y + RING)} L${R.x} ${R.y + COG} A${COG} ${COG} 0 0 1 ${R.x} ${R.y - COG} Z"
          pathLength="${chainLen}" fill="none" stroke="#374151" stroke-width="3" stroke-dasharray="6 4">
      <animate attributeName="stroke-dashoffset" from="0" to="-10" dur="0.3125s" repeatCount="indefinite"/>
    </path>

    <!-- 近侧：腿 / 曲柄 / 踏板 -->
    <path d="${legValues(HIP_N, 0).split(';')[0]}" fill="none" stroke="#F59E0B" stroke-width="8" stroke-linecap="round" stroke-linejoin="round">
      <animate attributeName="d" dur="${T_CRANK}s" repeatCount="indefinite" values="${legValues(HIP_N, 0)}"/>
    </path>
    ${crankSet(0, false)}

    <!-- 鹈鹕 -->
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 0; 0 -3; 0 0" keyTimes="0; 0.5; 1" calcMode="spline" keySplines="0.4 0 0.6 1; 0.4 0 0.6 1" dur="${T_WHEEL}s" repeatCount="indefinite"/>
      <!-- 尾羽 -->
      <path d="M284 194 C268 190 252 190 238 194 C246 202 256 210 268 214 Z" fill="#FFFFFF" stroke="#1F2937" stroke-width="3" stroke-linejoin="round"/>
      <!-- 身体 + 脖子 + 头 -->
      <path d="M258 206 C280 168 338 146 392 160 C404 163 412 152 418 136 C424 118 432 94 452 88 C468 83 482 91 486 105 L487 120 C484 130 474 136 464 138 C450 142 440 160 438 180 C436 206 428 228 406 240 C380 254 326 258 294 242 C274 232 264 220 258 206 Z"
            fill="#FFFFFF" stroke="#1F2937" stroke-width="3" stroke-linejoin="round"/>
      <!-- 冠羽 -->
      <path d="M446 90 C438 84 428 84 422 88 C426 90 428 92 429 95 C424 95 419 97 417 100 C426 102 434 100 442 96 Z" fill="#FFFFFF" stroke="#1F2937" stroke-width="3" stroke-linejoin="round"/>
      <!-- 喉囊 -->
      <path d="M483 121 C520 124 566 146 606 166 C572 186 520 196 488 166 C482 154 480 136 483 121 Z" fill="#FCD34D" stroke="#1F2937" stroke-width="3" stroke-linejoin="round">
        <animate attributeName="d" dur="${T_WHEEL}s" repeatCount="indefinite" calcMode="spline" keyTimes="0; 0.5; 1" keySplines="0.4 0 0.6 1; 0.4 0 0.6 1"
                 values="M483 121 C520 124 566 146 606 166 C572 186 520 196 488 166 C482 154 480 136 483 121 Z;M483 121 C520 124 566 146 606 166 C570 194 518 204 486 170 C481 156 480 137 483 121 Z;M483 121 C520 124 566 146 606 166 C572 186 520 196 488 166 C482 154 480 136 483 121 Z"/>
      </path>
      <!-- 上喙 -->
      <path d="M481 100 C520 102 572 126 610 156 C613 160 611 166 606 166 C566 146 520 124 483 121 Z" fill="#F59E0B" stroke="#1F2937" stroke-width="3" stroke-linejoin="round"/>
      <!-- 眼睛 -->
      <ellipse cx="467" cy="106" rx="9" ry="7.5" fill="#FDE68A"/>
      <ellipse cx="467" cy="106" rx="4.4" ry="4.4" fill="#111827">
        <animate attributeName="ry" dur="5s" repeatCount="indefinite" keyTimes="0; 0.46; 0.48; 0.5; 1" values="4.4; 4.4; 0.5; 4.4; 4.4"/>
      </ellipse>
      <circle cx="468.6" cy="104.4" r="1.4" fill="#FFFFFF"/>
      <!-- 近侧翅膀（收拢） -->
      <path d="M396 188 C368 172 322 178 298 200 C290 208 282 220 274 230 C302 238 352 234 384 214 C396 206 402 196 396 188 Z" fill="#F1F5F9" stroke="#1F2937" stroke-width="3" stroke-linejoin="round"/>
      <path d="M388 198 C360 192 322 202 292 224 M378 210 C354 208 324 216 302 230" fill="none" stroke="#1F2937" stroke-width="2" stroke-linecap="round" opacity="0.55"/>
    </g>
  </g>
</svg>
`;

fs.writeFileSync(out, svg, 'utf8');
console.log('written', out, svg.length, 'bytes');
