#!/usr/bin/env python3
"""Render variants of 'the cat is innocent' — bold flat shapes, one clue each."""
import math, os
from PIL import Image, ImageDraw

S = 2  # supersample
W = 1024
INK = (38, 34, 64)
FUR = (245, 146, 52)
FUR_D = (214, 110, 30)
CREAM = (255, 240, 214)
PINK = (244, 143, 160)

def sc(v): return int(v * S)
def box(x0, y0, x1, y1): return [sc(x0), sc(y0), sc(x1), sc(y1)]
def pts(p): return [(sc(x), sc(y)) for x, y in p]

def cat(d, cx, base, k=1.0, paw_color=None, nose_color=None):
    """Sitting cat, prim pose: paws together, eyes closed, too calm.
    cx = centre x, base = floor y, k = scale (cat ~470k tall)."""
    def X(dx): return cx + dx * k
    def Y(dy): return base - dy * k
    lw = max(3, sc(9 * k))
    # tail curling round the front
    tail = [(X(-120), Y(28)), (X(-212), Y(14)), (X(-242), Y(66)), (X(-198), Y(104))]
    d.line(pts(tail), fill=FUR, width=sc(46 * k), joint="curve")
    for p in (tail[0], tail[-1]):
        r = 23 * k
        d.ellipse(box(p[0]-r, p[1]-r, p[0]+r, p[1]+r), fill=FUR)
    d.line(pts(tail), fill=INK, width=0)  # noop keep order
    # tail stripes
    for t in (0.35, 0.6, 0.85):
        i = t * (len(tail) - 1); a = tail[int(i)]; b = tail[min(int(i)+1, 3)]
        mx, my = a[0]+(b[0]-a[0])*(i-int(i)), a[1]+(b[1]-a[1])*(i-int(i))
        d.line(pts([(mx-8*k, my-20*k), (mx+10*k, my+18*k)]), fill=FUR_D, width=sc(13*k))
    # body: plump teardrop
    body = [(X(-150), Y(0)), (X(-165), Y(150)), (X(-110), Y(300)),
            (X(110), Y(300)), (X(165), Y(150)), (X(150), Y(0))]
    d.polygon(pts(body), fill=FUR, outline=INK, width=lw)
    d.ellipse(box(X(-78), Y(215), X(78), Y(8)), fill=CREAM)  # belly
    # haunches
    for sgn in (-1, 1):
        d.ellipse(box(X(sgn*150-58), Y(120), X(sgn*150+58), Y(2)), fill=FUR, outline=INK, width=lw)
    # front legs straight down, paws together (the alibi pose)
    for sgn in (-1, 1):
        d.rounded_rectangle(box(X(sgn*52-30), Y(190), X(sgn*52+30), Y(6)),
                            radius=sc(28*k), fill=FUR, outline=INK, width=lw)
        pc = paw_color if (paw_color and sgn == 1) else CREAM
        d.ellipse(box(X(sgn*52-34), Y(52), X(sgn*52+34), Y(2)), fill=pc, outline=INK, width=lw)
        for t in (-12, 12):
            d.line(pts([(X(sgn*52+t), Y(38)), (X(sgn*52+t), Y(14))]), fill=INK, width=sc(5*k))
    # ears
    for sgn in (-1, 1):
        ear = [(X(sgn*118), Y(415)), (X(sgn*150), Y(520)), (X(sgn*38), Y(468))]
        d.polygon(pts(ear), fill=FUR, outline=INK, width=lw)
        inner = [(X(sgn*108), Y(432)), (X(sgn*132), Y(498)), (X(sgn*58), Y(460))]
        d.polygon(pts(inner), fill=PINK)
    # head
    d.ellipse(box(X(-155), Y(490), X(155), Y(215)), fill=FUR, outline=INK, width=lw)
    # forehead stripes
    for dx in (-52, 0, 52):
        d.line(pts([(X(dx), Y(478)), (X(dx), Y(432))]), fill=FUR_D, width=sc(15*k), joint="curve")
    # cheek stripes
    for sgn in (-1, 1):
        for dy in (330, 300):
            d.line(pts([(X(sgn*150), Y(dy)), (X(sgn*112), Y(dy-8))]), fill=FUR_D, width=sc(12*k))
    # muzzle
    d.ellipse(box(X(-72), Y(345), X(72), Y(238)), fill=CREAM)
    # closed, serene eyes (downward arcs) + raised brows of pure innocence
    for sgn in (-1, 1):
        d.arc(box(X(sgn*88-42), Y(415), X(sgn*88+42), Y(345)), 15, 165, fill=INK, width=sc(11*k))
        d.arc(box(X(sgn*88-36), Y(452), X(sgn*88+36), Y(408)), 200, 340, fill=INK, width=sc(7*k))
    # nose + tiny smug smile
    nc = nose_color or PINK
    d.polygon(pts([(X(-17), Y(322)), (X(17), Y(322)), (X(0), Y(300))]), fill=nc, outline=INK, width=sc(5*k))
    d.arc(box(X(-38), Y(312), X(0), Y(272)), 300, 90, fill=INK, width=sc(7*k))
    d.arc(box(X(0), Y(312), X(38), Y(272)), 90, 240, fill=INK, width=sc(7*k))
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in ((322, 14), (300, 0), (278, -14)):
            d.line(pts([(X(sgn*58), Y(dy)), (X(sgn*185), Y(dy+tilt))]), fill=INK, width=sc(5*k))

