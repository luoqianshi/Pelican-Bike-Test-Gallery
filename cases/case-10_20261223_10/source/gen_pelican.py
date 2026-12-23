import math

OUT = r"./pelican-bicycle.svg"

BB = (372, 345)
CR = 35
L = 80
N = 24
KT = ";".join(f"{i / N:.4f}" for i in range(N + 1))


def frames(hip, phase):
    pts, ped = [], []
    for i in range(N + 1):
        th = 2 * math.pi * i / N + phase
        px = BB[0] + CR * math.cos(th)
        py = BB[1] + CR * math.sin(th)
        dx, dy = px - hip[0], py - hip[1]
        d = math.hypot(dx, dy)
        a = d / 2
        h = math.sqrt(L * L - a * a)
        ux, uy = dx / d, dy / d
        kx = hip[0] + a * ux + h * uy
        ky = hip[1] + a * uy - h * ux
        pts.append(f"{hip[0]},{hip[1]} {kx:.1f},{ky:.1f} {px:.1f},{py:.1f}")
        ped.append(f"{px:.1f} {py:.1f}")
    return ";".join(pts), ";".join(ped)


def leg(hip, phase, col, orange, crankcol):
    pts, ped = frames(hip, phase)
    deg = math.degrees(phase)
    return f'''<g>
<g transform="translate({BB[0]} {BB[1]})"><g stroke="{crankcol}" stroke-width="5" stroke-linecap="round">
<animateTransform attributeName="transform" type="rotate" from="{deg:g}" to="{deg + 360:g}" dur="2.5s" repeatCount="indefinite"/>
<line x1="0" y1="0" x2="{CR}" y2="0"/></g></g>
<polyline fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" points="{pts.split(';')[0]}">
<animate attributeName="points" values="{pts}" keyTimes="{KT}" dur="2.5s" repeatCount="indefinite"/></polyline>
<g transform="translate(0 0)">
<animateTransform attributeName="transform" type="translate" values="{ped}" keyTimes="{KT}" dur="2.5s" repeatCount="indefinite"/>
<rect x="-13" y="1" width="26" height="5" rx="1.5" fill="#374151"/>
<path d="M-9,-4 L12,-4 L17,1 L12,3 L-9,3 Z" fill="{orange}"/></g>
</g>'''


def wheel(cx, cy):
    lines = []
    for a in (0, 45, 90, 135):
        x = 62 * math.cos(math.radians(a))
        y = 62 * math.sin(math.radians(a))
        lines.append(f'<line x1="{-x:.1f}" y1="{-y:.1f}" x2="{x:.1f}" y2="{y:.1f}"/>')
    lines = "\n".join(lines)
    return f'''<g transform="translate({cx} {cy})">
<circle r="70" fill="none" stroke="#1F2937" stroke-width="7"/>
<circle r="63" fill="none" stroke="#9CA3AF" stroke-width="2.5"/>
<g stroke="#9CA3AF" stroke-width="1.2">
<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="1.25s" repeatCount="indefinite"/>
{lines}
<rect x="28" y="-4" width="9" height="9" fill="#F59E0B" stroke="none"/></g>
<circle r="6" fill="#374151"/></g>'''


dashes = "\n".join(
    f'<line x1="{k * 110}" y1="433" x2="{k * 110 + 40}" y2="433"/>' for k in range(-5, 13)
)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" width="800" height="500">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#D5F0E8"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>
<g id="cloud" fill="#FFFFFF">
<ellipse cx="0" cy="0" rx="36" ry="14"/><ellipse cx="-24" cy="6" rx="22" ry="11"/><ellipse cx="26" cy="5" rx="26" ry="12"/></g>
</defs>
<rect width="800" height="500" fill="url(#sky)"/>
<circle cx="690" cy="80" r="30" fill="#FDE68A"/>
<g opacity="0.95">
<animateTransform attributeName="transform" type="translate" from="0 0" to="-800 0" dur="5s" repeatCount="indefinite"/>
<use href="#cloud" x="100" y="110"/><use href="#cloud" x="330" y="70"/><use href="#cloud" x="560" y="140"/>
<use href="#cloud" x="900" y="110"/><use href="#cloud" x="1130" y="70"/><use href="#cloud" x="1360" y="140"/>
</g>
<rect y="420" width="800" height="80" fill="#F1F5F9"/>
<line x1="0" y1="420" x2="800" y2="420" stroke="#94A3B8" stroke-width="2"/>
<g stroke="#CBD5E1" stroke-width="3" stroke-linecap="round">
<animateTransform attributeName="transform" type="translate" from="0 0" to="-440 0" dur="1.25s" repeatCount="indefinite"/>
{dashes}</g>
<ellipse cx="400" cy="424" rx="210" ry="6" fill="#000" opacity="0.08"/>

