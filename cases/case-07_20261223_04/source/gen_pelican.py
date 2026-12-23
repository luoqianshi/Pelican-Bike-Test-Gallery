# -*- coding: utf-8 -*-
# 生成:鹈鹕骑自行车 5 秒循环 SVG 动画
# 腿部采用两段式 IK(大腿+小腿),24 个采样点跟随曲柄旋转,SMIL 线性插值
import math

Hx, Hy = 302.0, 248.0      # 髋关节(鞍座上方)
Bx, By = 365.0, 345.0      # 中轴(曲柄中心)
R = 34.0                   # 曲柄长
AX, AY = 0.0, -6.0         # 脚踝相对脚踏轴的偏移
L1 = L2 = 78.0             # 大腿/小腿长
N = 24                     # 每圈采样数(曲柄 2.5s/圈,5s 循环内 2 圈)

def pose(deg):
    t = math.radians(deg)
    px, py = Bx + R * math.cos(t), By + R * math.sin(t)   # 脚踏轴
    tx, ty = px + AX, py + AY                              # 脚踝
    dx, dy = tx - Hx, ty - Hy
    d = math.hypot(dx, dy)
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)              # = d/2
    h = math.sqrt(max(L1 * L1 - a * a, 1e-9))
    ux, uy = dx / d, dy / d
    # 取"膝盖向前上"的解
    kx = Hx + a * ux + h * uy
    ky = Hy + a * uy - h * ux
    return dict(kx=kx, ky=ky, tx=tx, ty=ty, px=px, py=py)

def series(samples, key):
    v = [s[key] for s in samples]
    v.append(v[0])
    return ";".join(f"{x:.1f}" for x in v)

def tseries(samples, kx, ky):
    v = [(s[kx], s[ky]) for s in samples]
    v.append(v[0])
    return ";".join(f"{x:.1f} {y:.1f}" for x, y in v)

near = [pose(k * 360.0 / N) for k in range(N)]
far = [pose(k * 360.0 / N + 180.0) for k in range(N)]

nkx, nky = series(near, 'kx'), series(near, 'ky')
ntx, nty = series(near, 'tx'), series(near, 'ty')
fkx, fky = series(far, 'kx'), series(far, 'ky')
ftx, fty = series(far, 'tx'), series(far, 'ty')
nped = tseries(near, 'px', 'py')
fped = tseries(far, 'px', 'py')
nfoot = tseries(near, 'tx', 'ty')
ffoot = tseries(far, 'tx', 'ty')