def room(d, wall, floor, floor_y=760):
    d.rectangle(box(0, 0, W, floor_y), fill=wall)
    d.rectangle(box(0, floor_y, W, W), fill=floor)
    d.line(pts([(0, floor_y), (W, floor_y)]), fill=INK, width=sc(8))
    for x in range(60, W, 170):  # floor boards
        d.line(pts([(x, floor_y+14), (x-46, W)]), fill=tuple(max(0, c-28) for c in floor), width=sc(6))

def pawprint(d, x, y, k, color, angle=0):
    ca, sa = math.cos(angle), math.sin(angle)
    def rot(dx, dy): return (x + (dx*ca - dy*sa)*k, y + (dx*sa + dy*ca)*k)
    pad = [rot(30*math.cos(t), 24*math.sin(t)) for t in [i*math.pi/8 for i in range(16)]]
    d.polygon(pts(pad), fill=color)
    for dx, dy in ((-34, -30), (-12, -42), (12, -42), (34, -30)):
        cx, cy = rot(dx, dy)
        d.ellipse(box(cx-11*k, cy-14*k, cx+11*k, cy+14*k), fill=color)

def ribbon(d, path, width, fill=(255, 255, 255)):
    """Thick outlined ribbon along a smooth path (toilet paper)."""
    # smooth with Catmull-Rom
    p = [path[0]] + path + [path[-1]]
    smooth = []
    for i in range(1, len(p)-2):
        for t in [j/14 for j in range(14)]:
            t2, t3 = t*t, t*t*t
            smooth.append(tuple(
                0.5*((2*p[i][c]) + (-p[i-1][c]+p[i+1][c])*t +
                     (2*p[i-1][c]-5*p[i][c]+4*p[i+1][c]-p[i+2][c])*t2 +
                     (-p[i-1][c]+3*p[i][c]-3*p[i+1][c]+p[i+2][c])*t3) for c in (0, 1)))
    smooth.append(path[-1])
    d.line(pts(smooth), fill=INK, width=sc(width+13), joint="curve")
    d.line(pts(smooth), fill=fill, width=sc(width), joint="curve")
    # perforation dashes
    for i in range(10, len(smooth)-6, 16):
        x, y = smooth[i]
        d.line(pts([(x, y-width/2+7), (x, y+width/2-7)]), fill=(196, 205, 220), width=sc(5))
    return smooth

def variant_a():
    """Toilet-paper trail: roll -> loops across floor -> wrapped round cat."""
    img = Image.new("RGB", (W*S, W*S), (168, 216, 222))
    d = ImageDraw.Draw(img)
    room(d, (168, 216, 222), (240, 205, 160))
    # wall tiles hint
    for x in range(0, W, 128):
        d.line(pts([(x, 0), (x, 760)]), fill=(150, 198, 206), width=sc(4))
    for y in range(0, 760, 128):
        d.line(pts([(0, y), (W, y)]), fill=(150, 198, 206), width=sc(4))
    # holder arm + roll top-left, spiral rings so it reads as paper, not an eye
    d.rounded_rectangle(box(38, 215, 120, 262), radius=sc(18), fill=(120, 130, 150), outline=INK, width=sc(8))
    d.ellipse(box(95, 140, 295, 340), fill=(255, 255, 255), outline=INK, width=sc(9))
    for r in (78, 58):
        d.ellipse(box(195-r, 240-r, 195+r, 240+r), outline=(196, 205, 220), width=sc(6))
    d.ellipse(box(162, 207, 228, 273), fill=(222, 230, 240), outline=INK, width=sc(7))
    d.ellipse(box(180, 225, 210, 255), fill=(150, 130, 105), outline=INK, width=sc(5))
    # soft shadow under the cat
    d.ellipse(box(470, 880, 960, 960), fill=(222, 188, 140))
    # the trail: down from roll, a loop-de-loop, ends wrapped on the cat
    path = [(230, 325), (275, 505), (160, 660), (235, 800), (420, 760),
            (400, 895), (585, 930), (720, 875)]
    ribbon(d, path, 78)
    cat(d, 715, 915, 1.13)
    # paper wrapped round torso + end draped over one ear
    ribbon(d, [(560, 695), (715, 748), (870, 695)], 70)
    ribbon(d, [(815, 455), (868, 355), (795, 295)], 60)
    # torn scraps on the floor — the crime scene detail
    for x, y, a in ((330, 925, 0.4), (905, 945, -0.3), (150, 905, 0.9)):
        scrap = [(x + dx*math.cos(a) - dy*math.sin(a), y + dx*math.sin(a) + dy*math.cos(a))
                 for dx, dy in ((-38, -16), (30, -22), (42, 14), (-26, 20))]
        d.polygon(pts(scrap), fill=(255, 255, 255), outline=INK, width=sc(6))
    return img

