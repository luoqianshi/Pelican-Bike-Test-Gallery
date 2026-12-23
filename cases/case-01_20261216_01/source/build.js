const fs = require('fs');

const OUT =
  process.argv[2] ||
  './pelican-cycling.svg';

// ---------------------------------------------------------------------------
// 基础常量
// ---------------------------------------------------------------------------
const TAU = Math.PI * 2;
const TILE = 480;
const WHEEL_REVS = 4; // 5 秒内车轮转 4 圈
const CRANK_REVS = 2; // 5 秒内曲柄转 2 圈（齿比 2:1）
const WHEEL_R = (WHEEL_REVS * TILE) / (WHEEL_REVS * TAU); // 76.3944，地景滚动距离与轮速严格对应
const REAR = { x: 328, y: 440 };
const FRONT = { x: 654, y: 440 };
const BB = { x: 482, y: 436 };
const CRANK_R = 34;
const ANKLE_LOCAL = { x: -8, y: -18 };
const FOOT_TILT = 6;
const THIGH_LEN = 88;
const SHIN_LEN = 94;
const HIP_NEAR = { x: 452, y: 297 };
const HIP_FAR = { x: 446, y: 294 };
const NSAMP = 80; // 每 5 秒 80 段（每圈 40 段）

const fmt = (v, d = 2) => {
  if (!Number.isFinite(v)) throw new Error('bad number: ' + v);
  let s = v.toFixed(d);
  if (s.includes('.')) s = s.replace(/0+$/, '').replace(/\.$/, '');
  if (s === '-0') s = '0';
  return s;
};

const keyTimes = () => {
  const a = [];
  for (let i = 0; i <= NSAMP; i++) a.push(fmt(i / NSAMP, 4));
  return a.join(';');
};
const KT = keyTimes();

