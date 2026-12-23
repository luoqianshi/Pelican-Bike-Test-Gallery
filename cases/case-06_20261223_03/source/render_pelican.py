# -*- coding: utf-8 -*-
"""把「鹈鹕骑车」SVG 动画逐帧渲染为 MP4（Pillow 超采样 + OpenCV 写视频）。"""
import math
import numpy as np
import imageio.v2 as iio
from PIL import Image, ImageDraw

OUT = r"./pelican_bike.mp4"
W_D, H_D = 720, 470       # 设计坐标系（与 viewBox 一致）
SS = 3                    # 超采样倍数
W_O, H_O = 1440, 940      # 输出分辨率
FPS = 30
DUR = 5000                # 5 秒
FRAMES = int(FPS * DUR / 1000)  # 150


def rgb(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def blend(c1, c2, a):
    return tuple(round(a * c1[i] + (1 - a) * c2[i]) for i in range(3))


C = {
    'sky': rgb('#EAF3EF'),
    'cloud': rgb('#FFFFFF'),
    'ground': rgb('#CBDDD4'),
    'shadow': rgb('#DCE4DF'),
    'tire': rgb('#33413C'),
    'rim': rgb('#7E9189'),
    'spoke': rgb('#9AA9A2'),
    'valve': rgb('#10B981'),
    'frame': rgb('#10B981'),
    'saddle': rgb('#2F3B37'),
    'leg': rgb('#E89A3C'),
    'crank': rgb('#33413C'),
    'neckout': rgb('#D5E2DB'),
    'white': rgb('#FFFFFF'),
    'bodyline': rgb('#D5E2DB'),
    'wing': rgb('#DCE9E3'),
    'beakup': rgb('#E8973B'),
    'pouch': rgb('#F4B35A'),
    'eye': rgb('#2F3B37'),
}
C['farleg'] = blend(C['leg'], C['sky'], 0.55)

# 几何常量（与 JS 一致）
BB = (360.0, 330.0)
CR = 30.0
HIP_N = (308.0, 190.0)
HIP_F = (304.0, 186.0)
L1, L2 = 70.0, 112.0
LOOP = DUR
CRANK_REV, WHEEL_REV = 4, 5
RC, FC = (205.0, 340.0), (540.0, 340.0)   # 前后轮中心


def qbez(p0, c, p1, n=28):
    return [((1-u)**2*p0[0] + 2*(1-u)*u*c[0] + u*u*p1[0],
             (1-u)**2*p0[1] + 2*(1-u)*u*c[1] + u*u*p1[1])
            for u in (i/n for i in range(n+1))]


def cbez(p0, c1, c2, p1, n=28):
    pts = []
    for i in range(n+1):
        u = i/n
        v = 1-u
        x = v**3*p0[0] + 3*v*v*u*c1[0] + 3*v*u*u*c2[0] + u**3*p1[0]
        y = v**3*p0[1] + 3*v*v*u*c1[1] + 3*v*u*u*c2[1] + u**3*p1[1]
        pts.append((x, y))
    return pts


def knee(hip, foot):
    dx, dy = foot[0]-hip[0], foot[1]-hip[1]
    d = math.hypot(dx, dy)
    maxd, mind = L1+L2-0.5, abs(L1-L2)+0.5
    d = max(mind, min(d, maxd))
    ang = math.atan2(dy, dx)
    cosA = (L1*L1 + d*d - L2*L2) / (2*L1*d)
    cosA = max(-1.0, min(1.0, cosA))
    a = math.acos(cosA)
    ka = ang + a
    return (hip[0] + L1*math.cos(ka), hip[1] + L1*math.sin(ka))


class R:
    """在超采样画布上按设计坐标绘图。"""
    def __init__(self, draw, s):
        self.d = draw
        self.s = s

    def pt(self, p):
        return (p[0]*self.s, p[1]*self.s)

    def line(self, a, b, col, w, caps=False):
        w = max(1, round(w*self.s))
        self.d.line([self.pt(a), self.pt(b)], fill=col, width=w)
        if caps:
            r = w/2
            for p in (a, b):
                x, y = self.pt(p)
                self.d.ellipse([x-r, y-r, x+r, y+r], fill=col)

    def polyline(self, pts, col, w, caps=False):
        w = max(1, round(w*self.s))
        self.d.line([self.pt(p) for p in pts], fill=col, width=w, joint='curve')
        if caps:
            r = w/2
            for p in (pts[0], pts[-1]):
                x, y = self.pt(p)
                self.d.ellipse([x-r, y-r, x+r, y+r], fill=col)

    def circle(self, c, r, col, w):
        w = max(1, round(w*self.s))
        r *= self.s
        x, y = self.pt(c)
        self.d.ellipse([x-r, y-r, x+r, y+r], outline=col, width=w)

    def disc(self, c, r, col):
        r *= self.s
        x, y = self.pt(c)
        self.d.ellipse([x-r, y-r, x+r, y+r], fill=col)

    def ellipse(self, c, rx, ry, fill=None, outline=None, ow=1):
        rx *= self.s
        ry *= self.s
        x, y = self.pt(c)
        box = [x-rx, y-ry, x+rx, y+ry]
        if fill is not None:
            self.d.ellipse(box, fill=fill)
        if outline is not None:
            self.d.ellipse(box, outline=outline, width=max(1, round(ow*self.s)))

    def poly(self, pts, fill=None, outline=None, ow=1):
        pl = [self.pt(p) for p in pts]
        self.d.polygon(pl, fill=fill, outline=outline,
                       width=max(1, round(ow*self.s)) if outline else 0)

    def rect(self, xy, w, h, fill, r=0):
        x, y = self.pt(xy)
        self.d.rounded_rectangle([x, y, x+w*self.s, y+h*self.s],
                                 radius=round(r*self.s), fill=fill)


def draw_scene(r, t):
    # 背景
    r.d.rectangle([0, 0, W_D*SS, H_D*SS], fill=C['sky'])

    # 云
    for cx, cy, rx, ry, bx1, by1, brx, bry, bx2, by2, brx2, bry2 in [
        (150, 70, 40, 18, 118, 78, 20, 14, 182, 78, 20, 14),
        (560, 58, 30, 14, 540, 62, 14, 10, 580, 62, 14, 10),
    ]:
        r.ellipse((cx, cy), rx, ry, fill=C['cloud'])
        r.ellipse((bx1, by1), brx, bry, fill=C['cloud'])
        r.ellipse((bx2, by2), brx2, bry2, fill=C['cloud'])

    # 地面阴影与地面线
    r.ellipse(RC, 60, 7, fill=C['shadow'])
    r.ellipse(FC, 60, 7, fill=C['shadow'])
    r.line((34, 412), (686, 412), C['ground'], 2.5)

    # 车轮（辐条 + 气门芯随 wheel 旋转）
    wheel = (t / LOOP) * WHEEL_REV * 360.0
    wr = math.radians(wheel)
    for c in (RC, FC):
        r.circle(c, 64, C['tire'], 11)
        r.circle(c, 56, C['rim'], 2)
        for k in range(8):
            a = wr + math.radians(k*45)
            e = (c[0] + 56*math.cos(a), c[1] + 56*math.sin(a))
            r.line(c, e, C['spoke'], 1.5)
        v = (c[0] + 50*math.cos(wr - math.pi/2), c[1] + 50*math.sin(wr - math.pi/2))
        r.disc(v, 3.5, C['valve'])
        r.disc(c, 6, C['tire'])

    # 车架
    for a, b in [((205, 340), (360, 330)), ((360, 330), (305, 200)),
                 ((305, 200), (205, 340)), ((360, 330), (575, 290)),
                 ((305, 200), (545, 200)), ((545, 200), (575, 290)),
                 ((575, 290), (540, 340))]:
        r.line(a, b, C['frame'], 6, caps=True)

    # 坐垫与车把
    r.ellipse((300, 194), 26, 9, fill=C['saddle'])
    r.line((545, 200), (562, 184), C['saddle'], 6, caps=True)
    r.line((562, 184), (586, 190), C['saddle'], 6, caps=True)
    r.disc((586, 190), 5, C['saddle'])

    # 曲柄角度
    th = (t / LOOP) * CRANK_REV * 2 * math.pi
    p1 = (BB[0] + CR*math.cos(th), BB[1] + CR*math.sin(th))
    p2 = (BB[0] + CR*math.cos(th+math.pi), BB[1] + CR*math.sin(th+math.pi))

    def draw_leg(hip, foot, col):
        kn = knee(hip, foot)
        r.line(hip, kn, col, 5, caps=True)
        r.line(kn, foot, col, 5, caps=True)
        r.rect((foot[0]-15, foot[1]-4), 30, 8, C['saddle'], r=4)
        r.ellipse((foot[0], foot[1]-6), 13, 6, fill=col)

    # 远腿（半透明）
    draw_leg(HIP_F, p2, C['farleg'])
    # 曲柄
    r.line(p1, p2, C['crank'], 4.5, caps=True)
    # 近腿
    draw_leg(HIP_N, p1, C['leg'])
    # 中轴
    r.disc(BB, 7, C['crank'])
    r.disc(BB, 2.6, C['white'])

    # 颈部（描边 + 填充）
    neck = qbez((333, 120), (365, 90), (398, 100), n=40)
    r.polyline(neck, C['neckout'], 32, caps=True)
    r.polyline(neck, C['white'], 26, caps=True)

    # 尾巴
    tail = cbez((256, 148), (234, 132), (220, 124), (212, 126)) + \
           cbez((212, 126), (224, 134), (236, 142), (250, 156))
    r.poly(tail, fill=C['white'], outline=C['bodyline'], ow=2)

    # 身体与头
    r.ellipse((300, 140), 52, 46, fill=C['white'], outline=C['bodyline'], ow=2)
    r.disc((405, 92), 20, C['white'])
    r.circle((405, 92), 20, C['bodyline'], 2)

    # 翅膀
    r.ellipse((296, 152), 32, 15, fill=C['wing'])

    # 喙：上喙 + 喉囊
    r.poly([(412, 86), (506, 80), (412, 96)], fill=C['beakup'])
    pouch = qbez((414, 96), (440, 124), (492, 112), n=30) + \
            qbez((492, 112), (506, 96), (506, 82), n=12) + \
            qbez((506, 82), (460, 90), (414, 96), n=30)
    r.poly(pouch, fill=C['pouch'])

    # 眼睛
    r.disc((414, 84), 3.5, C['eye'])
    r.disc((413, 83), 1.2, C['white'])


def main():
    writer = iio.get_writer(OUT, fps=FPS, codec='libx264',
                            pixelformat='yuv420p', macro_block_size=2,
                            output_params=['-crf', '18', '-preset', 'medium'])

    for i in range(FRAMES):
        t = i * (LOOP / FRAMES)
        img = Image.new('RGB', (W_D*SS, H_D*SS), C['sky'])
        r = R(ImageDraw.Draw(img), SS)
        draw_scene(r, t)
        img = img.resize((W_O, H_O), Image.LANCZOS)
        writer.append_data(np.asarray(img))

    writer.close()
    print('codec=libx264 frames=%d -> %s' % (FRAMES, OUT))


if __name__ == '__main__':
    main()
