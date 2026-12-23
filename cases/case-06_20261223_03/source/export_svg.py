# -*- coding: utf-8 -*-
"""生成纯 SMIL 动画的 SVG：鹈鹕骑自行车（5 秒无缝循环，无 JS）。"""
import math

OUT = r"./pelican_bike.svg"

BB = (360.0, 330.0)
CR = 30.0
HIP_N = (308.0, 190.0)
HIP_F = (304.0, 186.0)
L1, L2 = 70.0, 112.0
N = 120  # 采样点数（均匀覆盖 0..5000ms，首尾闭合）


def knee(hip, foot):
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]
    d = math.hypot(dx, dy)
    maxd, mind = L1 + L2 - 0.5, abs(L1 - L2) + 0.5
    d = max(mind, min(d, maxd))
    ang = math.atan2(dy, dx)
    cosA = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    cosA = max(-1.0, min(1.0, cosA))
    a = math.acos(cosA)
    ka = ang + a
    return (hip[0] + L1 * math.cos(ka), hip[1] + L1 * math.sin(ka))


def ang(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))


an, bn, af, bf = [], [], [], []
for i in range(N):
    t = i * 5000.0 / (N - 1)
    th = (t / 5000.0) * 4 * 2 * math.pi
    p1 = (BB[0] + CR * math.cos(th), BB[1] + CR * math.sin(th))   # 近踏板
    p2 = (BB[0] - CR * math.cos(th), BB[1] - CR * math.sin(th))   # 远踏板
    kn, kf = knee(HIP_N, p1), knee(HIP_F, p2)
    an.append(ang(HIP_N, kn))
    bn.append(ang(kn, p1) - ang(HIP_N, kn))
    af.append(ang(HIP_F, kf))
    bf.append(ang(kf, p2) - ang(HIP_F, kf))


def vals(xs):
    return ';'.join('%.2f' % x for x in xs)


def rot(values=None, fro=None, to=None):
    if values is not None:
        return ('<animateTransform attributeName="transform" type="rotate" '
                'values="%s" dur="5s" repeatCount="indefinite"/>' % values)
    return ('<animateTransform attributeName="transform" type="rotate" '
            'from="%s" to="%s" dur="5s" repeatCount="indefinite"/>' % (fro, to))


def leg(hip, a_vals, b_vals, opacity):
    return '''
  <g transform="translate(%s,%s)" opacity="%s">
    <g>
      %s
      <line x1="0" y1="0" x2="70" y2="0" stroke="#E89A3C" stroke-width="5" stroke-linecap="round"/>
      <g transform="translate(70,0)">
        <g>
          %s
          <line x1="0" y1="0" x2="112" y2="0" stroke="#E89A3C" stroke-width="5" stroke-linecap="round"/>
        </g>
      </g>
    </g>
  </g>''' % (hip[0], hip[1], opacity, rot(values=a_vals), rot(values=b_vals))


def pedal(sign):
    tx = 30 * sign
    return '''
  <g transform="translate(360,330)">
    <g>
      %s
      <g transform="translate(%s,0)">
        <g>
          %s
          <rect x="-15" y="-4" width="30" height="8" rx="4" fill="#2F3B37"/>
          <ellipse cx="0" cy="-6" rx="13" ry="6" fill="#E89A3C"/>
        </g>
      </g>
    </g>
  </g>''' % (rot(fro=0, to=1440), tx, rot(fro=0, to=-1440))


def wheel(cx, cy):
    return '''
  <g transform="translate(%s,%s)">
    <circle r="64" fill="none" stroke="#33413C" stroke-width="11"/>
    <circle r="56" fill="none" stroke="#7E9189" stroke-width="2"/>
    <g>
      %s
      <line x1="0" y1="0" x2="56" y2="0" stroke="#9AA9A2" stroke-width="1.5" opacity="0.85"/>
      <line x1="0" y1="0" x2="56" y2="0" stroke="#9AA9A2" stroke-width="1.5" opacity="0.85" transform="rotate(45)"/>
      <line x1="0" y1="0" x2="56" y2="0" stroke="#9AA9A2" stroke-width="1.5" opacity="0.85" transform="rotate(90)"/>
      <line x1="0" y1="0" x2="56" y2="0" stroke="#9AA9A2" stroke-width="1.5" opacity="0.85" transform="rotate(135)"/>
      <line x1="0" y1="0" x2="56" y2="0" stroke="#9AA9A2" stroke-width="1.5" opacity="0.85" transform="rotate(180)"/>
      <line x1="0" y1="0" x2="56" y2="0" stroke="#9AA9A2" stroke-width="1.5" opacity="0.85" transform="rotate(225)"/>
      <line x1="0" y1="0" x2="56" y2="0" stroke="#9AA9A2" stroke-width="1.5" opacity="0.85" transform="rotate(270)"/>
      <line x1="0" y1="0" x2="56" y2="0" stroke="#9AA9A2" stroke-width="1.5" opacity="0.85" transform="rotate(315)"/>
      <circle cx="0" cy="-50" r="3.5" fill="#10B981"/>
    </g>
    <circle r="6" fill="#33413C"/>
  </g>''' % (cx, cy, rot(fro=0, to=1800))


svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 470" width="720" height="470">
<title>Pelican riding a bicycle</title>
<desc>5-second looping animation of a pelican pedaling a bicycle.</desc>
  <rect x="0" y="0" width="720" height="470" fill="#EAF3EF"/>

  <g fill="#FFFFFF" stroke="#D5E2DB" stroke-width="1.5" stroke-linejoin="round">
    <path d="M118 78 a14 14 0 0 1 0 -28 a18 18 0 0 1 34 -6 a14 14 0 0 1 22 10 a11 11 0 0 1 4 24 z"/>
    <path d="M556 58 a11 11 0 0 1 0 -22 a14 14 0 0 1 26 -5 a11 11 0 0 1 18 8 a9 9 0 0 1 3 19 z"/>
  </g>

  <ellipse cx="205" cy="412" rx="60" ry="7" fill="#000000" opacity="0.06"/>
  <ellipse cx="540" cy="412" rx="60" ry="7" fill="#000000" opacity="0.06"/>
  <line x1="34" y1="412" x2="686" y2="412" stroke="#CBDDD4" stroke-width="2.5" stroke-linecap="round"/>

{wheel_rear}

{wheel_front}

  <g fill="none" stroke="#10B981" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">
    <line x1="205" y1="340" x2="360" y2="330"/>
    <line x1="360" y1="330" x2="305" y2="200"/>
    <line x1="305" y1="200" x2="205" y2="340"/>
    <line x1="360" y1="330" x2="575" y2="290"/>
    <line x1="305" y1="200" x2="545" y2="200"/>
    <line x1="545" y1="200" x2="575" y2="290"/>
    <line x1="575" y1="290" x2="540" y2="340"/>
  </g>

  <ellipse cx="300" cy="194" rx="26" ry="9" fill="#2F3B37" transform="rotate(-6 300 194)"/>
  <g fill="none" stroke="#2F3B37" stroke-width="6" stroke-linecap="round">
    <line x1="545" y1="200" x2="562" y2="184"/>
    <line x1="562" y1="184" x2="586" y2="190"/>
  </g>
  <circle cx="586" cy="190" r="5" fill="#2F3B37"/>

{leg_far}

{pedal_far}

  <g transform="translate(360,330)">
    <g>
      {crank}
      <line x1="-30" y1="0" x2="30" y2="0" stroke="#33413C" stroke-width="4.5" stroke-linecap="round"/>
    </g>
  </g>

{pedal_near}

{leg_near}

  <circle cx="360" cy="330" r="7" fill="#33413C"/>
  <circle cx="360" cy="330" r="2.6" fill="#FFFFFF"/>

  <path d="M333 120 Q365 90 398 100" fill="none" stroke="#D5E2DB" stroke-width="32" stroke-linecap="round"/>
  <path d="M333 120 Q365 90 398 100" fill="none" stroke="#FFFFFF" stroke-width="26" stroke-linecap="round"/>

  <path d="M256 148 C234 132 220 124 212 126 C224 134 236 142 250 156 Z" fill="#FFFFFF" stroke="#D5E2DB" stroke-width="2" stroke-linejoin="round"/>

  <ellipse cx="300" cy="140" rx="52" ry="46" fill="#FFFFFF" stroke="#D5E2DB" stroke-width="2"/>
  <circle cx="405" cy="92" r="20" fill="#FFFFFF" stroke="#D5E2DB" stroke-width="2"/>
  <ellipse cx="296" cy="152" rx="32" ry="15" fill="#DCE9E3" transform="rotate(-8 296 152)"/>

  <path d="M412 86 L506 80 L412 96 Z" fill="#E8973B"/>
  <path d="M414 96 Q440 124 492 112 Q506 96 506 82 Q460 90 414 96 Z" fill="#F4B35A"/>

  <circle cx="414" cy="84" r="3.5" fill="#2F3B37"/>
  <circle cx="413" cy="83" r="1.2" fill="#FFFFFF"/>
</svg>
'''

svg = svg.format(
    wheel_rear=wheel(205, 340),
    wheel_front=wheel(540, 340),
    leg_far=leg(HIP_F, vals(af), vals(bf), '0.55'),
    leg_near=leg(HIP_N, vals(an), vals(bn), '1'),
    pedal_far=pedal(-1),
    pedal_near=pedal(1),
    crank=rot(fro=0, to=1440),
)

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(svg)

print('written:', OUT)
print('bytes:', len(svg))
print('animateTransform count:', svg.count('animateTransform'))
print('sample angles (near thigh, first/last):', an[0], an[-1])
