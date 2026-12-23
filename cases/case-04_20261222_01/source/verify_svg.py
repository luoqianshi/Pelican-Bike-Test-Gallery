import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops

WORK = Path(r".\pelican_svg_work")
SVG = Path(r"./pelican_bicycle.svg")
SHOTS = WORK / "shots"
SHOTS.mkdir(exist_ok=True)

JS_CHECK = r"""
(times) => {
  const svg = document.querySelector('svg');
  svg.pauseAnimations();
  const results = [];
  const q = id => document.getElementById(id);
  const pt = (x, y, m) => {
    const p = new DOMPoint(x, y).matrixTransform(m);
    return {x: p.x, y: p.y};
  };
  const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  for (const t of times) {
    svg.setCurrentTime(t);
    const cn = q('crank-near'), cf = q('crank-far');
    const wr = q('wheel-rear-rot'), wf = q('wheel-front-rot');
    const ang = g => g.transform.animVal.getItem(0).angle;
    const pn = pt(0, 0, q('pedal-near').getCTM());
    const pf = pt(0, 0, q('pedal-far').getCTM());
    const fn = pt(0, 0, q('foot-near').getCTM());
    const ff = pt(0, 0, q('foot-far').getCTM());
    const cnTip = pt(497, 438, cn.getCTM());
    const cfTip = pt(497, 438, cf.getCTM());
    // shin & thigh are 2-point straight paths
    const nearPaths = q('leg-near').querySelectorAll('path');
    const farPaths = q('leg-far').querySelectorAll('path');
    const shinN = nearPaths[1], thighN = nearPaths[3];
    const shinF = farPaths[1], thighF = farPaths[3];
    const kN = shinN.getPointAtLength(0);
    const aN = shinN.getPointAtLength(shinN.getTotalLength());
    const hN = thighN.getPointAtLength(0);
    const kN2 = thighN.getPointAtLength(thighN.getTotalLength());
    const kF = shinF.getPointAtLength(0);
    const aF = shinF.getPointAtLength(shinF.getTotalLength());
    const hF = thighF.getPointAtLength(0);
    results.push({
      t,
      crankN: ((ang(cn) % 360) + 360) % 360,
      crankF: ((ang(cf) % 360) + 360) % 360,
      wheelR: ((ang(wr) % 360) + 360) % 360,
      crankTipErr: dist(cnTip, pn),
      farCrankTipErr: dist(cfTip, pf),
      anklePedalDxN: fn.x - pn.x, anklePedalDyN: fn.y - pn.y,
      anklePedalDxF: ff.x - pf.x, anklePedalDyF: ff.y - pf.y,
      thighLenN: thighN.getTotalLength(), shinLenN: shinN.getTotalLength(),
      thighLenF: thighF.getTotalLength(), shinLenF: shinF.getTotalLength(),
      kneeMismatchN: dist({x:kN.x,y:kN.y},{x:kN2.x,y:kN2.y}),
      hipToAnkleViaPathsN: dist({x:hN.x,y:hN.y},{x:aN.x,y:aN.y}),
      ankleMatchN: dist({x:aN.x,y:aN.y}, fn),
      ankleMatchF: dist({x:aF.x,y:aF.y}, ff),
      hipYn: hN.y, hipYf: hF.y,
      pedalYN: pn.y, pedalYF: pf.y,
      pedalFlatN: Math.abs(q('pedal-near').getCTM().b) + Math.abs(q('pedal-near').getCTM().c),
    });
  }
  return results;
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(viewport={"width": 960, "height": 600}, device_scale_factor=2)
    page.goto(SVG.as_uri())
    page.wait_for_timeout(200)
    times = [round(i * 0.025, 4) for i in range(200)] + [0.0, 5.0]
    data = page.evaluate(JS_CHECK, times)

    max_tip_err = max(d["crankTipErr"] for d in data)
    max_fartip_err = max(d["farCrankTipErr"] for d in data)
    max_ankle_match = max(max(d["ankleMatchN"], d["ankleMatchF"]) for d in data)
    max_leg_err = max(abs(d["thighLenN"] - 92) for d in data)
    max_shin_err = max(abs(d["shinLenN"] - 94) for d in data)
    max_knee_mm = max(d["kneeMismatchN"] for d in data)
    max_flat = max(d["pedalFlatN"] for d in data)
    # phase lock: crankN angle should be (-20 + 360*t) mod 360
    crank_phase_err = 0.0
    wheel_phase_err = 0.0
    for d in data:
        t = d["t"]
        exp_c = (-20.0 + 360.0 * t) % 360.0
        exp_w = (2 * (-20.0 + 360.0 * t)) % 360.0
        dc = (d["crankN"] - exp_c + 180) % 360 - 180
        dw = (d["wheelR"] - exp_w + 180) % 360 - 180
        crank_phase_err = max(crank_phase_err, abs(dc))
        wheel_phase_err = max(wheel_phase_err, abs(dw))

    # alternating: correlation between near pedal Y and far pedal Y (negative => opposite phase)
    ds = [d["pedalYN"] for d in data[:200]]
    df = [d["pedalYF"] for d in data[:200]]
    mn, mf = sum(ds)/len(ds), sum(df)/len(df)
    cov = sum((a-mn)*(c-mf) for a, c in zip(ds, df))
    var = (sum((a-mn)**2 for a in ds) * sum((c-mf)**2 for c in df)) ** 0.5
    corr = cov / var

    # hip bob consistency
    hip_diffs = [abs(d["hipYn"] - d["hipYf"]) for d in data]
    print(json.dumps({
        "max_near_crank_tip_err_px": round(max_tip_err, 4),
        "max_far_crank_tip_err_px": round(max_fartip_err, 4),
        "max_ankle_to_foot_err_px": round(max_ankle_match, 4),
        "max_thigh_len_err_px": round(max_leg_err, 4),
        "max_shin_len_err_px": round(max_shin_err, 4),
        "max_knee_joint_mismatch_px": round(max_knee_mm, 4),
        "max_pedal_tilt_ctm": round(max_flat, 6),
        "max_crank_phase_err_deg": round(crank_phase_err, 4),
        "max_wheel_phase_err_deg": round(wheel_phase_err, 4),
        "pedal_Y_correlation_near_vs_far": round(corr, 4),
        "hip_vertical_offset_consistency_px": [round(min(hip_diffs), 3), round(max(hip_diffs), 3)],
    }, indent=2, ensure_ascii=False))

    def shot_at(t, name):
        page.evaluate("""(t) => {
            const svg = document.querySelector('svg');
            svg.pauseAnimations();
            svg.setCurrentTime(t);
        }""", t)
        page.wait_for_timeout(30)
        page.screenshot(path=str(SHOTS / name))

    # Key frames across crank cycle and full 5s timeline
    for i, t in enumerate([0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875]):
        shot_at(t, f"cycle_{i}_{t:.3f}.png")
    shot_at(2.18, "blink_2.18.png")
    shot_at(0.0, "loop_t0.png")
    shot_at(4.999, "loop_t4999.png")
    shot_at(5.0, "loop_t5.png")
    shot_at(0.13, "subloop_a.png")
    shot_at(1.13, "subloop_b.png")

    b.close()


def diff_info(a, b):
    ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
    diff = ImageChops.difference(ia, ib)
    bbox = diff.getbbox()
    hist = diff.histogram()
    # count differing pixels via point
    gray = diff.convert("L")
    nonzero = sum(1 for px in gray.getdata() if px > 0)
    max_px = max(gray.getdata())
    return {"bbox": bbox, "differing_pixels": nonzero, "max_channel_diff": max_px}


print("Loop t=0 vs t=5 diff:", diff_info(SHOTS / "loop_t0.png", SHOTS / "loop_t5.png"))
print("Loop t=0 vs t=4.999 diff:", diff_info(SHOTS / "loop_t0.png", SHOTS / "loop_t4999.png"))
print("Subloop t=0.13 vs t=1.13 diff:", diff_info(SHOTS / "subloop_a.png", SHOTS / "subloop_b.png"))
