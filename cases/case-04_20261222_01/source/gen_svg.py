import math
from pathlib import Path

OUT = Path(r"./pelican_bicycle.svg")

W, H = 960, 600
RX, RY = 315.0, 430.0   # rear hub
FX, FY = 645.0, 430.0   # front hub
BBX, BBY = 462.0, 438.0 # bottom bracket
LC = 35.0               # crank length
TH0 = math.radians(-20) # initial crank angle (deg for SMIL below)
TH0_DEG = -20.0
L1, L2 = 92.0, 94.0     # feathered thigh, orange shin lengths
N = 60                  # samples per 1s crank revolution


def f(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def dy_bob(t: float) -> float:
    # twice per crank revolution: dips on each power stroke, 10 cycles / 5 s
    return -3.5 * math.cos(4 * math.pi * t)


def ik(hx, hy, ax, ay, l1=L1, l2=L2):
    dx, dy = ax - hx, ay - hy
    d = math.hypot(dx, dy)
    dc = min(max(d, abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3)
    a = (l1 * l1 - l2 * l2 + dc * dc) / (2 * dc)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    ux, uy = dx / d, dy / d
    # knee bends forward (+x)
    kx = hx + a * ux + h * uy
    ky = hy + a * uy - h * ux
    return kx, ky, d


def pedal_pos(t, phase=0.0):
    th = TH0 + 2 * math.pi * t + phase
    return BBX + LC * math.cos(th), BBY + LC * math.sin(th), th


# Precompute 1-second keyframe arrays (61 values, first == last)
T_SAMPLES = [i / N for i in range(N + 1)]

near_thigh_d, near_shin_d = [], []
far_thigh_d, far_shin_d = [], []
pedal_near_xy, pedal_far_xy = [], []
foot_near_xy, foot_far_xy = [], []
foot_near_rot, foot_far_rot = [], []
bob_values = []

d_min_near, d_max_near, d_min_far, d_max_far = 1e9, 0, 1e9, 0

for i, t in enumerate(T_SAMPLES):
    dy = dy_bob(t)
    bob_values.append(f"0 {f(dy)}")

    px, py, th = pedal_pos(t, 0.0)
    ax, ay = px - 4.0, py - 17.0
    hnx, hny = 424.0, 286.0 + dy
    knx, kny, dn = ik(hnx, hny, ax, ay)
    d_min_near, d_max_near = min(d_min_near, dn), max(d_max_near, dn)

    near_shin_d.append(f"M {f(knx)} {f(kny)} L {f(ax)} {f(ay)}")
    near_thigh_d.append(f"M {f(hnx)} {f(hny)} L {f(knx)} {f(kny)}")
    pedal_near_xy.append(f"{f(px)} {f(py)}")
    foot_near_xy.append(f"{f(ax)} {f(ay)}")
    foot_near_rot.append(f(6.0 * math.sin(th - 0.4)))

    fx_, fy_, thf = pedal_pos(t, math.pi)
    afx, afy = fx_ - 4.0, fy_ - 17.0
    hfx, hfy = 408.0, 284.0 + dy
    kfx, kfy, df = ik(hfx, hfy, afx, afy)
    d_min_far, d_max_far = min(d_min_far, df), max(d_max_far, df)

    far_shin_d.append(f"M {f(kfx)} {f(kfy)} L {f(afx)} {f(afy)}")
    far_thigh_d.append(f"M {f(hfx)} {f(hfy)} L {f(kfx)} {f(kfy)}")
    pedal_far_xy.append(f"{f(fx_)} {f(fy_)}")
    foot_far_xy.append(f"{f(afx)} {f(afy)}")
    foot_far_rot.append(f(6.0 * math.sin(thf - 0.4)))

for arr in (near_thigh_d, near_shin_d, far_thigh_d, far_shin_d,
            pedal_near_xy, pedal_far_xy, foot_near_xy, foot_far_xy,
            foot_near_rot, foot_far_rot, bob_values):
    arr[-1] = arr[0]

print(f"Near hip-ankle dist: [{d_min_near:.2f}, {d_max_near:.2f}], max reach {L1+L2:.1f}")
print(f"Far  hip-ankle dist: [{d_min_far:.2f}, {d_max_far:.2f}], max reach {L1+L2:.1f}")
assert d_max_near < L1 + L2 - 4 and d_max_far < L1 + L2 - 4
assert d_min_near > 15 and d_min_far > 15


def anim_d(vals, dur="1s"):
    return f'<animate attributeName="d" values="{";".join(vals)}" dur="{dur}" repeatCount="indefinite" calcMode="linear"/>'


def anim_tr(vals, typ="translate", dur="1s"):
    return f'<animateTransform attributeName="transform" type="{typ}" values="{";".join(vals)}" dur="{dur}" repeatCount="indefinite" calcMode="linear"/>'


# Wing path templates: each item is ('M',(x,y)) or ('C',(x1,y1),(x2,y2),(x,y)) or ('L',(x,y)) or ('Z',)
NEAR_WING_CMDS = [
    ("M", (396, 206)),
    ("C", (430, 193), (486, 203), (530, 225)),
    ("C", (545, 232), (560, 235), (561, 242)),
    ("C", (562, 249), (551, 252), (539, 249)),
    ("C", (530, 249), (525, 255), (514, 252)),
    ("C", (504, 259), (493, 258), (485, 253)),
    ("C", (473, 260), (461, 258), (454, 253)),
    ("C", (439, 259), (416, 257), (398, 248)),
    ("C", (390, 235), (389, 218), (396, 206)),
    ("Z",),
]

FAR_WING_CMDS = [
    ("M", (422, 204)),
    ("C", (454, 196), (502, 206), (534, 223)),
    ("C", (544, 227), (551, 229), (551, 235)),
    ("C", (550, 240), (541, 241), (533, 239)),
    ("C", (510, 238), (478, 236), (448, 231)),
    ("C", (432, 227), (422, 216), (422, 204)),
    ("Z",),
]


def build_wing_values(cmds, x_root, x_grip):
    vals = []
    for t in T_SAMPLES:
        dy = dy_bob(t)
        parts = []
        for cmd in cmds:
            op = cmd[0]
            if op == "Z":
                parts.append("Z")
            else:
                coords = []
                for (x, y) in cmd[1:]:
                    s = min(max((x - x_root) / (x_grip - x_root), 0.0), 1.0)
                    coords.append(f"{f(x)} {f(y - s * dy)}")
                parts.append(op + " " + " ".join(coords))
        vals.append(" ".join(parts))
    vals[-1] = vals[0]
    return vals


near_wing_vals = build_wing_values(NEAR_WING_CMDS, 392.0, 558.0)
far_wing_vals = build_wing_values(FAR_WING_CMDS, 420.0, 546.0)

# Pouch bounce values (1s period, phase-lagged with pedal strokes)
pouch_fill_vals, pouch_line_vals = [], []
for t in T_SAMPLES:
    j = 2.8 * math.sin(4 * math.pi * t - 0.7)
    j2 = 3.8 * math.sin(4 * math.pi * t - 1.1)
    body = (f"M 474 147 C 466 172, 482 {f(204 + j)}, {f(528)} {f(214 + j2)} "
            f"C {f(574)} {f(218 + j2)}, {f(612)} {f(197 + j)}, 634 168")
    pouch_fill_vals.append(body + " Z")
    pouch_line_vals.append(body)
pouch_fill_vals[-1] = pouch_fill_vals[0]
pouch_line_vals[-1] = pouch_line_vals[0]

# Scarf tail: tapered ribbon with S-wave and swallowtail notch (10 cycles per 5 s)
def cubic_pt(p0, p1, p2, p3, u):
    w = 1 - u
    return (
        w*w*w*p0[0] + 3*w*w*u*p1[0] + 3*w*u*u*p2[0] + u*u*u*p3[0],
        w*w*w*p0[1] + 3*w*w*u*p1[1] + 3*w*u*u*p2[1] + u*u*u*p3[1],
    )


def cubic_tan(p0, p1, p2, p3, u):
    w = 1 - u
    dx = 3*w*w*(p1[0]-p0[0]) + 6*w*u*(p2[0]-p1[0]) + 3*u*u*(p3[0]-p2[0])
    dy = 3*w*w*(p1[1]-p0[1]) + 6*w*u*(p2[1]-p1[1]) + 3*u*u*(p3[1]-p2[1])
    L = math.hypot(dx, dy) or 1.0
    return (dx / L, dy / L)


scarf_vals = []
M_SCARF = 26
for t in T_SAMPLES:
    ph = 4 * math.pi * t
    p0 = (424.0, 182.0)
    p1 = (399.0, 165.0 + 11.0 * math.sin(ph))
    p2 = (373.0, 176.0 - 11.0 * math.sin(ph - 0.9))
    p3 = (346.0 + 3.0 * math.cos(ph - 2.2), 157.0 + 11.0 * math.sin(ph - 2.3))
    top_pts, bot_pts = [], []
    for i in range(M_SCARF + 1):
        u = i / M_SCARF
        cx_, cy_ = cubic_pt(p0, p1, p2, p3, u)
        tx, ty = cubic_tan(p0, p1, p2, p3, u)
        nx, ny = -ty, tx
        hw = 8.6 * (1.0 - 0.16 * u)
        top_pts.append((cx_ + hw * nx, cy_ + hw * ny))
        bot_pts.append((cx_ - hw * nx, cy_ - hw * ny))
    tx, ty = cubic_tan(p0, p1, p2, p3, 1.0)
    notch = (p3[0] - 7.5 * tx, p3[1] - 7.5 * ty)
    seq = top_pts + [notch] + list(reversed(bot_pts))
    d_str = "M " + " L ".join(f"{f(x)} {f(y)}" for x, y in seq) + " Z"
    scarf_vals.append(d_str)
scarf_vals[-1] = scarf_vals[0]


# Neck geometry: fill + side-only outlines trimmed to exact torso contour entry
NECK_L = ((449.0, 155.0), (430.0, 182.0), (436.0, 208.0), (414.0, 238.0))
NECK_R = ((476.0, 158.0), (456.0, 182.0), (472.0, 208.0), (452.0, 242.0))


def de_casteljau_seg(seg, t0, t1):
    # extract sub-bezier on [t0, t1]
    def split_left(s, u):
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = s
        p01 = (x0 + u*(x1-x0), y0 + u*(y1-y0))
        p12 = (x1 + u*(x2-x1), y1 + u*(y2-y1))
        p23 = (x2 + u*(x3-x2), y2 + u*(y3-y2))
        p012 = (p01[0] + u*(p12[0]-p01[0]), p01[1] + u*(p12[1]-p01[1]))
        p123 = (p12[0] + u*(p23[0]-p12[0]), p12[1] + u*(p23[1]-p12[1]))
        p0123 = (p012[0] + u*(p123[0]-p012[0]), p012[1] + u*(p123[1]-p012[1]))
        return ((x0, y0), p01, p012, p0123), (p0123, p123, p23, (x3, y3))
    _, right = split_left(seg, t0)
    t_rel = (t1 - t0) / (1 - t0)
    left_part, _ = split_left(right, t_rel)
    return left_part


def subcubic_reverse_d(seg, t0, t1):
    # draws from t1 back to t0 (useful so stroke ends at body junction cleanly either way)
    (a0, a1, a2, a3) = de_casteljau_seg(seg, t0, t1)
    return f"M {f(a3[0])} {f(a3[1])} C {f(a2[0])} {f(a2[1])}, {f(a1[0])} {f(a1[1])}, {f(a0[0])} {f(a0[1])}"


# Body outline dense polygon for point-in-polygon tests
body_poly = []
body_segs = [
    ((318, 252), (316, 214), (340, 188), (376, 184)),
    ((376, 184), (412, 180), (444, 190), (458, 214)),
    ((458, 214), (472, 238), (464, 270), (446, 288)),
    ((446, 288), (428, 304), (388, 304), (366, 294)),
    ((366, 294), (340, 286), (324, 274), (318, 252)),
]
for sgm in body_segs:
    for i in range(40):
        body_poly.append(cubic_pt(*sgm, i / 40.0))


def inside_poly(x, y):
    inside = False
    n = len(body_poly)
    j = n - 1
    for i in range(n):
        xi, yi = body_poly[i]
        xj, yj = body_poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def entry_t(seg):
    prev_t = 0.0
    for i in range(1, 2001):
        t = i / 2000.0
        x, y = cubic_pt(*seg, t)
        if inside_poly(x, y):
            # binary refine between prev_t (outside) and t (inside)
            lo, hi = prev_t, t
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                mx, my = cubic_pt(*seg, mid)
                if inside_poly(mx, my):
                    hi = mid
                else:
                    lo = mid
            return hi
        prev_t = t
    raise RuntimeError("Neck edge never enters torso")


tL = entry_t(NECK_L)
tR = entry_t(NECK_R)
neck_fill_d = (
    f"M {f(NECK_L[0][0])} {f(NECK_L[0][1])} "
    f"C {f(NECK_L[1][0])} {f(NECK_L[1][1])}, {f(NECK_L[2][0])} {f(NECK_L[2][1])}, {f(NECK_L[3][0])} {f(NECK_L[3][1])} "
    f"L {f(NECK_R[3][0])} {f(NECK_R[3][1])} "
    f"C {f(NECK_R[2][0])} {f(NECK_R[2][1])}, {f(NECK_R[1][0])} {f(NECK_R[1][1])}, {f(NECK_R[0][0])} {f(NECK_R[0][1])} Z"
)
neck_left_d = subcubic_reverse_d(NECK_L, 0.0, tL)
neck_right_d = subcubic_reverse_d(NECK_R, 0.0, tR)
print(f"Neck entry t: left={tL:.4f}, right={tR:.4f}")

# Chain geometry (external tangents between rear cog r=11 and chainring r=28)
R_COG, R_CHAIN = 11.0, 28.0
dx, dy = BBX - RX, BBY - RY
D = math.hypot(dx, dy)
ux, uy = dx / D, dy / D
px_, py_ = -uy, ux
k = (R_COG - R_CHAIN) / D
s = math.sqrt(1 - k * k)
cands = []
for sign in (1, -1):
    nx = k * ux + sign * s * px_
    ny = k * uy + sign * s * py_
    cands.append((nx, ny))
cands.sort(key=lambda n: n[1])
ntop, nbot = cands[0], cands[1]
t1top = (RX + R_COG * ntop[0], RY + R_COG * ntop[1])
t2top = (BBX + R_CHAIN * ntop[0], BBY + R_CHAIN * ntop[1])
t1bot = (RX + R_COG * nbot[0], RY + R_COG * nbot[1])
t2bot = (BBX + R_CHAIN * nbot[0], BBY + R_CHAIN * nbot[1])
chain_d = (
    f"M {f(t1top[0])} {f(t1top[1])} L {f(t2top[0])} {f(t2top[1])} "
    f"A {f(R_CHAIN)} {f(R_CHAIN)} 0 0 1 {f(t2bot[0])} {f(t2bot[1])} "
    f"L {f(t1bot[0])} {f(t1bot[1])} "
    f"A {f(R_COG)} {f(R_COG)} 0 0 1 {f(t1top[0])} {f(t1top[1])} Z"
)
chain_circ = 2 * math.pi * R_CHAIN
dash_period = chain_circ / 28.0
dash_on = 3.8
dash_off = dash_period - dash_on


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


def wheel_svg(wid, cx, cy, phase_deg):
    parts = [f'<g id="{wid}">']
    # tire, sidewall, rim (static rings)
    parts.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="85" fill="none" stroke="#1E293B" stroke-width="11"/>')
    parts.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="80" fill="none" stroke="#F3E9D2" stroke-width="6"/>')
    parts.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="76.5" fill="none" stroke="#94A3B8" stroke-width="4"/>')
    # rotating spokes + valve + reflector + sidewall accent (2 rev/s, phase-locked to crank 2:1)
    parts.append(f'<g id="{wid}-rot">')
    parts.append(
        f'<animateTransform attributeName="transform" type="rotate" '
        f'from="{f(phase_deg)} {f(cx)} {f(cy)}" to="{f(phase_deg + 360)} {f(cx)} {f(cy)}" '
        f'dur="0.5s" repeatCount="indefinite"/>'
    )
    for k in range(8):
        a = math.radians(k * 45)
        x1, y1 = cx + 10 * math.cos(a), cy + 10 * math.sin(a)
        x2, y2 = cx + 75 * math.cos(a), cy + 75 * math.sin(a)
        parts.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="#CBD5E1" stroke-width="2.4"/>')
    # amber spoke reflector
    rx, ry = polar(cx, cy, 58, 40)
    parts.append(
        f'<g transform="translate({f(rx)} {f(ry)}) rotate(40)">'
        f'<rect x="-7" y="-4" width="14" height="8" rx="3.5" fill="#F59E0B" stroke="#B45309" stroke-width="1.2"/>'
        f'</g>'
    )
    # valve stem
    vx1, vy1 = polar(cx, cy, 75, 215)
    vx2, vy2 = polar(cx, cy, 62, 215)
    parts.append(f'<line x1="{f(vx1)}" y1="{f(vy1)}" x2="{f(vx2)}" y2="{f(vy2)}" stroke="#475569" stroke-width="3.5" stroke-linecap="round"/>')
    # emerald sidewall accent arc (makes 2 rev/s rotation easy to follow)
    a1, a2 = polar(cx, cy, 80, 112), polar(cx, cy, 80, 132)
    parts.append(
        f'<path d="M {f(a1[0])} {f(a1[1])} A 80 80 0 0 1 {f(a2[0])} {f(a2[1])}" '
        f'fill="none" stroke="#10B981" stroke-width="6" stroke-linecap="round"/>'
    )
    parts.append('</g>')
    # rim inner highlight & hub
    parts.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="75.5" fill="none" stroke="#E2E8F0" stroke-width="1.4"/>')
    parts.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="11" fill="#E2E8F0" stroke="#475569" stroke-width="2.5"/>')
    parts.append('</g>')
    return "\n".join(parts)


def fender_svg(cx, cy, a_start, a_end, stay_angles):
    p0 = polar(cx, cy, 99, a_start)
    p1 = polar(cx, cy, 99, a_end)
    arc = f"M {f(p0[0])} {f(p0[1])} A 99 99 0 0 1 {f(p1[0])} {f(p1[1])}"
    out = []
    for a in stay_angles:
        sx, sy = polar(cx, cy, 97, a)
        out.append(f'<line x1="{f(cx)}" y1="{f(cy)}" x2="{f(sx)}" y2="{f(sy)}" stroke="#94A3B8" stroke-width="2.2"/>')
    out.append(f'<path d="{arc}" fill="none" stroke="#047857" stroke-width="13" stroke-linecap="round"/>')
    out.append(f'<path d="{arc}" fill="none" stroke="#10B981" stroke-width="9" stroke-linecap="round"/>')
    return "\n".join(out)


# Body path pieces (reused for exact belly overlap)
seg_rump = "C 340 286, 324 274, 318 252"
seg_belly_rev = "C 388 304, 428 304, 446 288"
body_d = (
    "M 318 252 "
    "C 316 214, 340 188, 376 184 "
    "C 412 180, 444 190, 458 214 "
    "C 472 238, 464 270, 446 288 "
    "C 428 304, 388 304, 366 294 "
    + seg_rump + " Z"
)
belly_overlay_fill_d = (
    "M 378 266 L 466 266 L 466 272 L 446 288 "
    "C 428 304, 388 304, 366 294 "
    "C 358 291, 352 289, 348 287 "
    "C 362 282, 372 274, 378 266 Z"
)
belly_overlay_stroke_d = "M 350 288 C 356 290, 361 292, 366 294 C 388 304, 428 304, 446 288"
# Use exact reverse of seg_rump portion + exact reverse belly curve:
# reverse of (366,294)->(348,287) portion: compute point on seg_rump for clean exact overlap
# Simpler: draw exact reversed belly curve from (366,294) to (446,288) with round cap,
# and exact reversed rump curve portion is unnecessary if round cap sits on existing joint.
belly_overlay_stroke_d = "M 366 294 " + seg_belly_rev

bob_anim = anim_tr(bob_values, "translate", "1s")

svg_parts = []
svg_parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title desc">
<title id="title">鹈鹕侧身骑自行车 — 5 秒无缝循环动画</title>
<desc id="desc">纯 SVG SMIL 动画：一只戴绿色围巾的白鹈鹕侧身骑着绿色自行车，双脚交替踩踏，曲柄、链条与车轮按传动比同步转动。镜头固定，无任何外部图片。</desc>
<defs>
  <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#F8FAFC"/>
    <stop offset="100%" stop-color="#EFF6F3"/>
  </linearGradient>
  <linearGradient id="pouchGrad" x1="0.2" y1="0" x2="0.6" y2="1">
    <stop offset="0%" stop-color="#FDBA74"/>
    <stop offset="65%" stop-color="#FB923C"/>
    <stop offset="100%" stop-color="#F97316"/>
  </linearGradient>
  <linearGradient id="billGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#FCD34D"/>
    <stop offset="100%" stop-color="#FBBF24"/>
  </linearGradient>
  <clipPath id="torsoClip">
    <path d="{body_d}"/>
  </clipPath>
  <g id="pelicanTorso">
    <path d="{body_d}" fill="#FFFDF7" stroke="#C9C2B4" stroke-width="2" stroke-linejoin="round"/>
    <path d="M 338 214 C 346 199, 364 191, 386 190 C 370 196, 354 204, 346 218 Z" fill="#F3EDE0"/>
    <path d="M 340 258 C 348 262, 358 263, 366 261" fill="none" stroke="#E5DECF" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 346 270 C 354 274, 363 275, 371 272" fill="none" stroke="#E5DECF" stroke-width="1.8" stroke-linecap="round"/>
  </g>
</defs>''')

# 1. Background (static -> fixed camera)
svg_parts.append('''
<g id="background">
  <rect x="0" y="0" width="960" height="600" fill="url(#skyGrad)"/>
  <circle cx="142" cy="108" r="42" fill="#FEF9C3" opacity="0.85"/>
  <path d="M 104 156 Q 104 137 123 137 Q 129 119 151 119 Q 174 117 180 135 Q 200 133 204 149 Q 205 158 192 158 L 112 158 Q 104 158 104 156 Z" fill="#FFFFFF" opacity="0.95"/>
  <path d="M 748 124 Q 748 109 763 109 Q 769 94 788 94 Q 807 94 813 108 Q 830 106 834 119 Q 835 127 824 127 L 756 127 Q 748 127 748 124 Z" fill="#FFFFFF" opacity="0.95"/>
  <path d="M 0 521 L 0 476 C 90 450, 170 454, 250 478 C 330 502, 430 458, 540 464 C 660 470, 740 442, 850 458 C 900 466, 935 474, 960 472 L 960 521 Z" fill="#E6F4EC"/>
  <path d="M 0 521 L 0 500 C 140 486, 260 494, 390 504 C 540 514, 700 488, 960 498 L 960 521 Z" fill="#DCF0E4"/>
  <g fill="#CDE9D8">
    <circle cx="82" cy="497" r="14"/>
    <circle cx="98" cy="493" r="18"/>
    <circle cx="116" cy="499" r="12"/>
    <circle cx="864" cy="495" r="15"/>
    <circle cx="882" cy="491" r="18"/>
    <circle cx="899" cy="498" r="12"/>
  </g>
  <rect x="0" y="521" width="960" height="79" fill="#F1F5F3"/>
  <line x1="0" y1="521" x2="960" y2="521" stroke="#D6E0DA" stroke-width="2"/>
  <ellipse cx="480" cy="524" rx="205" ry="11" fill="#1E293B" opacity="0.06"/>
  <ellipse cx="315" cy="522.5" rx="44" ry="6.5" fill="#1E293B" opacity="0.10"/>
  <ellipse cx="645" cy="522.5" rx="44" ry="6.5" fill="#1E293B" opacity="0.10"/>
</g>''')

# 2-5. Far side drivetrain & leg (behind frame/body)
svg_parts.append(f'''
<g id="crank-far">
  <animateTransform attributeName="transform" type="rotate" from="{TH0_DEG + 180} {f(BBX)} {f(BBY)}" to="{TH0_DEG + 540} {f(BBX)} {f(BBY)}" dur="1s" repeatCount="indefinite"/>
  <line x1="{f(BBX)}" y1="{f(BBY)}" x2="{f(BBX + LC)}" y2="{f(BBY)}" stroke="#1E293B" stroke-width="11" stroke-linecap="round"/>
  <line x1="{f(BBX)}" y1="{f(BBY)}" x2="{f(BBX + LC)}" y2="{f(BBY)}" stroke="#334155" stroke-width="7" stroke-linecap="round"/>
</g>''')


def leg_group(gid, shin_d_vals, thigh_d_vals, shin_out, shin_in, thigh_out, thigh_in, thigh_w_out, thigh_w_in):
    sd = anim_d(shin_d_vals)
    td = anim_d(thigh_d_vals)
    return f'''<g id="{gid}">
  <path d="{shin_d_vals[0]}" fill="none" stroke="{shin_out}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round">{sd}</path>
  <path d="{shin_d_vals[0]}" fill="none" stroke="{shin_in}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">{sd}</path>
  <path d="{thigh_d_vals[0]}" fill="none" stroke="{thigh_out}" stroke-width="{thigh_w_out}" stroke-linecap="round">{td}</path>
  <path d="{thigh_d_vals[0]}" fill="none" stroke="{thigh_in}" stroke-width="{thigh_w_in}" stroke-linecap="round">{td}</path>
</g>'''


def foot_inner(foot_fill, foot_stroke, web_stroke):
    return f'''
    <path d="M -7 -6 C 0 -10, 8 -6, 13 0 C 22 2, 32 5, 34 10 C 32 13, 28 12, 25.5 11 C 23 13, 19 13, 16.5 11 C 13 13, 8 13, 5 12 L -10 12 C -14 10, -13 1, -7 -6 Z" fill="{foot_fill}" stroke="{foot_stroke}" stroke-width="2" stroke-linejoin="round"/>
    <path d="M 12 3 L 25.5 10.5 M 10 7 L 16.5 11" fill="none" stroke="{web_stroke}" stroke-width="1.3" stroke-linecap="round"/>'''


def pedal_inner(reflector):
    return f'''
    <rect x="-21" y="-5" width="42" height="10" rx="3.5" fill="#1E293B" stroke="#0F172A" stroke-width="1.5"/>
    <line x1="-15" y1="-2.5" x2="10" y2="-2.5" stroke="#475569" stroke-width="1.6" stroke-linecap="round"/>
    <rect x="12" y="-3.5" width="5.5" height="7" rx="1.5" fill="{reflector}"/>'''


svg_parts.append(leg_group("leg-far", far_shin_d, far_thigh_d, "#B45309", "#EA580C", "#B7AC99", "#E9E1D0", 25, 21))

svg_parts.append(f'''
<g id="pedal-far">
  {anim_tr(pedal_far_xy, "translate", "1s")}
  {pedal_inner("#D97706")}
</g>
<g id="foot-far">
  {anim_tr(foot_far_xy, "translate", "1s")}
  <g>
    {anim_tr(foot_far_rot, "rotate", "1s")}
    {foot_inner("#F28C3C", "#B45309", "#C2410C")}
  </g>
</g>''')

# 6. Wheels & fenders
svg_parts.append('<g id="wheels">')
svg_parts.append(wheel_svg("wheel-rear", RX, RY, 2 * TH0_DEG))
svg_parts.append(wheel_svg("wheel-front", FX, FY, 2 * TH0_DEG))
svg_parts.append('</g>')
svg_parts.append('<g id="fenders">')
svg_parts.append(fender_svg(RX, RY, 178, 322, (200, 296)))
svg_parts.append(fender_svg(FX, FY, 208, 346, (216, 330)))
svg_parts.append('</g>')

# 7. Chain & rear cog
svg_parts.append(f'''
<g id="chain">
  <circle cx="{f(RX)}" cy="{f(RY)}" r="11.5" fill="#64748B" stroke="#334155" stroke-width="2"/>
  <path d="{chain_d}" fill="none" stroke="#334155" stroke-width="5.2" stroke-linejoin="round"/>
  <path d="{chain_d}" fill="none" stroke="#CBD5E1" stroke-width="2.2" stroke-dasharray="{f(dash_on)} {f(dash_off)}" stroke-linecap="round">
    <animate attributeName="stroke-dashoffset" from="0" to="-{f(chain_circ)}" dur="1s" repeatCount="indefinite" calcMode="linear"/>
  </path>
</g>''')

# 8. Frame, saddle, handlebars
frame_main = "M 462 438 L 420 324 M 420 324 L 590 280 M 462 438 L 608 333 M 588 274 L 610 340"
frame_stays = "M 462 438 L 315 430 M 420 324 L 315 430"
svg_parts.append(f'''
<g id="bicycle-frame">
  <line x1="420" y1="324" x2="412" y2="294" stroke="#475569" stroke-width="9" stroke-linecap="round"/>
  <line x1="420" y1="324" x2="412" y2="294" stroke="#CBD5E1" stroke-width="5" stroke-linecap="round"/>
  <path d="{frame_stays}" fill="none" stroke="#047857" stroke-width="11.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="{frame_stays}" fill="none" stroke="#10B981" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M 610 340 C 618 378, 632 408, 645 430" fill="none" stroke="#047857" stroke-width="13" stroke-linecap="round"/>
  <path d="M 610 340 C 618 378, 632 408, 645 430" fill="none" stroke="#10B981" stroke-width="9" stroke-linecap="round"/>
  <path d="{frame_main}" fill="none" stroke="#047857" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="{frame_main}" fill="none" stroke="#10B981" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M 468 432 L 604 335 M 426 320 L 584 278" fill="none" stroke="#6EE7B7" stroke-width="2.2" stroke-linecap="round" opacity="0.85"/>
  <circle cx="{f(BBX)}" cy="{f(BBY)}" r="12" fill="#059669" stroke="#047857" stroke-width="2"/>
  <path d="M 380 288 C 384 282, 404 281, 422 283 C 432 284, 440 286, 440 290 C 439 294, 426 295, 412 295 C 396 295, 378 294, 380 288 Z" fill="#334155" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"/>
  <line x1="588" y1="276" x2="594" y2="250" stroke="#475569" stroke-width="9" stroke-linecap="round"/>
  <line x1="588" y1="276" x2="594" y2="250" stroke="#CBD5E1" stroke-width="5" stroke-linecap="round"/>
  <path d="M 593 248 C 590 239, 570 236, 548 236" fill="none" stroke="#475569" stroke-width="6" stroke-linecap="round"/>
  <line x1="558" y1="232" x2="542" y2="238" stroke="#1E293B" stroke-width="11" stroke-linecap="round"/>
  <path d="M 596 250 C 596 233, 582 231, 558 246" fill="none" stroke="#475569" stroke-width="7" stroke-linecap="round"/>
  <path d="M 596 250 C 596 233, 582 231, 558 246" fill="none" stroke="#94A3B8" stroke-width="3.5" stroke-linecap="round"/>
  <line x1="571" y1="239" x2="549" y2="250" stroke="#1E293B" stroke-width="12" stroke-linecap="round"/>
</g>''')

# Axle nuts over stays/fork
svg_parts.append(f'''
<g id="axles">
  <circle cx="{f(RX)}" cy="{f(RY)}" r="5.5" fill="#475569"/>
  <circle cx="{f(FX)}" cy="{f(FY)}" r="5.5" fill="#475569"/>
</g>''')

# 9. Chainring & near crank arm
spokes_spider = []
for k in range(5):
    a = math.radians(k * 72 - 90)
    x1, y1 = BBX + 9 * math.cos(a), BBY + 9 * math.sin(a)
    x2, y2 = BBX + 25 * math.cos(a), BBY + 25 * math.sin(a)
    bx, by = BBX + 19 * math.cos(a), BBY + 19 * math.sin(a)
    spokes_spider.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="#64748B" stroke-width="6.5" stroke-linecap="round"/>')
    spokes_spider.append(f'<circle cx="{f(bx)}" cy="{f(by)}" r="2.1" fill="#E2E8F0"/>')

svg_parts.append(f'''
<g id="chainring">
  <animateTransform attributeName="transform" type="rotate" from="{TH0_DEG} {f(BBX)} {f(BBY)}" to="{TH0_DEG + 360} {f(BBX)} {f(BBY)}" dur="1s" repeatCount="indefinite"/>
  <circle cx="{f(BBX)}" cy="{f(BBY)}" r="26.5" fill="none" stroke="#334155" stroke-width="7"/>
  <circle cx="{f(BBX)}" cy="{f(BBY)}" r="26.5" fill="none" stroke="#94A3B8" stroke-width="3.5"/>
  {''.join(spokes_spider)}
  <circle cx="{f(BBX)}" cy="{f(BBY)}" r="10.5" fill="#64748B" stroke="#334155" stroke-width="2"/>
</g>
<g id="crank-near">
  <animateTransform attributeName="transform" type="rotate" from="{TH0_DEG} {f(BBX)} {f(BBY)}" to="{TH0_DEG + 360} {f(BBX)} {f(BBY)}" dur="1s" repeatCount="indefinite"/>
  <line x1="{f(BBX)}" y1="{f(BBY)}" x2="{f(BBX + LC)}" y2="{f(BBY)}" stroke="#1E293B" stroke-width="12" stroke-linecap="round"/>
  <line x1="{f(BBX)}" y1="{f(BBY)}" x2="{f(BBX + LC)}" y2="{f(BBY)}" stroke="#475569" stroke-width="7.5" stroke-linecap="round"/>
</g>''')

# 10. Far wing (pinned tip on far grip)
svg_parts.append(f'''
<g id="far-wing-bob">
  {bob_anim}
  <path d="{far_wing_vals[0]}" fill="#EFE9DC" stroke="#C9C2B4" stroke-width="2" stroke-linejoin="round">{anim_d(far_wing_vals)}</path>
</g>''')

# 11. Upper body bob group: scarf tail, neck, torso, collar, head, near wing
head_anim = ('<animateTransform attributeName="transform" type="rotate" '
             'values="-2 458 160;2 458 160;-2 458 160" keyTimes="0;0.5;1" '
             'calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" '
             'dur="1s" repeatCount="indefinite"/>')
tail_anim = ('<animateTransform attributeName="transform" type="rotate" '
             'values="-4;5;-4" keyTimes="0;0.5;1" '
             'calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" '
             'dur="0.5s" repeatCount="indefinite"/>')
blink_anim = ('<animateTransform attributeName="transform" type="scale" '
              'values="1 1;1 1;1 0.12;1 0.12;1 1;1 1" '
              'keyTimes="0;0.428;0.436;0.444;0.452;1" dur="5s" repeatCount="indefinite"/>')

svg_parts.append(f'''
<g id="pelican-upper">
  {bob_anim}
  <g transform="translate(326 258)">
    <g>
      {tail_anim}
      <path d="M 0 -6 C -16 -6, -36 -2, -50 6 C -38 12, -16 14, 2 10 Z" fill="#F3EDE0" stroke="#C9C2B4" stroke-width="2" stroke-linejoin="round"/>
      <path d="M 2 -14 C -16 -20, -38 -22, -52 -16 C -40 -6, -18 -2, 2 0 Z" fill="#FFFDF7" stroke="#C9C2B4" stroke-width="2" stroke-linejoin="round"/>
      <path d="M 4 -12 C -14 -16, -34 -12, -46 -4 C -32 4, -12 6, 4 4 Z" fill="#FFFDF7" stroke="#C9C2B4" stroke-width="2" stroke-linejoin="round"/>
    </g>
  </g>
  <use href="#pelicanTorso" xlink:href="#pelicanTorso"/>
  <path d="{neck_fill_d}" fill="#FFFDF7"/>
  <path d="{neck_left_d}" fill="none" stroke="#C9C2B4" stroke-width="2" stroke-linecap="round"/>
  <path d="{neck_right_d}" fill="none" stroke="#C9C2B4" stroke-width="2" stroke-linecap="round"/>
  <g id="head">
    {head_anim}
    <path d="M 452 118 C 442 108, 434 106, 428 106 C 433 113, 435 117, 438 121 C 430 118, 422 119, 418 122 C 427 126, 436 130, 446 132 Z" fill="#FFFDF7" stroke="#C9C2B4" stroke-width="2" stroke-linejoin="round"/>
    <ellipse cx="472" cy="140" rx="30" ry="26" fill="#FFFDF7" stroke="#C9C2B4" stroke-width="2"/>
    <path d="M 448 127 C 454 119, 470 117, 486 120 C 476 123, 462 125, 448 127 Z" fill="#FEF3C7"/>
    <path d="{pouch_fill_vals[0]}" fill="url(#pouchGrad)">{anim_d(pouch_fill_vals)}</path>
    <path d="{pouch_line_vals[0]}" fill="none" stroke="#EA580C" stroke-width="2" stroke-linecap="round">{anim_d(pouch_line_vals)}</path>
    <path d="M 490 122 C 534 121, 592 138, 635 159 C 643 163, 645 171, 637 177 L 630 170 C 588 159, 534 151, 490 150 C 485 141, 485 130, 490 122 Z" fill="url(#billGrad)" stroke="#D97706" stroke-width="2" stroke-linejoin="round"/>
    <path d="M 624 155 L 635 159 C 643 163, 645 171, 637 177 L 630 170 Z" fill="#F97316" stroke="#D97706" stroke-width="1.5" stroke-linejoin="round"/>
    <path d="M 500 127 C 538 127, 588 141, 622 157" fill="none" stroke="#FEF08A" stroke-width="3" stroke-linecap="round" opacity="0.85"/>
    <path d="M 494 138 C 536 138, 586 149, 624 163" fill="none" stroke="#F59E0B" stroke-width="1.5" stroke-linecap="round"/>
    <path d="M 474 147 C 522 149, 584 158, 630 169" fill="none" stroke="#C2410C" stroke-width="1.8" stroke-linecap="round"/>
    <ellipse cx="476" cy="144" rx="6" ry="3.6" fill="#FED7AA" opacity="0.45"/>
    <circle cx="478" cy="131" r="8.5" fill="#FEF08A" stroke="#EAB308" stroke-width="1"/>
    <g transform="translate(478 131)">
      <g>
        {blink_anim}
        <circle cx="0" cy="0" r="4.5" fill="#1E293B"/>
        <circle cx="-1.3" cy="-1.5" r="1.6" fill="#FFFFFF"/>
      </g>
    </g>
    <path d="M 471 121 Q 478 118 485 121" fill="none" stroke="#C9C2B4" stroke-width="1.5" stroke-linecap="round"/>
  </g>
  <path d="{scarf_vals[0]}" fill="#10B981" stroke="#047857" stroke-width="2" stroke-linejoin="round">{anim_d(scarf_vals)}</path>
  <path d="M 426 174 C 437 178, 455 179, 468 176 L 470 188 C 456 192, 436 190, 424 185 Z" fill="#10B981" stroke="#047857" stroke-width="2" stroke-linejoin="round"/>
  <ellipse cx="425" cy="182" rx="7" ry="9" transform="rotate(-14 425 182)" fill="#059669" stroke="#047857" stroke-width="2"/>
  <g id="near-wing">
    <path d="{near_wing_vals[0]}" fill="#FFFDF7" stroke="#C9C2B4" stroke-width="2" stroke-linejoin="round">{anim_d(near_wing_vals)}</path>
    <path d="M 418 224 C 448 222, 482 229, 508 238" fill="none" stroke="#E5DECF" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M 414 238 C 440 238, 468 243, 492 248" fill="none" stroke="#E5DECF" stroke-width="1.8" stroke-linecap="round"/>
  </g>
</g>''')

# 12-13. Near leg + belly overlap cover (bobbing with body)
svg_parts.append(leg_group("leg-near", near_shin_d, near_thigh_d, "#C2410C", "#F97316", "#C9C2B4", "#FFFDF7", 29, 25))
svg_parts.append(f'''
<g id="belly-overlap">
  {bob_anim}
  <g clip-path="url(#torsoClip)">
    <rect x="340" y="266" width="150" height="50" fill="#FFFDF7"/>
  </g>
  <path d="{belly_overlay_stroke_d}" fill="none" stroke="#C9C2B4" stroke-width="2" stroke-linecap="round"/>
</g>''')

# 14-15. Near pedal & near foot
svg_parts.append(f'''
<g id="pedal-near">
  {anim_tr(pedal_near_xy, "translate", "1s")}
  {pedal_inner("#FBBF24")}
</g>
<g id="foot-near">
  {anim_tr(foot_near_xy, "translate", "1s")}
  <g>
    {anim_tr(foot_near_rot, "rotate", "1s")}
    {foot_inner("#FB923C", "#C2410C", "#EA580C")}
  </g>
</g>''')

svg_parts.append('</svg>')

content = "\n".join(svg_parts)
OUT.write_text(content, encoding="utf-8")
print(f"Wrote {OUT} ({len(content)/1024:.1f} KB)")

# XML well-formedness check
import xml.etree.ElementTree as ET
root = ET.fromstring(content)
ns = "{http://www.w3.org/2000/svg}"
for tag in ("image", "script", "foreignObject"):
    assert root.findall(f".//{ns}{tag}") == [], f"Unexpected {tag}"
for el in root.iter():
    for k, v in el.attrib.items():
        if k.endswith("href"):
            assert v.startswith("#"), f"External href {v}"
        if "://" in v:
            assert v.startswith("#"), f"External URL in {k}={v}"
durs = set()
for el in root.iter():
    if el.tag in (f"{ns}animate", f"{ns}animateTransform"):
        d = float(el.attrib["dur"][:-1])
        assert abs(5.0 / d - round(5.0 / d)) < 1e-9, f"dur {d} does not divide 5s"
        durs.add(d)
        if "values" in el.attrib:
            vals = el.attrib["values"].split(";")
            assert vals[0] == vals[-1], f"Non-closing values on {el.tag}: {vals[0]} != {vals[-1]}"
print("XML & loop constraints OK. Durations (s):", sorted(durs))