{leg((334, 236), math.pi, "#C98A74", "#D9A383", "#6B7280")}
{wheel(255, 350)}
{wheel(545, 350)}

<g stroke="#10B981" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none">
<path d="M372,345 L332,262 L507,262 M372,345 L514,287 M372,345 L255,350 M255,350 L334,266 M505,255 L515,290 L545,350"/>
</g>
<line x1="332" y1="262" x2="328" y2="250" stroke="#374151" stroke-width="4"/>
<rect x="304" y="245" width="46" height="8" rx="4" fill="#374151"/>
<line x1="505" y1="255" x2="497" y2="236" stroke="#374151" stroke-width="4"/>
<line x1="486" y1="236" x2="508" y2="236" stroke="#374151" stroke-width="6" stroke-linecap="round"/>

<circle cx="255" cy="350" r="7" fill="none" stroke="#4B5563" stroke-width="3"/>
<g stroke="#4B5563" stroke-width="2" fill="none" stroke-dasharray="4 3">
<line x1="255" y1="343" x2="372" y2="329"><animate attributeName="stroke-dashoffset" from="0" to="-7" dur="0.175s" repeatCount="indefinite"/></line>
<line x1="255" y1="357" x2="372" y2="361"><animate attributeName="stroke-dashoffset" from="0" to="7" dur="0.175s" repeatCount="indefinite"/></line>
</g>

{leg((340, 238), 0, "#E76F51", "#F4A261", "#374151")}
<g transform="translate(372 345)"><g>
<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="2.5s" repeatCount="indefinite"/>
<circle r="16" fill="none" stroke="#4B5563" stroke-width="3"/>
<circle cx="9" cy="0" r="2.2" fill="#4B5563"/><circle cx="-9" cy="0" r="2.2" fill="#4B5563"/><circle cx="0" cy="9" r="2.2" fill="#4B5563"/><circle cx="0" cy="-9" r="2.2" fill="#4B5563"/>
</g></g>

<g>
<animateTransform attributeName="transform" type="translate" values="0 0;0 2.5;0 0" dur="1.25s" repeatCount="indefinite"/>
<path d="M378,200 C405,194 396,160 418,140 C424,133 428,130 434,124" fill="none" stroke="#9CA3AF" stroke-width="24" stroke-linecap="round"/>
<ellipse cx="328" cy="205" rx="72" ry="44" fill="#FFFFFF" stroke="#9CA3AF" stroke-width="1.5"/>
<path d="M300,198 L238,220 L262,222 L246,244 L282,236 L276,256 L310,236 Z" fill="#E5E7EB" stroke="#9CA3AF" stroke-width="1.5" stroke-linejoin="round"/>
<g>
<animateTransform attributeName="transform" type="rotate" values="0;2;0;-2;0" keyTimes="0;0.25;0.5;0.75;1" dur="5s" repeatCount="indefinite"/>
<circle cx="440" cy="116" r="20" fill="#FFFFFF" stroke="#9CA3AF" stroke-width="1.5"/>
<path d="M430,99 Q418,84 410,88 Q418,92 424,104 Z" fill="#FFFFFF" stroke="#9CA3AF" stroke-width="1.5" stroke-linejoin="round"/>
<path d="M458,122 Q512,186 552,138 Z" fill="#F8C471" stroke="#D9822B" stroke-width="1.5" stroke-linejoin="round"/>
<path d="M455,108 L556,130 L552,138 L458,122 Z" fill="#F4A261" stroke="#D9822B" stroke-width="1.5" stroke-linejoin="round"/>
<ellipse cx="447" cy="113" rx="3.5" ry="3.5" fill="#1F2937">
<animate attributeName="ry" values="3.5;3.5;0.3;3.5" keyTimes="0;0.92;0.95;1" dur="5s" repeatCount="indefinite"/></ellipse>
<circle cx="448.3" cy="111.8" r="1.1" fill="#FFFFFF"/>
</g>
<path d="M340,190 C395,182 455,208 500,229 L503,238 C455,236 400,236 345,228 Z" fill="#EEF2F4" stroke="#9CA3AF" stroke-width="1.5" stroke-linejoin="round"/>
<path d="M380,205 Q420,212 455,224" fill="none" stroke="#9CA3AF" stroke-width="1.2"/>
<path d="M378,200 C405,194 396,160 418,140 C424,133 428,130 434,124" fill="none" stroke="#FFFFFF" stroke-width="20" stroke-linecap="round"/>
</g>
</svg>
'''

with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print(len(svg))
