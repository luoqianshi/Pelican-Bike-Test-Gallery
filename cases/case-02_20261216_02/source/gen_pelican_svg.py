# -*- coding: utf-8 -*-
"""Generate a 5s seamless-loop SVG: pelican side-view cycling.
Crank = 1 turn / 5s, wheels = 2 turns / 5s, legs sampled at N keyframes.
"""
import math

OUT = r"./pelican-bicycle.svg"

# ---------- geometry ----------
REAR = (255.0, 372.0)
FRONT = (565.0, 372.0)
WHEEL_R = 78.0
BB = (405.0, 366.0)          # bottom bracket / crank centre
CRANK_R = 26.0
HIP = (350.0, 250.0)
L1, L2 = 78.0, 82.0          # thigh / shin lengths
N = 48                       # keyframes per 5s loop
DUR = "5s"

def knee(h, f, l1, l2):
    hx, hy = h
    fx, fy = f
    dx, dy = fx - hx, fy - hy
    d = math.hypot(dx, dy)
    d = max(abs(l1 - l2) + 0.001, min(l1 + l2 - 0.001, d))
    ux, uy = dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    hh = math.sqrt(max(0.0, l1 * l1 - a * a))
    bx, by = hx + ux * a, hy + uy * a
    px, py = -uy, ux          # perpendicular
    k1 = (bx + px * hh, by + py * hh)
    k2 = (bx - px * hh, by - py * hh)
    return k1 if k1[0] >= k2[0] else k2   # knee points forward (right)

def fmt(v):
    return f"{v:.1f}"

# sample trajectories
frames = []
for k in range(N + 1):
    th = 2 * math.pi * k / N
    near_f = (BB[0] + CRANK_R * math.cos(th), BB[1] + CRANK_R * math.sin(th))
    far_f = (BB[0] - CRANK_R * math.cos(th), BB[1] - CRANK_R * math.sin(th))
    near_k = knee(HIP, near_f, L1, L2)
    far_k = knee(HIP, far_f, L1, L2)
    frames.append((near_f, near_k, far_f, far_k))

KT = ";".join(str(round(k / N, 4)) for k in range(N + 1))

def vals(getter):
    return ";".join(fmt(getter(fr)) for fr in frames)

def anim(attr, values):
    return (f'<animate attributeName="{attr}" values="{values}" '
            f'keyTimes="{KT}" dur="{DUR}" repeatCount="indefinite" calcMode="linear"/>')

# ---------- legs ----------
def leg(prefix, f_idx, k_idx, outline, core, w_out=14, w_core=9):
    """f_idx/k_idx: tuple indices in a frame (near_f=0,near_k=1,far_f=2,far_k=3)"""
    fx = vals(lambda fr: fr[f_idx][0]); fy = vals(lambda fr: fr[f_idx][1])
    kx = vals(lambda fr: fr[k_idx][0]); ky = vals(lambda fr: fr[k_idx][1])
    hx, hy = HIP
    f0, k0 = frames[0][f_idx], frames[0][k_idx]
    parts = []
    # thigh outline + core
    for color, w in ((outline, w_out), (core, w_core)):
        parts.append(
            f'<line x1="{fmt(hx)}" y1="{fmt(hy)}" x2="{fmt(k0[0])}" y2="{fmt(k0[1])}" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round">'
            + anim("x2", kx) + anim("y2", ky) + '</line>')
    # shin outline + core
    for color, w in ((outline, w_out), (core, w_core)):
        parts.append(
            f'<line x1="{fmt(k0[0])}" y1="{fmt(k0[1])}" x2="{fmt(f0[0])}" y2="{fmt(f0[1])}" '
            f'stroke="{color}" stroke-width="{w}" stroke-linecap="round">'
            + anim("x1", kx) + anim("y1", ky)
            + anim("x2", fx) + anim("y2", fy) + '</line>')
    # foot (webbed) translated to pedal spindle
    foot_xy = ";".join(
        f"{fmt(fr[f_idx][0])} {fmt(fr[f_idx][1])}" for fr in frames)
    foot = f'''<g>
      <animateTransform attributeName="transform" type="translate"
        values="{foot_xy}"
        keyTimes="{KT}" dur="{DUR}" repeatCount="indefinite" calcMode="linear"/>
      <path d="M-15 3 C-11 -6 6 -9 16 -4 L23 0 L16 5 C6 10 -11 9 -15 3 Z"
            fill="{core}" stroke="{outline}" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M2 -5 L4 3 M9 -5 L11 2" stroke="{outline}" stroke-width="1.6"
            stroke-linecap="round" fill="none" opacity="0.7"/>
    </g>'''
    parts.append(foot)
    return "\n".join(parts)