def spokes(hx, hy):
    out = []
    for ang in (0, 45, 90, 135):
        t = math.radians(ang)
        dx, dy = 60 * math.cos(t), 60 * math.sin(t)
        out.append(f'    <line x1="{hx-dx:.1f}" y1="{hy-dy:.1f}" x2="{hx+dx:.1f}" y2="{hy+dy:.1f}"/>')
    vx, vy = hx + 42 * math.cos(math.radians(20)), hy + 42 * math.sin(math.radians(20))
    out.append(f'    <circle cx="{vx:.1f}" cy="{vy:.1f}" r="2.2" fill="#8A93A0" stroke="none"/>')
    return "\n".join(out)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450" width="800" height="450" role="img">
  <title>鹈鹕骑自行车 · 5 秒循环动画</title>

  <!-- 背景 -->
  <rect x="0" y="0" width="800" height="450" fill="#F8F8F3"/>

  <!-- 速度线 -->
  <g stroke-linecap="round">
    <line x1="135" y1="252" x2="185" y2="252" stroke="#A7B3A5" stroke-width="4" opacity="0">
      <animateTransform attributeName="transform" type="translate" values="0 0; -46 0" dur="1.25s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0.55;0" keyTimes="0;0.3;1" dur="1.25s" repeatCount="indefinite"/>
    </line>
    <line x1="115" y1="287" x2="155" y2="287" stroke="#A7B3A5" stroke-width="4" opacity="0">
      <animateTransform attributeName="transform" type="translate" values="0 0; -46 0" dur="1.25s" begin="-0.45s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0.55;0" keyTimes="0;0.3;1" dur="1.25s" begin="-0.45s" repeatCount="indefinite"/>
    </line>
    <line x1="145" y1="320" x2="200" y2="320" stroke="#A7B3A5" stroke-width="4" opacity="0">
      <animateTransform attributeName="transform" type="translate" values="0 0; -46 0" dur="1.25s" begin="-0.9s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0.55;0" keyTimes="0;0.3;1" dur="1.25s" begin="-0.9s" repeatCount="indefinite"/>
    </line>
  </g>

  <!-- 路面虚线(向左移动) -->
  <path d="M-40,400 L840,400" fill="none" stroke="#B9C4B6" stroke-width="3" stroke-dasharray="30 50">
    <animate attributeName="stroke-dashoffset" from="0" to="1760" dur="5s" repeatCount="indefinite"/>
  </path>

  <!-- 地面阴影 -->
  <ellipse cx="380" cy="401" rx="210" ry="8" fill="#2F3646" opacity="0.08"/>

  <!-- 后轮 -->
  <g>
    <circle cx="235" cy="326" r="72" fill="none" stroke="#2F3646" stroke-width="10"/>
    <circle cx="235" cy="326" r="63" fill="none" stroke="#D3D9E0" stroke-width="3"/>
    <g stroke="#B6BEC9" stroke-width="2">
      <animateTransform attributeName="transform" type="rotate" from="0 235 326" to="360 235 326" dur="1.25s" repeatCount="indefinite"/>
{spokes(235, 326)}
    </g>
    <circle cx="235" cy="326" r="6" fill="#2F3646"/>
  </g>

  <!-- 前轮 -->
  <g>
    <circle cx="535" cy="326" r="72" fill="none" stroke="#2F3646" stroke-width="10"/>
    <circle cx="535" cy="326" r="63" fill="none" stroke="#D3D9E0" stroke-width="3"/>
    <g stroke="#B6BEC9" stroke-width="2">
      <animateTransform attributeName="transform" type="rotate" from="0 535 326" to="360 535 326" dur="1.25s" repeatCount="indefinite"/>
{spokes(535, 326)}
    </g>
    <circle cx="535" cy="326" r="6" fill="#2F3646"/>
  </g>

  <!-- 远侧曲柄 -->
  <g>
    <animateTransform attributeName="transform" type="rotate" from="0 365 345" to="360 365 345" dur="2.5s" repeatCount="indefinite"/>
    <line x1="365" y1="345" x2="331" y2="345" stroke="#5A6370" stroke-width="6" stroke-linecap="round"/>
  </g>

  <!-- 远侧脚踏(平移保持水平) -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="{fped}" dur="2.5s" repeatCount="indefinite"/>
    <rect x="-12" y="-3.5" width="24" height="7" rx="3" fill="#4A5260"/>
  </g>

  <!-- 远侧腿(IK) -->
  <line x1="302" y1="248" x2="0" y2="0" stroke="#D97706" stroke-width="7" stroke-linecap="round">
    <animate attributeName="x2" values="{fkx}" dur="2.5s" repeatCount="indefinite"/>
    <animate attributeName="y2" values="{fky}" dur="2.5s" repeatCount="indefinite"/>
  </line>
  <line x1="0" y1="0" x2="0" y2="0" stroke="#D97706" stroke-width="6" stroke-linecap="round">
    <animate attributeName="x1" values="{fkx}" dur="2.5s" repeatCount="indefinite"/>
    <animate attributeName="y1" values="{fky}" dur="2.5s" repeatCount="indefinite"/>
    <animate attributeName="x2" values="{ftx}" dur="2.5s" repeatCount="indefinite"/>
    <animate attributeName="y2" values="{fty}" dur="2.5s" repeatCount="indefinite"/>
  </line>

  <!-- 远侧脚 -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="{ffoot}" dur="2.5s" repeatCount="indefinite"/>
    <path d="M-1,-2 L20,7 Q25,8 23,10 L-6,10 Q-9,3 -1,-2 Z" fill="#D97706" stroke="#92400E" stroke-width="1.5"/>
  </g>

  <!-- 飞轮 + 链条(链条虚线滚动) -->
  <circle cx="235" cy="326" r="8" fill="none" stroke="#39414F" stroke-width="3"/>
  <g stroke="#4A5361" stroke-width="2.5" stroke-dasharray="4 3">
    <path d="M235,318 L365,328" fill="none">
      <animate attributeName="stroke-dashoffset" from="0" to="-140" dur="5s" repeatCount="indefinite"/>
    </path>
    <path d="M365,362 L235,334" fill="none">
      <animate attributeName="stroke-dashoffset" from="0" to="-140" dur="5s" repeatCount="indefinite"/>
    </path>
  </g>

  <!-- 车架 -->
  <g fill="none" stroke="#10B981" stroke-linecap="round">
    <path d="M365,345 L302,248" stroke-width="7"/>
    <path d="M318,272 L482,258" stroke-width="7"/>
    <path d="M365,345 L488,266" stroke-width="7"/>
    <path d="M477,247 L494,283" stroke-width="7"/>
    <path d="M494,283 C502,302 518,316 535,326" stroke-width="6"/>
    <path d="M365,345 L235,326" stroke-width="6"/>
    <path d="M318,272 L235,326" stroke-width="6"/>
  </g>

  <!-- 鞍座 -->
  <path d="M280,247 Q300,239 322,245 Q313,252 297,252 Q283,251 280,247 Z" fill="#2F3646"/>

  <!-- 车把 -->
  <g fill="none" stroke="#2F3646" stroke-linecap="round">
    <path d="M477,247 L471,231" stroke-width="5"/>
    <path d="M471,231 C471,222 479,220 487,220 C494,220 498,224 497,230" stroke-width="5"/>
  </g>
  <circle cx="497" cy="231" r="4" fill="#1F2937"/>

  <!-- 近侧曲柄 + 牙盘 -->
  <g>
    <animateTransform attributeName="transform" type="rotate" from="0 365 345" to="360 365 345" dur="2.5s" repeatCount="indefinite"/>
    <line x1="365" y1="345" x2="399" y2="345" stroke="#2F3646" stroke-width="6" stroke-linecap="round"/>
    <circle cx="365" cy="345" r="17" fill="none" stroke="#39414F" stroke-width="4"/>
    <circle cx="365" cy="345" r="4.5" fill="#39414F"/>
    <g fill="#39414F">
      <circle cx="374" cy="345" r="2.3"/>
      <circle cx="365" cy="354" r="2.3"/>
      <circle cx="356" cy="345" r="2.3"/>
      <circle cx="365" cy="336" r="2.3"/>
    </g>
  </g>

  <!-- 近侧脚踏 -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="{nped}" dur="2.5s" repeatCount="indefinite"/>
    <rect x="-12" y="-3.5" width="24" height="7" rx="3" fill="#232A36"/>
  </g>

  <!-- 鹈鹕:颈 + 头(轻微点头) -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 2.5;0 0" keyTimes="0;0.5;1" dur="2.5s" repeatCount="indefinite"/>
    <path d="M336,218 C348,192 362,166 384,152 C396,144 406,148 404,160 C400,178 378,200 362,222 Z" fill="#FFFFFF" stroke="#2F3646" stroke-width="2"/>
    <circle cx="402" cy="148" r="19" fill="#FFFFFF" stroke="#2F3646" stroke-width="2"/>
    <path d="M380,133 C378,114 396,106 410,108 C425,110 431,122 427,133 C413,126 395,127 380,133 Z" fill="#10B981" stroke="#047857" stroke-width="1.5"/>
    <circle cx="406" cy="104" r="3" fill="#047857"/>
    <circle cx="408" cy="141" r="3.2" fill="#1F2937"/>
    <circle cx="409.5" cy="139.5" r="1" fill="#FFFFFF"/>
    <path d="M412,149 C446,151 482,157 506,163 C506,175 490,189 464,189 C437,189 416,172 412,151 Z" fill="#FBBA5A" stroke="#B45309" stroke-width="1.5"/>
    <path d="M410,136 C446,134 488,146 510,158 C513,161 511,165 506,164 C478,157 444,151 412,149 C408,149 407,142 410,136 Z" fill="#F59E0B" stroke="#B45309" stroke-width="1.5"/>
  </g>

  <!-- 翅膀(伸向车把,画在身体之后使根部自然衔接) -->
  <path d="M312,212 C360,202 436,208 494,229 C468,240 420,246 370,245 C338,243 316,230 312,212 Z" fill="#EDF1F6" stroke="#2F3646" stroke-width="2"/>
  <path d="M360,222 C396,217 434,219 466,227" fill="none" stroke="#C9D2DC" stroke-width="1.5"/>
  <path d="M356,231 C390,227 424,229 452,235" fill="none" stroke="#C9D2DC" stroke-width="1.5"/>

  <!-- 鹈鹕身体 -->
  <path d="M258,212 L244,220 L258,226 L248,238 L266,243 C284,254 310,258 332,253 C356,247 366,232 361,214 C354,196 330,189 306,191 C284,193 268,200 258,212 Z" fill="#FFFFFF" stroke="#2F3646" stroke-width="2.5"/>

  <!-- 近侧腿(IK) -->
  <line x1="302" y1="248" x2="0" y2="0" stroke="#F59E0B" stroke-width="7" stroke-linecap="round">
    <animate attributeName="x2" values="{nkx}" dur="2.5s" repeatCount="indefinite"/>
    <animate attributeName="y2" values="{nky}" dur="2.5s" repeatCount="indefinite"/>
  </line>
  <line x1="0" y1="0" x2="0" y2="0" stroke="#F59E0B" stroke-width="6" stroke-linecap="round">
    <animate attributeName="x1" values="{nkx}" dur="2.5s" repeatCount="indefinite"/>
    <animate attributeName="y1" values="{nky}" dur="2.5s" repeatCount="indefinite"/>
    <animate attributeName="x2" values="{ntx}" dur="2.5s" repeatCount="indefinite"/>
    <animate attributeName="y2" values="{nty}" dur="2.5s" repeatCount="indefinite"/>
  </line>

  <!-- 近侧脚 -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="{nfoot}" dur="2.5s" repeatCount="indefinite"/>
    <path d="M-1,-2 L20,7 Q25,8 23,10 L-6,10 Q-9,3 -1,-2 Z" fill="#F59E0B" stroke="#B45309" stroke-width="1.5"/>
  </g>
</svg>
'''

out = r"./pelican-cyclist.svg"
with open(out, "w", encoding="utf-8") as f:
    f.write(svg)
print("OK", len(svg), "chars ->", out)
print("near kx:", series(near, 'kx')[:80], "...")
