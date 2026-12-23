const fs = require('fs');
const path = require('path');

const OUT = './pelican-bicycle.svg';
const TAU = Math.PI * 2;
const DURATION = '5s';
const SAMPLES_PER_REV = 48;
const CRANK_REVS = 2;
const CRANK = { x: 590, y: 535, r: 43 };
const WHEEL_R = 126;
const WHEEL_REVS = 4;

function f(n) {
  return (Math.round(n * 100) / 100).toString();
}

function ikPath(hip, ankle, upper, lower) {
  let dx = ankle.x - hip.x;
  let dy = ankle.y - hip.y;
  let d = Math.hypot(dx, dy);
  const minD = Math.abs(upper - lower) + 0.001;
  const maxD = upper + lower - 0.001;
  d = Math.max(minD, Math.min(maxD, d));
  const ux = dx / Math.hypot(dx, dy);
  const uy = dy / Math.hypot(dx, dy);
  const a = (upper * upper - lower * lower + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, upper * upper - a * a));
  const bx = hip.x + a * ux;
  const by = hip.y + a * uy;
  const knee = {
    x: bx + h * uy,
    y: by - h * ux
  };
  return `M${f(hip.x)} ${f(hip.y)} L${f(knee.x)} ${f(knee.y)} L${f(ankle.x)} ${f(ankle.y)}`;
}

function pedalPosition(theta) {
  return {
    x: CRANK.x + CRANK.r * Math.cos(theta),
    y: CRANK.y + CRANK.r * Math.sin(theta)
  };
}

const frames = [];
const totalFrames = SAMPLES_PER_REV * CRANK_REVS;
for (let i = 0; i <= totalFrames; i++) {
  const theta = TAU * CRANK_REVS * i / totalFrames;
  const nearAnkle = pedalPosition(theta);
  const farAnkle = pedalPosition(theta + Math.PI);
  frames.push({ theta, nearAnkle, farAnkle });
}

const nearHip = { x: 512, y: 329 };
const farHip = { x: 498, y: 332 };
const upper = 142;
const lower = 148;

function legValues(hip, ankleKey) {
  return frames.map(frame => ikPath(hip, frame[ankleKey], upper, lower)).join(';');
}

function translateValues(ankleKey) {
  return frames.map(frame => `${f(frame[ankleKey].x)} ${f(frame[ankleKey].y)}`).join(';');
}

const nearD = legValues(nearHip, 'nearAnkle');
const farD = legValues(farHip, 'farAnkle');
const nearFootT = translateValues('nearAnkle');
const farFootT = translateValues('farAnkle');

function pathAnimation(values) {
  return `<animate attributeName="d" attributeType="XML" values="${values}" dur="${DURATION}" calcMode="linear" repeatCount="indefinite"/>`;
}

function translateAnimation(values) {
  return `<animateTransform attributeName="transform" attributeType="XML" type="translate" values="${values}" dur="${DURATION}" calcMode="linear" repeatCount="indefinite"/>`;
}

function legMarkup(values, color) {
  return `
    <path d="${values.split(';')[0]}" fill="none" stroke="#293B34" stroke-width="20" stroke-linecap="round" stroke-linejoin="round">
      ${pathAnimation(values)}
    </path>
    <path d="${values.split(';')[0]}" fill="none" stroke="${color}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round">
      ${pathAnimation(values)}
    </path>`;
}

const footShape = 'M-10 -6 C-2 -9 9 -5 18 1 L35 7 Q42 10 35 13 L13 10 L23 17 Q27 21 20 20 L2 11 L-9 10 Q-17 7 -14 1 Z';

function footMarkup(values, color) {
  return `
    <g transform="translate(590 535)">
      ${translateAnimation(values)}
      <path d="${footShape}" fill="${color}" stroke="#293B34" stroke-width="3.5" stroke-linejoin="round"/>
      <path d="M2 3 L17 8 M0 7 L12 10" fill="none" stroke="#B8642B" stroke-width="2" stroke-linecap="round" opacity="0.65"/>
    </g>`;
}

function pedalMarkup(values) {
  return `
    <g transform="translate(590 535)">
      ${translateAnimation(values)}
      <rect x="-17" y="-4.5" width="34" height="9" rx="3" fill="#293B34"/>
      <path d="M-10 -1 H10" stroke="#7D8B81" stroke-width="1.5" stroke-linecap="round"/>
    </g>`;
}