near_leg = leg("near", 0, 1, "#B45309", "#F59E0B")
far_leg = leg("far", 2, 3, "#92400E", "#D97706", w_out=12, w_core=8)

# ---------- wheel ----------
def wheel(cx, cy):
    spokes = []
    for a in range(0, 180, 30):
        r = math.radians(a)
        x = 66 * math.cos(r); y = 66 * math.sin(r)
        spokes.append(f'<line x1="{fmt(-x)}" y1="{fmt(-y)}" x2="{fmt(x)}" y2="{fmt(y)}" '
                      f'stroke="#CBD5E1" stroke-width="2"/>')
    return f'''
  <g>
    <circle cx="{cx}" cy="{cy}" r="{WHEEL_R}" fill="none" stroke="#334155" stroke-width="10"/>
    <circle cx="{cx}" cy="{cy}" r="70" fill="none" stroke="#94A3B8" stroke-width="4"/>
    <g transform="translate({cx},{cy})">
      <g>
        <animateTransform attributeName="transform" type="rotate"
          from="0" to="360" dur="2.5s" repeatCount="indefinite"/>
        {''.join(spokes)}
        <circle cx="0" cy="-66" r="5.5" fill="#10B981" stroke="#FFFFFF" stroke-width="1.5"/>
        <circle cx="0" cy="66" r="3.5" fill="#059669"/>
      </g>
    </g>
    <circle cx="{cx}" cy="{cy}" r="7" fill="#475569" stroke="#1F2937" stroke-width="2"/>
  </g>'''

# ---------- crank / pedals ----------
def pedal(dx, dy, key):
    # dx/dy are offsets from the bottom bracket; place the wrapper in absolute coords
    return f'''
      <g transform="translate({BB[0] + dx},{BB[1] + dy})">
        <g>
          <animateTransform attributeName="transform" type="rotate"
            from="0" to="-360" dur="{DUR}" repeatCount="indefinite"/>
          <rect x="-11" y="-3.5" width="22" height="7" rx="2.5" fill="#1F2937"/>
          <rect x="-11" y="-3.5" width="22" height="2.5" rx="1.2" fill="#4B5563"/>
        </g>
      </g>'''

def crank_rot_open():
    return f'<g><animateTransform attributeName="transform" type="rotate" from="0 {BB[0]} {BB[1]}" to="360 {BB[0]} {BB[1]}" dur="{DUR}" repeatCount="indefinite"/>'

far_crank = f'''
  {crank_rot_open()}
    <line x1="{BB[0]}" y1="{BB[1]}" x2="{BB[0]-CRANK_R}" y2="{BB[1]}"
          stroke="#4B5563" stroke-width="5" stroke-linecap="round"/>
    {pedal(-CRANK_R, 0, "far")}
  </g>'''

near_crank = f'''
  {crank_rot_open()}
    <circle cx="{BB[0]}" cy="{BB[1]}" r="20" fill="#F1F5F9" stroke="#059669" stroke-width="5"/>
    <circle cx="{BB[0]}" cy="{BB[1]}" r="20" fill="none" stroke="#059669" stroke-width="5"
            stroke-dasharray="2 7" opacity="0.55"/>
    <line x1="{BB[0]}" y1="{BB[1]}" x2="{BB[0]+CRANK_R}" y2="{BB[1]}"
          stroke="#1F2937" stroke-width="6" stroke-linecap="round"/>
    <circle cx="{BB[0]}" cy="{BB[1]}" r="5.5" fill="#059669"/>
    {pedal(CRANK_R, 0, "near")}
  </g>'''