def variant_b():
    """Paint: tipped can, pawprint trail straight to one teal paw."""
    img = Image.new("RGB", (W*S, W*S), (250, 231, 196))
    d = ImageDraw.Draw(img)
    room(d, (250, 231, 196), (214, 164, 116))
    teal = (18, 160, 170)
    # tipped can
    d.rounded_rectangle(box(90, 700, 300, 845), radius=sc(26), fill=(235, 90, 80), outline=INK, width=sc(9))
    d.ellipse(box(255, 700, 330, 845), fill=teal, outline=INK, width=sc(9))
    d.ellipse(box(278, 738, 312, 808), fill=(10, 120, 130))
    d.rectangle(box(90, 745, 262, 800), fill=(255, 244, 220))
    # puddle
    d.ellipse(box(280, 800, 520, 905), fill=teal)
    d.ellipse(box(330, 825, 440, 880), fill=(40, 185, 195))
    # trail of pawprints, alternating, marching to the cat
    trail = [(480, 880, -0.3), (545, 815, 0.25), (600, 885, -0.25),
             (655, 820, 0.2), (700, 890, -0.15)]
    for x, y, a in trail:
        pawprint(d, x, y, 0.85, teal, a)
    cat(d, 790, 905, 1.0, paw_color=teal)
    return img

def variant_c():
    """Birthday cake with a paw-shaped crater; frosting on nose and paw."""
    img = Image.new("RGB", (W*S, W*S), (216, 228, 250))
    d = ImageDraw.Draw(img)
    room(d, (216, 228, 250), (196, 150, 110))
    pink, choc = (246, 130, 170), (110, 66, 44)
    # table
    d.rectangle(box(60, 700, 560, 742), fill=(150, 100, 64), outline=INK, width=sc(8))
    for x in (95, 495):
        d.rectangle(box(x, 742, x+34, 905), fill=(130, 86, 54), outline=INK, width=sc(7))
    # cake: two tiers
    d.rounded_rectangle(box(105, 545, 515, 705), radius=sc(24), fill=choc, outline=INK, width=sc(9))
    d.rounded_rectangle(box(160, 415, 460, 560), radius=sc(24), fill=pink, outline=INK, width=sc(9))
    for x in range(180, 460, 56):  # frosting drips
        d.ellipse(box(x, 520, x+40, 585), fill=(255, 240, 246))
    for x in (215, 310, 405):  # candles, one knocked flat
        d.rectangle(box(x-11, 330, x+11, 420), fill=(90, 170, 240), outline=INK, width=sc(6))
        d.ellipse(box(x-13, 292, x+13, 334), fill=(255, 190, 60), outline=INK, width=sc(5))
    d.rectangle(box(430, 398, 520, 420), fill=(90, 170, 240), outline=INK, width=sc(6))
    # paw-shaped crater in the top tier
    pawprint(d, 400, 480, 1.15, (255, 240, 246), 0.5)
    pawprint(d, 400, 480, 0.95, choc, 0.5)
    # frosting smears leading away
    for x, y, r in ((565, 880, 26), (625, 830, 20), (675, 885, 16)):
        d.ellipse(box(x-r, y-r*0.6, x+r, y+r*0.6), fill=pink)
    cat(d, 800, 905, 1.0, paw_color=pink, nose_color=pink)
    # frosting blob on whisker
    d.ellipse(box(640, 585, 685, 625), fill=pink, outline=INK, width=sc(5))
    return img

if __name__ == "__main__":
    # final entry: variant A, written beside this script
    here = os.path.dirname(os.path.abspath(__file__))
    final = variant_a().resize((W, W), Image.LANCZOS)
    final.save(os.path.join(here, "entry.png"), optimize=True)
    print("entry.png", final.size, os.path.getsize(os.path.join(here, "entry.png")))
    out = os.environ.get("VARIANT_DIR", "/tmp")
    for name, fn in (("a-tp", variant_a), ("b-paint", variant_b), ("c-cake", variant_c)):
        img = fn().resize((W, W), Image.LANCZOS)
        img.save(os.path.join(out, f"variant-{name}.png"), optimize=True)
        print(name, img.size, os.path.getsize(os.path.join(out, f"variant-{name}.png")))