// ---------------------------------------------------------------------------
// 踩踏 IK
// ---------------------------------------------------------------------------
function solveLeg(H, A, L1, L2) {
  const dx = A.x - H.x;
  const dy = A.y - H.y;
  let d = Math.hypot(dx, dy);
  const maxD = L1 + L2 - 0.1;
  if (d > maxD) d = maxD;
  const ux = dx / d;
  const uy = dy / d;
  const a = (L1 * L1 - L2 * L2 + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
  const bx = H.x + a * ux;
  const by = H.y + a * uy;
  const kA = { x: bx + h * uy, y: by - h * ux };
  const kB = { x: bx - h * uy, y: by + h * ux };
  return kA.x >= kB.x ? kA : kB; // 膝盖朝前（画面右侧）
}

function makeLegData(hip, phase) {
  const thigh = [];
  const shin = [];
  const trans = [];
  const rots = [];
  let minD = Infinity;
  let maxD = 0;
  for (let i = 0; i <= NSAMP; i++) {
    const t = i / NSAMP;
    const th = TAU * CRANK_REVS * t + phase;
    const thDeg = (th * 180) / Math.PI;
    const P = {
      x: BB.x + CRANK_R * Math.cos(th),
      y: BB.y + CRANK_R * Math.sin(th),
    };
    const phiDeg = FOOT_TILT * Math.sin(((thDeg - 30) * Math.PI) / 180);
    const phi = (phiDeg * Math.PI) / 180;
    const A = {
      x: P.x + ANKLE_LOCAL.x * Math.cos(phi) - ANKLE_LOCAL.y * Math.sin(phi),
      y: P.y + ANKLE_LOCAL.x * Math.sin(phi) + ANKLE_LOCAL.y * Math.cos(phi),
    };
    const dist = Math.hypot(A.x - hip.x, A.y - hip.y);
    minD = Math.min(minD, dist);
    maxD = Math.max(maxD, dist);
    const K = solveLeg(hip, A, THIGH_LEN, SHIN_LEN);
    thigh.push(`M${fmt(hip.x)},${fmt(hip.y)} L${fmt(K.x)},${fmt(K.y)}`);
    shin.push(`M${fmt(K.x)},${fmt(K.y)} L${fmt(A.x)},${fmt(A.y)}`);
    trans.push(`${fmt(P.x)},${fmt(P.y)}`);
    rots.push(fmt(phiDeg, 1));
  }
  return { thigh, shin, trans, rots, minD, maxD };
}

const legNear = makeLegData(HIP_NEAR, 0);
const legFar = makeLegData(HIP_FAR, Math.PI);
console.log(
  'near leg reach:',
  legNear.minD.toFixed(1),
  '..',
  legNear.maxD.toFixed(1),
  ' limits:',
  Math.abs(THIGH_LEN - SHIN_LEN),
  '..',
  THIGH_LEN + SHIN_LEN
);
console.log(
  'far leg reach:',
  legFar.minD.toFixed(1),
  '..',
  legFar.maxD.toFixed(1)
);

const animD = (vals) =>
  `<animate attributeName="d" dur="5s" repeatCount="indefinite" calcMode="linear" keyTimes="${KT}" values="${vals.join(
    ';'
  )}"/>`;

function legHTML(id, data, c) {
  return `<g id="${id}" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path d="${data.thigh[0]}" stroke="#20363A" stroke-width="${fmt(
    c.thighW + 7.4,
    1
  )}">${animD(data.thigh)}</path>
      <path d="${data.thigh[0]}" stroke="${c.thigh}" stroke-width="${fmt(
    c.thighW,
    1
  )}">${animD(data.thigh)}</path>
      <path d="${data.shin[0]}" stroke="#20363A" stroke-width="${fmt(
    c.shinW + 6.6,
    1
  )}">${animD(data.shin)}</path>
      <path d="${data.shin[0]}" stroke="${c.shin}" stroke-width="${fmt(
    c.shinW,
    1
  )}">${animD(data.shin)}</path>
    </g>`;
}

const FOOT_PATH =
  'M -16,-16 C -18,-24 -8,-29 0,-26 C 18,-23 34,-18 44,-9 C 47,-7 46,-3 43,-3 C 44,0 41,3 38,2 C 36,5 31,6 28,4 L 4,-4 C -8,-6 -18,-8 -16,-16 Z';
const WEB1 = 'M 2,-22 C 16,-16 28,-10.5 40,-7';
const WEB2 = 'M 0,-15 C 12,-9 22,-4 32,0';

function pedalFootHTML(kind, data, palette) {
  const near = kind === 'near';
  return `<g id="${kind}PedalMove">
      <animateTransform attributeName="transform" type="translate" dur="5s" repeatCount="indefinite" calcMode="linear" keyTimes="${KT}" values="${data.trans.join(
    ';'
  )}"/>
      <g id="${kind}FootTilt">
        <animateTransform attributeName="transform" type="rotate" dur="5s" repeatCount="indefinite" calcMode="linear" keyTimes="${KT}" values="${data.rots.join(
    ';'
  )}"/>
        <rect x="-17" y="-5" width="34" height="7" rx="3.5" fill="${
          palette.pedal
        }"/>
        <rect x="-10" y="-3.1" width="20" height="1.8" rx="0.9" fill="#EADCC3" opacity="${
          near ? '0.85' : '0.45'
        }"/>
        <path d="${FOOT_PATH}" fill="${
    palette.foot
  }" stroke="#20363A" stroke-width="3.8" stroke-linejoin="round"/>
        <path d="${WEB1}" fill="none" stroke="${
          palette.web
        }" stroke-width="2.2" stroke-linecap="round" opacity="0.72"/>
        <path d="${WEB2}" fill="none" stroke="${
          palette.web
        }" stroke-width="2.2" stroke-linecap="round" opacity="0.72"/>
      </g>
    </g>`;
}

// ---------------------------------------------------------------------------
// 车轮
// ---------------------------------------------------------------------------
const tireR = WHEEL_R - 7.2;
const spokeLines = [];
for (let i = 0; i < 12; i++) {
  const a = ((i * 30 + 15) * Math.PI) / 180;
  const x1 = 10.5 * Math.cos(a);
  const y1 = 10.5 * Math.sin(a);
  const x2 = 58.6 * Math.cos(a);
  const y2 = 58.6 * Math.sin(a);
  spokeLines.push(
    `<path d="M${fmt(x1, 1)} ${fmt(y1, 1)} L${fmt(x2, 1)} ${fmt(y2, 1)}"/>`
  );
}

const wheelArt = `<g id="wheelArt">
      <circle r="${fmt(tireR, 3)}" fill="none" stroke="#20363A" stroke-width="14.4"/>
      <circle r="${fmt(tireR + 1.4, 3)}" fill="none" stroke="#EADCC3" stroke-width="2.1" opacity="0.9"/>
      <g fill="none" stroke="#F3E7D2" stroke-width="2.1" stroke-linecap="round" opacity="0.9">
        ${spokeLines.join('\n        ')}
      </g>
      <circle r="60.4" fill="none" stroke="#F4E8D2" stroke-width="4.4"/>
      <circle r="57.7" fill="none" stroke="#20363A" stroke-width="1.3" opacity="0.5"/>
      <g transform="rotate(28)">
        <rect x="46.5" y="-2.8" width="10.5" height="5.6" rx="2.8" fill="#F4B34B"/>
      </g>
      <g transform="rotate(208)">
        <rect x="55.5" y="-2" width="8" height="4" rx="2" fill="#20363A" opacity="0.8"/>
      </g>
    </g>`;

function wheelHTML(center, rear) {
  const hub = rear
    ? `<circle r="14.6" fill="#2E5355" stroke="#20363A" stroke-width="3.2"/>
        <circle r="14.6" fill="none" stroke="#E9D7B8" stroke-width="2" stroke-dasharray="3 4" opacity="0.9"/>
        <circle r="8.4" fill="#1F6664" stroke="#20363A" stroke-width="3"/>
        <circle r="2.6" fill="#F4E8D2"/>`
    : `<circle r="9.6" fill="#1F6664" stroke="#20363A" stroke-width="3.2"/>
        <circle r="2.8" fill="#F4E8D2"/>`;
  return `<g transform="translate(${center.x} ${center.y})">
      <g id="${rear ? 'rearWheelSpin' : 'frontWheelSpin'}">
        <animateTransform attributeName="transform" type="rotate" from="0" to="${
          WHEEL_REVS * 360
        }" dur="5s" repeatCount="indefinite" calcMode="linear"/>
        <use xlink:href="#wheelArt"/>
        ${hub}
      </g>
    </g>`;
}

// ---------------------------------------------------------------------------
// 背景平铺
// ---------------------------------------------------------------------------
const tileUses = (id, copies) => {
  const a = [];
  for (let i = 0; i < copies; i++) {
    a.push(`<use xlink:href="#${id}" x="${i * TILE}"/>`);
  }
  return a.join('\n      ');
};

const scrollLayer = (id, copies, shift, layerId) => `<g id="${layerId}">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-${shift} 0" dur="5s" repeatCount="indefinite" calcMode="linear"/>
      ${tileUses(id, copies)}
    </g>`;

// 云：480 宽 tile，每 5 秒左移 480
const cloudTile = `<g id="cloudTile">
      <path d="M 58,118 C 42,118 34,104 46,95 C 44,80 60,72 74,80 C 82,62 110,60 122,78 C 136,70 158,78 158,94 C 174,96 178,116 160,118 Z" fill="#FFF9EE" opacity="0.88"/>
      <path d="M 316,198 C 302,198 296,186 306,178 C 306,166 320,160 332,166 C 340,152 364,152 374,166 C 388,160 406,168 404,180 C 418,182 420,196 406,198 Z" fill="#FFF9EE" opacity="0.7"/>
      <path d="M 228,62 C 220,62 216,54 222,48 C 224,40 234,38 240,44 C 248,34 266,38 268,48 C 278,50 278,62 266,62 Z" fill="#FFF9EE" opacity="0.55"/>
    </g>`;

// 远山：480 宽 tile，每 5 秒左移 480
const hillTile = `<g id="hillTile">
      <path d="M 0,360 C 56,360 78,302 156,302 C 226,302 242,336 290,336 C 332,336 352,312 406,312 C 450,312 468,346 480,360 L 480,392 L 0,392 Z" fill="#7CB0A8"/>
      <path d="M 96,360 C 108,332 130,314 156,304 C 142,318 132,338 128,360 Z" fill="#99C4BA" opacity="0.55"/>
      <path d="M 366,360 C 376,338 390,324 408,314 C 400,330 398,346 398,360 Z" fill="#99C4BA" opacity="0.45"/>
    </g>`;

// 海浪：480 宽 tile，每 5 秒左移 960
const waveTile = `<g id="waveTile" fill="none" stroke-linecap="round">
      <path d="M 24,378 h 28" stroke="#D8F0E8" stroke-width="3" opacity="0.8"/>
      <path d="M 88,398 h 18" stroke="#4F9A94" stroke-width="3" opacity="0.6"/>
      <path d="M 142,372 h 22" stroke="#D8F0E8" stroke-width="3" opacity="0.65"/>
      <path d="M 196,408 c 8,-6 16,-6 24,0 c 8,6 16,6 24,0" stroke="#D8F0E8" stroke-width="3" opacity="0.8"/>
      <path d="M 278,382 h 30" stroke="#D8F0E8" stroke-width="3" opacity="0.7"/>
      <path d="M 340,420 h 20" stroke="#4F9A94" stroke-width="3" opacity="0.55"/>
      <path d="M 396,392 c 7,-5 14,-5 21,0 c 7,5 14,5 21,0" stroke="#D8F0E8" stroke-width="3" opacity="0.7"/>
      <path d="M 448,372 h 16" stroke="#D8F0E8" stroke-width="3" opacity="0.55"/>
      <path d="M 40,424 h 14" stroke="#4F9A94" stroke-width="2.6" opacity="0.45"/>
    </g>`;

// 沙丘：480 宽 tile，每 5 秒左移 1440
const duneTile = `<g id="duneTile">
      <path d="M 0,448 C 64,448 84,410 162,410 C 236,410 252,448 304,448 C 350,448 368,420 430,420 C 462,420 472,444 480,448 L 480,545 L 0,545 Z" fill="url(#duneGrad)"/>
      <path d="M 0,470 C 80,470 110,452 190,458 C 270,464 300,486 372,478 C 430,472 460,470 480,470 L 480,545 L 0,545 Z" fill="#D9AE77" opacity="0.42"/>
      <g fill="none" stroke="#5E8E7E" stroke-width="3" stroke-linecap="round">
        <path d="M 40,446 C 38,436 32,428 26,423"/>
        <path d="M 40,446 C 41,434 42,426 46,419"/>
        <path d="M 40,446 C 45,438 50,432 56,428"/>
        <path d="M 288,450 C 286,440 281,432 274,427"/>
        <path d="M 288,450 C 288,439 290,431 295,424"/>
        <path d="M 288,450 C 293,442 298,436 304,432"/>
        <path d="M 456,428 C 454,420 449,414 444,410"/>
        <path d="M 456,428 C 457,418 459,412 463,406"/>
      </g>
      <g fill="none" stroke="#CFA46E" stroke-width="2.4" stroke-linecap="round" opacity="0.7">
        <path d="M 110,438 c 8,-4 15,-4 23,0"/>
        <path d="M 204,436 c 7,-3 13,-3 19,0"/>
        <path d="M 340,452 c 8,-4 15,-4 22,0"/>
        <path d="M 420,446 c 6,-3 12,-3 18,0"/>
      </g>
    </g>`;

// 木栈道纹理：480 宽 tile，每 5 秒左移 1920（与轮速严格一致）
const plankTile = `<g id="plankTile">
      <g stroke="#7C4F36" stroke-width="2.4" opacity="0.38" fill="none">
        <path d="M 30,518 L 42,600"/>
        <path d="M 126,518 L 138,600"/>
        <path d="M 222,518 L 234,600"/>
        <path d="M 318,518 L 330,600"/>
        <path d="M 414,518 L 426,600"/>
      </g>
      <g fill="none" stroke="#86563B" stroke-width="2" stroke-linecap="round" opacity="0.35">
        <path d="M 64,556 c 12,-7 24,-7 36,0"/>
        <path d="M 244,584 c 10,-6 22,-6 32,0"/>
        <path d="M 354,542 c 11,-6 22,-6 33,0"/>
      </g>
      <g fill="#F5DFC0">
        <rect x="76" y="574" width="38" height="5" rx="2.5" opacity="0.55"/>
        <rect x="300" y="574" width="24" height="5" rx="2.5" opacity="0.4"/>
        <circle cx="190" cy="546" r="3" opacity="0.5"/>
        <circle cx="446" cy="590" r="3" opacity="0.4"/>
      </g>
    </g>`;

// ---------------------------------------------------------------------------
// Pelican + bike
// ---------------------------------------------------------------------------
const farPalette = {
  pedal: '#1B2F33',
  foot: '#D98648',
  web: '#B05F31',
};
const nearPalette = {
  pedal: '#20363A',
  foot: '#F39A47',
  web: '#C9622B',
};

const chainringArms = [18, 90, 162, 234, 306]
  .map((deg) => {
    const a = (deg * Math.PI) / 180;
    return `M ${fmt(6.5 * Math.cos(a), 2)},${fmt(6.5 * Math.sin(a), 2)} L ${fmt(
      19.5 * Math.cos(a),
      2
    )},${fmt(19.5 * Math.sin(a), 2)}`;
  })
  .join(' ');

const farCrank = `<g transform="translate(${BB.x} ${BB.y})">
      <g id="farCrankSpin">
        <animateTransform attributeName="transform" type="rotate" from="0" to="${
          CRANK_REVS * 360
        }" dur="5s" repeatCount="indefinite" calcMode="linear"/>
        <path d="M 0,0 L -${CRANK_R},0" fill="none" stroke="#20363A" stroke-width="11.5" stroke-linecap="round"/>
        <path d="M 0,0 L -${CRANK_R},0" fill="none" stroke="#B9C4BD" stroke-width="5.4" stroke-linecap="round"/>
      </g>
    </g>`;

const nearDrive = `<g transform="translate(${BB.x} ${BB.y})">
      <g id="chainringSpin">
        <animateTransform attributeName="transform" type="rotate" from="0" to="${
          CRANK_REVS * 360
        }" dur="5s" repeatCount="indefinite" calcMode="linear"/>
        <circle r="28.5" fill="none" stroke="#20363A" stroke-width="7.5"/>
        <circle r="28.5" fill="none" stroke="#ECDCC0" stroke-width="3.2" stroke-dasharray="3.1 3.6"/>
        <circle r="20.5" fill="#2E5355" stroke="#20363A" stroke-width="3"/>
        <path d="${chainringArms}" fill="none" stroke="#ECDCC0" stroke-width="3.6" stroke-linecap="round" opacity="0.9"/>
      </g>
      <g id="nearCrankSpin">
        <animateTransform attributeName="transform" type="rotate" from="0" to="${
          CRANK_REVS * 360
        }" dur="5s" repeatCount="indefinite" calcMode="linear"/>
        <path d="M 0,0 L ${CRANK_R},0" fill="none" stroke="#20363A" stroke-width="11.5" stroke-linecap="round"/>
        <path d="M 0,0 L ${CRANK_R},0" fill="none" stroke="#EADCC3" stroke-width="5.6" stroke-linecap="round"/>
      </g>
      <circle r="6.8" fill="#20363A"/>
      <circle r="2.7" fill="#EADCC3"/>
    </g>`;

const frame = `<g id="bikeFrame">
      <!-- 后三角与主车架描边 -->
      <g fill="none" stroke-linecap="round" stroke-linejoin="round">
        <path d="M 442,318 L 328,440" stroke="#20363A" stroke-width="12"/>
        <path d="M 482,436 L 328,440" stroke="#20363A" stroke-width="12.5"/>
        <path d="M 442,318 L 482,436" stroke="#20363A" stroke-width="14"/>
        <path d="M 442,318 L 610,322" stroke="#20363A" stroke-width="14"/>
        <path d="M 622,354 L 482,436" stroke="#20363A" stroke-width="14"/>
        <path d="M 622,354 C 632,382 644,412 654,440" stroke="#20363A" stroke-width="13.5"/>
        <path d="M 610,322 L 622,354" stroke="#20363A" stroke-width="17"/>
        <!-- 座管 -->
        <path d="M 442,318 L 433,297" stroke="#20363A" stroke-width="11"/>
        <!-- 把立与车把 -->
        <path d="M 612,325 L 616,295" stroke="#20363A" stroke-width="11"/>
        <path d="M 616,295 C 618,284 610,278 596,280" stroke="#20363A" stroke-width="10"/>
        <path d="M 603,279.5 L 585,283.5" stroke="#20363A" stroke-width="14"/>
      </g>
      <!-- 车架颜色 -->
      <g fill="none" stroke-linecap="round" stroke-linejoin="round">
        <path d="M 442,318 L 328,440" stroke="#1F6664" stroke-width="6.2"/>
        <path d="M 482,436 L 328,440" stroke="#1F6664" stroke-width="6.8"/>
        <path d="M 442,318 L 482,436" stroke="#1F6664" stroke-width="8.2"/>
        <path d="M 442,318 L 610,322" stroke="#1F6664" stroke-width="8.2"/>
        <path d="M 622,354 L 482,436" stroke="#1F6664" stroke-width="8.2"/>
        <path d="M 622,354 C 632,382 644,412 654,440" stroke="#1F6664" stroke-width="7.2"/>
        <path d="M 610,322 L 622,354" stroke="#1F6664" stroke-width="10.8"/>
        <path d="M 442,318 L 433,297" stroke="#D8DFD9" stroke-width="5.4"/>
        <path d="M 612,325 L 616,295" stroke="#D8DFD9" stroke-width="5.4"/>
        <path d="M 616,295 C 618,284 610,278 596,280" stroke="#D8DFD9" stroke-width="5"/>
        <path d="M 603,279.5 L 585,283.5" stroke="#8C4B34" stroke-width="7.6"/>
      </g>
      <!-- 高光 -->
      <g fill="none" stroke-linecap="round">
        <path d="M 464,317.2 L 588,320.6" stroke="#62A8A1" stroke-width="2" opacity="0.9"/>
        <path d="M 462,421 L 447,339" stroke="#62A8A1" stroke-width="1.8" opacity="0.85"/>
        <path d="M 601,367 C 612,386 623,410 635,431" stroke="#62A8A1" stroke-width="1.7" opacity="0.8"/>
      </g>
      <!-- 车座 -->
      <path d="M 396,290 C 402,279 426,278 440,283 C 456,286 474,285 484,289 C 489,292 485,298 476,298 L 414,302 C 400,302 390,297 396,290 Z" fill="#8B4B33" stroke="#20363A" stroke-width="4" stroke-linejoin="round"/>
      <path d="M 404,289 C 414,284 428,284 440,288" fill="none" stroke="#B06C4E" stroke-width="2.2" stroke-linecap="round" opacity="0.8"/>
      <!-- 轴心盖 -->
      <circle cx="${REAR.x}" cy="${REAR.y}" r="4.6" fill="#EADCC3" stroke="#20363A" stroke-width="2.4"/>
      <circle cx="${FRONT.x}" cy="${FRONT.y}" r="4.6" fill="#EADCC3" stroke="#20363A" stroke-width="2.4"/>
    </g>`;

const pelican = `<g id="pelican">
      <!-- 尾羽 -->
      <path d="M 392,232 C 364,224 334,214 306,214 C 322,229 340,238 362,242 C 338,242 318,246 300,249 C 322,260 350,268 378,270 C 364,275 348,280 334,283 C 360,289 390,284 404,264 Z" fill="#F8F2E5" stroke="#20363A" stroke-width="4" stroke-linejoin="round"/>
      <g fill="none" stroke="#C5D3CE" stroke-width="2.6" stroke-linecap="round">
        <path d="M 372,242 C 350,235 331,226 316,220"/>
        <path d="M 376,256 C 352,254 332,251 316,250"/>
        <path d="M 380,265 C 368,269 356,273 346,276"/>
      </g>
      <!-- 脖子（在身体和头部之后，接缝由围巾和头部遮住） -->
      <path d="M 468,226 C 482,190 504,158 544,151" fill="none" stroke="#20363A" stroke-width="46" stroke-linecap="round"/>
      <path d="M 468,226 C 482,190 504,158 544,151" fill="none" stroke="#FBF7EC" stroke-width="37" stroke-linecap="round"/>
      <!-- 身体 -->
      <ellipse cx="434" cy="238" rx="78" ry="50" transform="rotate(-14 434 238)" fill="url(#bodyGrad)"/>
      <g clip-path="url(#bodyClip)">
        <ellipse cx="444" cy="260" rx="64" ry="28" transform="rotate(-14 444 260)" fill="#D8E3DE" opacity="0.6"/>
        <g fill="none" stroke="#C2D2CD" stroke-width="2.6" stroke-linecap="round" opacity="0.85">
          <path d="M 384,252 C 392,263 406,266 417,256"/>
          <path d="M 402,265 C 412,275 426,276 436,266"/>
        </g>
      </g>
      <ellipse cx="434" cy="238" rx="78" ry="50" transform="rotate(-14 434 238)" fill="none" stroke="#20363A" stroke-width="4"/>
      <!-- 收拢的翼羽 -->
      <path d="M 478,222 C 452,218 424,226 400,244 C 392,250 388,259 392,268 C 406,264 420,259 434,251 C 430,260 434,268 444,274 C 462,268 480,256 492,240 C 486,235 482,229 478,222 Z" fill="url(#foldedWingGrad)" stroke="#20363A" stroke-width="3.6" stroke-linejoin="round"/>
      <g fill="none" stroke="#8FAEAF" stroke-width="2.4" stroke-linecap="round" opacity="0.8">
        <path d="M 466,228 C 444,232 420,242 400,256"/>
        <path d="M 474,242 C 462,252 452,262 444,268"/>
      </g>
      <!-- 围巾飘带 -->
      <g>
        <animateTransform attributeName="transform" type="rotate" values="-2.5 466 204; 2.2 466 204; -2.5 466 204" keyTimes="0;0.5;1" dur="1.25s" repeatCount="indefinite" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
        <path d="M 470,199 C 452,180 432,176 404,166 C 412,181 432,194 456,207 Z" fill="#E75C46" stroke="#20363A" stroke-width="3.6" stroke-linejoin="round"/>
        <path d="M 466,208 C 442,206 420,214 396,204 C 408,222 436,229 466,221 Z" fill="#CF4B3A" stroke="#20363A" stroke-width="3.6" stroke-linejoin="round"/>
        <g fill="none" stroke="#B53D31" stroke-width="2.1" stroke-linecap="round" opacity="0.6">
          <path d="M 456,193 C 440,183 426,178 415,174"/>
          <path d="M 452,215 C 436,216 424,216 412,212"/>
        </g>
      </g>
      <!-- 冠羽 -->
      <path d="M 540,123 C 530,109 521,104 512,104 C 521,113 527,122 531,134 Z" fill="#FBF7EC" stroke="#20363A" stroke-width="3.6" stroke-linejoin="round"/>
      <path d="M 533,128 C 520,116 510,114 501,117 C 511,122 518,130 524,140 Z" fill="#FBF7EC" stroke="#20363A" stroke-width="3.6" stroke-linejoin="round"/>
      <!-- 喉囊 -->
      <path d="M 570,154 C 574,190 600,228 646,238 C 694,247 726,212 738,176 C 720,184 690,184 660,179 C 628,174 598,164 570,154 Z" fill="url(#pouchGrad)" stroke="#20363A" stroke-width="4" stroke-linejoin="round"/>
      <g fill="none" stroke="#C65A27" stroke-width="2.5" stroke-linecap="round" opacity="0.55">
        <path d="M 600,175 C 610,196 626,214 652,224"/>
        <path d="M 642,187 C 650,203 668,215 694,213"/>
      </g>
      <!-- 上喙 -->
      <path d="M 560,133 C 602,134 678,148 734,160 C 744,162 750,171 742,179 C 739,173 732,169 720,167 C 672,159 612,155 562,153 Z" fill="url(#beakGrad)" stroke="#20363A" stroke-width="4" stroke-linejoin="round"/>
      <path d="M 594,143 C 632,146 686,154 722,163" fill="none" stroke="#FCE4AA" stroke-width="2.6" stroke-linecap="round" opacity="0.85"/>
      <path d="M 728,160 C 738,162 746,168 743,177 C 739,172 733,169 724,167 Z" fill="#EC7B3D" opacity="0.9"/>
      <ellipse cx="601" cy="149" rx="5.2" ry="1.8" transform="rotate(8 601 149)" fill="#20363A" opacity="0.6"/>
      <!-- 头 -->
      <circle cx="553" cy="148" r="28" fill="#FBF7EC" stroke="#20363A" stroke-width="4"/>
      <circle cx="547" cy="160" r="5" fill="#F2B18A" opacity="0.45"/>
      <!-- 眼睛 -->
      <circle cx="567" cy="139" r="7.2" fill="#F6D27C" stroke="#20363A" stroke-width="3"/>
      <circle cx="568.8" cy="139.6" r="3.3" fill="#20363A"/>
      <circle cx="570" cy="138" r="1.4" fill="#FFF9EC"/>
      <path d="M 555,128 C 562,123 572,123 579,128" fill="none" stroke="#20363A" stroke-width="3" stroke-linecap="round"/>
      <!-- 握把的翅膀 -->
      <path d="M 474,214 C 502,214 522,231 544,246 C 562,258 586,268 603,276 C 611,280 610,291 600,293 C 590,295 582,289 574,286 C 550,285 528,277 508,265 C 494,256 478,252 464,246 C 472,238 474,226 474,214 Z" fill="url(#wingGrad)" stroke="#20363A" stroke-width="4" stroke-linejoin="round"/>
      <g fill="none" stroke="#8FAEAF" stroke-width="2.5" stroke-linecap="round" opacity="0.85">
        <path d="M 496,232 C 520,244 542,256 566,268 C 576,273 585,278 594,281"/>
        <path d="M 480,244 C 502,250 522,258 540,267 C 550,272 558,278 568,282"/>
      </g>
      <path d="M 592,286 C 596,290 600,291 604,288" fill="none" stroke="#20363A" stroke-width="2.5" stroke-linecap="round" opacity="0.65"/>
      <!-- 围巾环绕与结 -->
      <path d="M 459,197 C 463,190 468,187 473,185 L 509,211 C 506,220 500,227 493,231 C 486,230 478,226 471,221 Z" fill="#E75C46" stroke="#20363A" stroke-width="4" stroke-linejoin="round"/>
      <path d="M 469,199 C 478,207 486,214 494,220" fill="none" stroke="#B53D31" stroke-width="2.2" stroke-linecap="round" opacity="0.6"/>
      <circle cx="466" cy="206" r="7" fill="#D14C3B" stroke="#20363A" stroke-width="3.2"/>
    </g>`;

// ---------------------------------------------------------------------------
// 输出 SVG
// ---------------------------------------------------------------------------
const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="960" height="600" viewBox="0 0 960 600" role="img" aria-labelledby="animTitle animDesc">
  <title id="animTitle">鹈鹕骑自行车 · 5 秒循环动画</title>
  <desc id="animDesc">固定镜头，一只侧身面向右侧的鹈鹕骑着复古自行车，双脚交替踩踏，前后车轮同步转动，海滨背景以视差方式滚动。所有动画每 5 秒回到同一帧。</desc>

  <defs>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FBEFDB"/>
      <stop offset="0.55" stop-color="#F9DCC0"/>
      <stop offset="1" stop-color="#F3C4A5"/>
    </linearGradient>
    <radialGradient id="sunGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#FFE8B8" stop-opacity="0.9"/>
      <stop offset="0.55" stop-color="#FFE4AE" stop-opacity="0.35"/>
      <stop offset="1" stop-color="#FFE4AE" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="seaGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#9CD8CF"/>
      <stop offset="1" stop-color="#63AEA7"/>
    </linearGradient>
    <linearGradient id="duneGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#F4DCB4"/>
      <stop offset="1" stop-color="#DFB77F"/>
    </linearGradient>
    <linearGradient id="groundGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#B9855C"/>
      <stop offset="1" stop-color="#9A6746"/>
    </linearGradient>
    <linearGradient id="bodyGrad" x1="0" y1="0" x2="0.35" y2="1">
      <stop offset="0" stop-color="#FFFDF6"/>
      <stop offset="1" stop-color="#E9EEE8"/>
    </linearGradient>
    <linearGradient id="wingGrad" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0" stop-color="#DFEAE6"/>
      <stop offset="1" stop-color="#BCCFD0"/>
    </linearGradient>
    <linearGradient id="foldedWingGrad" x1="0" y1="0" x2="0.5" y2="1">
      <stop offset="0" stop-color="#D7E4E1"/>
      <stop offset="1" stop-color="#B9CFD0"/>
    </linearGradient>
    <linearGradient id="beakGrad" x1="0" y1="0" x2="0.2" y2="1">
      <stop offset="0" stop-color="#F9CD75"/>
      <stop offset="1" stop-color="#F1B14A"/>
    </linearGradient>
    <linearGradient id="pouchGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FAB25C"/>
      <stop offset="1" stop-color="#E87335"/>
    </linearGradient>
    <clipPath id="bodyClip">
      <ellipse cx="434" cy="238" rx="78" ry="50" transform="rotate(-14 434 238)"/>
    </clipPath>

    ${wheelArt}
    ${cloudTile}
    ${hillTile}
    ${waveTile}
    ${duneTile}
    ${plankTile}
  </defs>

  <!-- ============ 背景（固定镜头，视差滚动） ============ -->
  <g id="background">
    <rect width="960" height="600" fill="url(#skyGrad)"/>
    <circle cx="774" cy="132" r="164" fill="url(#sunGlow)"/>
    <circle cx="774" cy="132" r="52" fill="#FFE3A6"/>
    <circle cx="774" cy="132" r="52" fill="none" stroke="#FFF0CC" stroke-width="2" opacity="0.8"/>

    <!-- 云：每 5 秒平移 1 个 480 宽的图块 -->
    ${scrollLayer('cloudTile', 3, 480, 'cloudLayer')}

    <!-- 远山：每 5 秒平移 1 个图块 -->
    ${scrollLayer('hillTile', 3, 480, 'hillLayer')}

    <!-- 海面 -->
    <rect x="0" y="358" width="960" height="150" fill="url(#seaGrad)"/>
    <rect x="0" y="357.5" width="960" height="3" fill="#DDF3EB" opacity="0.85"/>
    <!-- 海浪：每 5 秒平移 2 个图块 -->
    ${scrollLayer('waveTile', 4, 960, 'waveLayer')}

    <!-- 沙丘：每 5 秒平移 3 个图块 -->
    ${scrollLayer('duneTile', 5, 1440, 'duneLayer')}

    <!-- 木栈道 -->
    <rect x="0" y="512" width="960" height="88" fill="url(#groundGrad)"/>
    ${scrollLayer('plankTile', 6, 1920, 'plankLayer')}
    <rect x="0" y="510" width="960" height="5" fill="#F1D6AA"/>
    <rect x="0" y="515" width="960" height="3" fill="#7B5037" opacity="0.35"/>
  </g>

  <!-- 车与骑手的投影 -->
  <g id="groundShadow">
    <ellipse cx="492" cy="518" rx="248" ry="12" fill="#3A2B22" opacity="0.16"/>
    <ellipse cx="328" cy="518" rx="56" ry="6" fill="#2E251F" opacity="0.22"/>
    <ellipse cx="654" cy="518" rx="56" ry="6" fill="#2E251F" opacity="0.22"/>
  </g>

  <!-- ============ 远侧腿、脚踏与曲柄（在车架后面） ============ -->
  <g id="farSide">
    ${farCrank}
    ${legHTML('farLeg', legFar, {
      thigh: '#DB8448',
      thighW: 13.6,
      shin: '#D2773F',
      shinW: 9.2,
    })}
    ${pedalFootHTML('far', legFar, farPalette)}
  </g>

  <!-- ============ 车轮（4 圈 / 5 秒，前后轮完全相同） ============ -->
  <g id="wheels">
    ${wheelHTML(REAR, true)}
    ${wheelHTML(FRONT, false)}
  </g>

  <!-- ============ 链条（虚线随曲柄速度移动） ============ -->
  <g id="chain" fill="none" stroke-linecap="round">
    <path d="M 483,407.5 L 328,424.5" stroke="#20363A" stroke-width="5"/>
    <path d="M 482,464.5 L 329,455.5" stroke="#20363A" stroke-width="5"/>
    <path d="M 483,407.5 L 328,424.5" stroke="#EADCC3" stroke-width="2.2" stroke-dasharray="4 5">
      <animate attributeName="stroke-dashoffset" from="0" to="-360" dur="5s" repeatCount="indefinite"/>
    </path>
    <path d="M 482,464.5 L 329,455.5" stroke="#EADCC3" stroke-width="2.2" stroke-dasharray="4 5">
      <animate attributeName="stroke-dashoffset" from="0" to="360" dur="5s" repeatCount="indefinite"/>
    </path>
  </g>

  <!-- ============ 车架 ============ -->
  ${frame}

  <!-- ============ 近侧牙盘与曲柄（2 圈 / 5 秒） ============ -->
  <g id="nearDrive">
    ${nearDrive}
  </g>

  <!-- ============ 鹈鹕 ============ -->
  ${pelican}

  <!-- ============ 近侧腿与脚踏（最前景） ============ -->
  <g id="nearSide">
    ${legHTML('nearLeg', legNear, {
      thigh: '#F4A04E',
      thighW: 15,
      shin: '#ED8A3F',
      shinW: 10.2,
    })}
    ${pedalFootHTML('near', legNear, nearPalette)}
  </g>
</svg>
`;

fs.writeFileSync(OUT, svg, 'utf8');
console.log('wrote', OUT, (svg.length / 1024).toFixed(1) + ' KB');