# ---------- assemble ----------
svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 520" width="800" height="520"
     role="img" aria-label="一只鹈鹕侧身骑自行车，双脚交替踩踏，车轮同步转动的五秒循环动画">
  <title>鹈鹕骑自行车 · 5 秒循环</title>

  <!-- background -->
  <rect x="0" y="0" width="800" height="520" fill="#F2F7F5"/>
  <circle cx="690" cy="82" r="36" fill="#FDE68A"/>
  <circle cx="690" cy="82" r="24" fill="#FCD34D"/>
  <g fill="#FFFFFF">
    <ellipse cx="118" cy="86" rx="42" ry="18"/>
    <ellipse cx="150" cy="80" rx="30" ry="16"/>
    <ellipse cx="92" cy="80" rx="24" ry="13"/>
    <ellipse cx="600" cy="140" rx="36" ry="15"/>
    <ellipse cx="628" cy="134" rx="26" ry="13"/>
  </g>
  <path d="M0 430 Q120 392 250 424 T520 420 Q660 396 800 428 L800 452 L0 452 Z" fill="#DDF3E8"/>
  <rect x="0" y="450" width="800" height="70" fill="#E3F4EC"/>
  <line x1="0" y1="450" x2="800" y2="450" stroke="#10B981" stroke-width="3"/>

  <!-- static grass &amp; flowers -->
  <g stroke="#059669" stroke-width="2.2" stroke-linecap="round" fill="none">
    <path d="M70 450 q-3 -12 -10 -18 M70 450 q1 -13 8 -20 M70 450 q4 -10 13 -14"/>
    <path d="M180 450 q-2 -10 -8 -15 M180 450 q2 -11 9 -17"/>
    <path d="M700 450 q-3 -12 -10 -18 M700 450 q1 -13 8 -20 M700 450 q4 -10 13 -14"/>
    <path d="M470 450 q-2 -9 -8 -14 M470 450 q2 -10 9 -15"/>
  </g>
  <g>
    <line x1="120" y1="450" x2="120" y2="432" stroke="#059669" stroke-width="2"/>
    <circle cx="120" cy="429" r="4.5" fill="#10B981"/>
    <circle cx="120" cy="429" r="1.8" fill="#FEF3C7"/>
    <line x1="648" y1="450" x2="648" y2="434" stroke="#059669" stroke-width="2"/>
    <circle cx="648" cy="431" r="4" fill="#FBBF24"/>
  </g>

  <!-- ground shadows -->
  <ellipse cx="255" cy="453" rx="72" ry="8" fill="#0F172A" opacity="0.08"/>
  <ellipse cx="565" cy="453" rx="72" ry="8" fill="#0F172A" opacity="0.08"/>

  <!-- wheels -->
  {wheel(*REAR)}
  {wheel(*FRONT)}

  <!-- bicycle frame -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <!-- chain -->
    <line x1="255" y1="363" x2="405" y2="347" stroke="#4B5563" stroke-width="3"/>
    <line x1="255" y1="381" x2="405" y2="385" stroke="#4B5563" stroke-width="3"/>
    <!-- rear sprocket -->
    <circle cx="255" cy="372" r="9" fill="#E5E7EB" stroke="#4B5563" stroke-width="3"/>
    <!-- frame tubes -->
    <line x1="255" y1="372" x2="405" y2="366" stroke="#10B981" stroke-width="8"/>
    <line x1="405" y1="366" x2="338" y2="262" stroke="#10B981" stroke-width="9"/>
    <line x1="338" y1="262" x2="520" y2="250" stroke="#10B981" stroke-width="9"/>
    <line x1="405" y1="366" x2="512" y2="272" stroke="#10B981" stroke-width="10"/>
    <line x1="338" y1="262" x2="255" y2="372" stroke="#059669" stroke-width="6"/>
    <line x1="512" y1="272" x2="565" y2="372" stroke="#059669" stroke-width="8"/>
    <!-- head tube -->
    <line x1="520" y1="250" x2="512" y2="272" stroke="#047857" stroke-width="10"/>
    <!-- seat post + saddle -->
    <line x1="338" y1="262" x2="330" y2="250" stroke="#374151" stroke-width="6"/>
    <path d="M298 252 Q322 242 350 250 Q354 253 349 257 L302 258 Q295 257 298 252 Z"
          fill="#1F2937" stroke="#111827" stroke-width="2"/>
    <!-- stem + handlebar -->
    <line x1="520" y1="250" x2="528" y2="228" stroke="#374151" stroke-width="6"/>
    <path d="M506 228 Q528 214 548 224" stroke="#1F2937" stroke-width="6"/>
    <circle cx="546" cy="225" r="5" fill="#111827"/>
    <circle cx="507" cy="228" r="4.5" fill="#111827"/>
    <!-- frame joints -->
    <circle cx="338" cy="262" r="5" fill="#047857"/>
    <circle cx="520" cy="250" r="5" fill="#047857"/>
    <circle cx="512" cy="272" r="5" fill="#047857"/>
  </g>

  <!-- far-side crank + far leg -->
  {far_crank}
  {far_leg}

  <!-- near-side chainring / crank + near leg -->
  {near_crank}
  {near_leg}

  <!-- pelican -->
  <g>
    <!-- tail feathers -->
    <path d="M228 172 L178 154 L214 190 Z" fill="#E2E8F0" stroke="#CBD5E1" stroke-width="2.5" stroke-linejoin="round"/>
    <path d="M226 188 L172 184 L214 204 Z" fill="#EDF2F7" stroke="#CBD5E1" stroke-width="2.5" stroke-linejoin="round"/>
    <!-- body -->
    <ellipse cx="300" cy="185" rx="92" ry="76" fill="#FFFFFF" stroke="#D8E0DC" stroke-width="3"/>
    <ellipse cx="318" cy="212" rx="52" ry="40" fill="#F1F5F9" opacity="0.85"/>
    <!-- scarf tails (flutter gently) -->
    <g>
      <animateTransform attributeName="transform" type="rotate"
        values="-2.5 372 128;2 372 128;-2.5 372 128" keyTimes="0;0.5;1"
        dur="1.25s" repeatCount="indefinite" calcMode="spline"
        keySplines="0.4 0 0.6 1;0.4 0 0.6 1"/>
      <path d="M368 122 Q330 120 288 136 Q296 147 338 137 Q358 133 373 128 Z" fill="#10B981"/>
      <path d="M368 130 Q332 133 296 151 Q306 161 344 149 Q362 143 374 135 Z" fill="#059669"/>
    </g>
    <!-- neck (outline then core) -->
    <path d="M345 150 C360 118 378 104 404 96" fill="none" stroke="#D8E0DC" stroke-width="38" stroke-linecap="round"/>
    <path d="M345 150 C360 118 378 104 404 96" fill="none" stroke="#FFFFFF" stroke-width="32" stroke-linecap="round"/>
    <!-- scarf band around neck -->
    <path d="M352 133 Q372 119 393 112" fill="none" stroke="#059669" stroke-width="13" stroke-linecap="round"/>
    <path d="M354 130 Q373 118 391 113" fill="none" stroke="#10B981" stroke-width="7" stroke-linecap="round"/>
    <!-- head -->
    <ellipse cx="412" cy="86" rx="33" ry="27" fill="#FFFFFF" stroke="#D8E0DC" stroke-width="3"/>
    <!-- beak: upper mandible + pouch -->
    <path d="M425 80 C456 77 493 84 507 92 C511 95 508 100 502 99 L428 95 Z"
          fill="#F59E0B" stroke="#B45309" stroke-width="2.5" stroke-linejoin="round"/>
    <path d="M502 96 q10 2 6 10 q-4 -6 -10 -6 Z" fill="#D97706" stroke="#B45309" stroke-width="2"/>
    <path d="M427 94 C456 101 491 103 504 98 C499 113 470 121 439 112 C428 109 423 102 427 94 Z"
          fill="#FDBA74" stroke="#D97706" stroke-width="2.5" stroke-linejoin="round"/>
    <path d="M429 95 L503 98" stroke="#B45309" stroke-width="2" fill="none"/>
    <ellipse cx="446" cy="86" rx="3.2" ry="1.6" fill="#92400E"/>
    <!-- eye -->
    <circle cx="414" cy="76" r="6.2" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>
    <circle cx="416.5" cy="76" r="3.1" fill="#1F2937"/>
    <circle cx="418" cy="74.4" r="1.1" fill="#FFFFFF"/>
    <!-- scarf knot -->
    <ellipse cx="374" cy="120" rx="9" ry="7" fill="#047857"/>
    <!-- tapered wing reaching to handlebar grip -->
    <path d="M312 160
             C380 170 452 192 512 210
             Q534 216 547 221
             Q554 224 550 230
             Q546 235 537 231
             L506 222
             C448 207 384 192 326 193
             Q308 191 307 177
             Q306 166 312 160 Z"
          fill="#FFFFFF" stroke="#D8E0DC" stroke-width="3" stroke-linejoin="round"/>
    <path d="M462 197 q24 7 46 17 M468 207 q22 5 42 14 M478 216 q18 3 34 10"
          fill="none" stroke="#CBD5E1" stroke-width="2" stroke-linecap="round"/>
    <circle cx="544" cy="226" r="7" fill="#FFFFFF" stroke="#D8E0DC" stroke-width="2.5"/>
  </g>
</svg>
'''

with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print("written:", OUT, len(svg), "bytes")