function wheelMarkup(cx, cy) {
  const spokes = Array.from({ length: 16 }, (_, i) =>
    `<line x1="0" y1="0" x2="107" y2="0" transform="rotate(${i * 22.5})"/>`
  ).join('');
  return `
  <g transform="translate(${cx} ${cy})">
    <circle r="126" fill="none" stroke="#263832" stroke-width="14"/>
    <circle r="117" fill="none" stroke="#52645B" stroke-width="2.5" opacity="0.75"/>
    <g stroke="#9AA69D" stroke-width="1.8" opacity="0.9">
      ${spokes}
      <animateTransform attributeName="transform" attributeType="XML" type="rotate" from="0" to="1440" dur="${DURATION}" calcMode="linear" repeatCount="indefinite"/>
    </g>
    <circle r="112" fill="none" stroke="#D8D6CA" stroke-width="4"/>
    <g>
      <animateTransform attributeName="transform" attributeType="XML" type="rotate" from="0" to="1440" dur="${DURATION}" calcMode="linear" repeatCount="indefinite"/>
      <rect x="-5" y="-105" width="10" height="22" rx="4" fill="#E59A45" stroke="#263832" stroke-width="2"/>
      <circle cx="0" cy="-116" r="3" fill="#263832"/>
    </g>
    <circle r="12" fill="#F4EEE1" stroke="#263832" stroke-width="5"/>
    <circle r="3.5" fill="#263832"/>
  </g>`;
}

function chainringHoles() {
  return Array.from({ length: 5 }, (_, i) => {
    const a = i * TAU / 5;
    return `<circle cx="${f(17 * Math.cos(a))}" cy="${f(17 * Math.sin(a))}" r="4.2" fill="#F4EEE1"/>`;
  }).join('');
}

const roadPeriod = (WHEEL_REVS * TAU * WHEEL_R) / 12;
const roadDistance = WHEEL_REVS * TAU * WHEEL_R;
const roadDashes = [];
for (let k = -2; k <= 18; k++) {
  const x = k * roadPeriod;
  roadDashes.push(`<rect x="${f(x)}" y="684" width="82" height="8" rx="4" fill="#C8BFAE" opacity="0.72"/>`);
  roadDashes.push(`<circle cx="${f(x + roadPeriod * 0.63)}" cy="710" r="3" fill="#D2C9B8" opacity="0.8"/>`);
}

const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="720" viewBox="0 0 1200 720" role="img" aria-labelledby="title desc">
  <title id="title">鹈鹕骑自行车循环动画</title>
  <desc id="desc">一只白色鹈鹕侧身骑着深绿色自行车，双脚交替踩踏，脚踏、牙盘与车轮同步转动。五秒无缝循环，固定侧面镜头。</desc>
  <defs>
    <linearGradient id="bodyFill" x1="0" y1="0" x2="0.25" y2="1">
      <stop offset="0" stop-color="#FFFEFA"/>
      <stop offset="0.72" stop-color="#FAF7EE"/>
      <stop offset="1" stop-color="#ECE9DE"/>
    </linearGradient>
    <linearGradient id="beakFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#F6AD50"/>
      <stop offset="1" stop-color="#E88736"/>
    </linearGradient>
    <linearGradient id="pouchFill" x1="0" y1="0" x2="0.2" y2="1">
      <stop offset="0" stop-color="#F6BD68"/>
      <stop offset="1" stop-color="#EAA04B"/>
    </linearGradient>
  </defs>

  <!-- Static warm-paper backdrop and fixed camera -->
  <rect width="1200" height="720" fill="#F7F2E8"/>
  <circle cx="982" cy="148" r="82" fill="#F0E1C5"/>
  <circle cx="982" cy="148" r="101" fill="none" stroke="#EFE3CE" stroke-width="2"/>
  <path d="M0 560 C126 507 245 523 363 573 C478 621 565 615 676 583 C813 543 966 526 1200 589 L1200 650 L0 650 Z" fill="#E9E7D9"/>
  <path d="M646 605 C790 543 1012 534 1200 590 L1200 650 L646 650 Z" fill="#DFE6D8"/>
  <path d="M0 603 C146 565 278 579 407 618 C485 641 551 646 632 646 L0 646 Z" fill="#E3E3D4"/>
  <g fill="#FFFDF7" opacity="0.82">
    <path d="M116 164 C122 146 140 139 156 146 C166 128 194 128 204 148 C224 143 240 155 240 171 L116 171 Z"/>
    <path d="M270 111 C275 98 288 93 300 98 C308 84 329 85 336 100 C350 96 362 105 362 117 L270 117 Z" opacity="0.7"/>
  </g>

  <!-- Road surface; markings travel at the wheel's rolling speed -->
  <rect x="0" y="648" width="1200" height="72" fill="#EFE8DB"/>
  <path d="M0 648 H1200" stroke="#CFC6B5" stroke-width="3"/>
  <ellipse cx="600" cy="650" rx="356" ry="13" fill="#B9B09F" opacity="0.24"/>
  <g>
    ${roadDashes.join('\n    ')}
    <animateTransform attributeName="transform" attributeType="XML" type="translate" values="0 0;-${f(roadDistance)} 0" dur="${DURATION}" calcMode="linear" repeatCount="indefinite"/>
  </g>

  <!-- Wheels -->
  ${wheelMarkup(350, 520)}
  ${wheelMarkup(850, 520)}

  <!-- Chain -->
  <path d="M350 503 L590 501 A34 34 0 0 1 590 569 L350 537 A17 17 0 0 1 350 503 Z" fill="none" stroke="#46564E" stroke-width="3.5" stroke-linejoin="round"/>
  <path d="M350 503 L590 501 A34 34 0 0 1 590 569 L350 537 A17 17 0 0 1 350 503 Z" fill="none" stroke="#D9D1C0" stroke-width="1.5" stroke-dasharray="2 7" pathLength="100" opacity="0.9">
    <animate attributeName="stroke-dashoffset" attributeType="XML" values="0;45" dur="${DURATION}" calcMode="linear" repeatCount="indefinite"/>
  </path>
  <circle cx="350" cy="520" r="17" fill="#E7E0D2" stroke="#46564E" stroke-width="4"/>

  <!-- Far leg and pedal, behind the frame -->
  ${pedalMarkup(farFootT)}
  ${legMarkup(farD, "#C87535")}
  ${footMarkup(farFootT, "#D6843D")}

  <!-- Diamond frame and fork -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="M350 520 L590 535" stroke="#315247" stroke-width="8"/>
    <path d="M350 520 L495 350" stroke="#315247" stroke-width="7"/>
    <path d="M495 350 L590 535" stroke="#116B58" stroke-width="12"/>
    <path d="M495 350 L742 342" stroke="#116B58" stroke-width="12"/>
    <path d="M590 535 L762 397" stroke="#116B58" stroke-width="13"/>
    <path d="M742 342 L762 397" stroke="#0C5949" stroke-width="15"/>
    <path d="M762 397 Q805 462 850 520" stroke="#315247" stroke-width="9"/>
    <path d="M507 345 L727 338" stroke="#3E9A81" stroke-width="3" opacity="0.65"/>
    <path d="M600 519 L746 402" stroke="#3E9A81" stroke-width="3" opacity="0.55"/>
    <path d="M770 411 Q807 465 844 513" stroke="#6E8D7D" stroke-width="2.5" opacity="0.65"/>
  </g>

  <!-- Saddle and cockpit -->
  <path d="M495 350 L486 329" fill="none" stroke="#7D8B81" stroke-width="8" stroke-linecap="round"/>
  <path d="M455 326 C466 315 500 315 521 323 C527 325 525 333 518 334 L463 335 C455 335 451 331 455 326 Z" fill="#704B3A" stroke="#293B34" stroke-width="3"/>
  <path d="M466 324 C482 320 501 321 514 325" fill="none" stroke="#A47759" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M742 342 L721 302" fill="none" stroke="#87958C" stroke-width="8" stroke-linecap="round"/>
  <path d="M721 302 L696 286 Q682 277 673 290" fill="none" stroke="#293B34" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M690 288 C731 315 742 350 758 385" fill="none" stroke="#65766C" stroke-width="2" stroke-linecap="round"/>

  <!-- Chainring and rotating crank -->
  <g transform="translate(590 535)">
    <circle r="34" fill="#EFE7D9" stroke="#53645B" stroke-width="5"/>
    <circle r="25" fill="none" stroke="#9AA49B" stroke-width="2"/>
    <g>
      ${chainringHoles()}
      <animateTransform attributeName="transform" attributeType="XML" type="rotate" from="0" to="720" dur="${DURATION}" calcMode="linear" repeatCount="indefinite"/>
    </g>
    <circle r="7" fill="#293B34"/>
  </g>
  <g transform="translate(590 535)">
    <g stroke-linecap="round">
      <line x1="0" y1="0" x2="-43" y2="0" stroke="#68766D" stroke-width="7"/>
      <line x1="0" y1="0" x2="43" y2="0" stroke="#293B34" stroke-width="8"/>
      <animateTransform attributeName="transform" attributeType="XML" type="rotate" from="0" to="720" dur="${DURATION}" calcMode="linear" repeatCount="indefinite"/>
    </g>
  </g>

  <!-- Near leg and pedal -->
  ${pedalMarkup(nearFootT)}
  ${legMarkup(nearD, "#ED9742")}
  ${footMarkup(nearFootT, "#F0A04A")}

  <!-- Pelican tail, body, neck and head -->
  <g stroke="#293B34" stroke-linecap="round" stroke-linejoin="round">
    <path d="M443 280 C418 267 396 263 379 269 C393 281 402 290 407 303 C389 303 375 310 366 320 C397 321 426 315 448 303 Z" fill="#F7F4EB" stroke-width="4"/>
    <path d="M425 286 C438 239 486 207 535 207 C566 207 588 216 603 230 C600 204 598 174 610 148 C622 120 646 104 674 108 C704 112 722 134 718 158 C714 181 693 195 670 190 C654 187 644 177 640 164 C636 188 642 219 653 247 C664 273 650 300 620 316 C583 336 514 341 469 327 C444 319 429 305 425 286 Z" fill="url(#bodyFill)" stroke-width="4.5"/>
    <path d="M454 294 C478 315 533 323 581 311 C604 305 621 294 630 281 C629 298 617 310 598 319 C558 337 493 333 465 318 C456 313 451 304 454 294 Z" fill="#E6E5DB" stroke="none" opacity="0.72"/>
    <path d="M617 151 C624 129 644 117 665 119" fill="none" stroke="#FFFFFF" stroke-width="7" opacity="0.8"/>
  </g>

  <!-- Pouch and long upper mandible -->
  <g stroke="#293B34" stroke-linejoin="round">
    <path d="M699 151 C727 163 795 166 852 157 C839 183 807 197 766 195 C727 193 704 178 699 151 Z" fill="url(#pouchFill)" stroke-width="4"/>
    <path d="M716 166 C746 181 795 181 827 168" fill="none" stroke="#D77F35" stroke-width="2.5" stroke-linecap="round" opacity="0.65"/>
    <path d="M694 132 C742 128 808 137 854 146 C864 148 866 155 856 158 C846 161 839 157 832 156 L697 153 C688 150 687 137 694 132 Z" fill="url(#beakFill)" stroke-width="4"/>
    <path d="M713 139 C756 138 805 143 843 150" fill="none" stroke="#FFD184" stroke-width="3" stroke-linecap="round" opacity="0.72"/>
    <path d="M704 153 L831 156" fill="none" stroke="#B9632D" stroke-width="2" stroke-linecap="round" opacity="0.65"/>
  </g>

  <!-- Face -->
  <circle cx="686" cy="130" r="8" fill="#F7E7C7" stroke="#293B34" stroke-width="2.5"/>
  <circle cx="688" cy="130" r="4.2" fill="#20332D"/>
  <circle cx="689.5" cy="128.5" r="1.4" fill="#FFFFFF"/>
  <path d="M675 116 C681 112 689 113 694 117" fill="none" stroke="#D5D6CB" stroke-width="3" stroke-linecap="round"/>

  <!-- Wing resting on the handlebar -->
  <g stroke="#293B34" stroke-linecap="round" stroke-linejoin="round">
    <path d="M486 239 C523 219 570 228 596 256 C613 274 620 291 641 299 C654 304 666 303 678 296 L689 307 C672 323 647 327 625 317 C605 308 593 291 577 281 C552 265 520 264 493 276 C477 283 469 253 486 239 Z" fill="#F4F1E7" stroke-width="4"/>
    <path d="M510 246 C535 237 560 242 579 257" fill="none" stroke="#C5C9BE" stroke-width="3"/>
    <path d="M526 260 C548 254 568 261 584 276" fill="none" stroke="#C5C9BE" stroke-width="3"/>
    <path d="M609 286 C622 298 638 307 654 309" fill="none" stroke="#C5C9BE" stroke-width="2.5"/>
    <path d="M674 297 L684 307 M665 301 L675 312" fill="none" stroke="#D6D5C9" stroke-width="2.5"/>
  </g>
</svg>
`;

fs.writeFileSync(OUT, svg, 'utf8');

let minD = Infinity;
let maxD = -Infinity;
let minKneeY = Infinity;
let maxKneeY = -Infinity;
for (const frame of frames) {
  for (const [hip, ankle] of [[nearHip, frame.nearAnkle], [farHip, frame.farAnkle]]) {
    const d = Math.hypot(ankle.x - hip.x, ankle.y - hip.y);
    minD = Math.min(minD, d);
    maxD = Math.max(maxD, d);
  }
}
console.log(`Wrote ${OUT}`);
console.log(`Frames: ${frames.length}; leg distance range: ${minD.toFixed(2)}..${maxD.toFixed(2)}; reachable: ${Math.abs(upper-lower)}..${upper+lower}`);
console.log(`Road period: ${roadPeriod.toFixed(3)}; total shift: ${roadDistance.toFixed(3)}`);
