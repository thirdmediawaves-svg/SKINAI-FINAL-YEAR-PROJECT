"""Draws every picture used on the SkinAI website as an SVG file.

All artwork is original and is drawn by this script (no stock photos), so the project has no image
licences to worry about and the repository stays small. The pictures are written into
app/static/assets/img each time the server starts (see main.py). To draw them by hand:

    cd backend
    python -m app.pictures

To use a real photo instead of a drawing, save it in app/static/assets/img and change the file name
in frontend/src/pictures.js.
"""
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "assets", "img")

INK, COBALT, PINK, CORAL, YELLOW, MINT = "#15163A", "#2D46F0", "#FFB8CC", "#FF5C4D", "#FFD23F", "#B8EBD2"
TILE, WHITE, LILAC, SKY, GREEN, AMBER = "#F3F4EE", "#FFFFFF", "#CFC4FF", "#BFE0FF", "#2FB37A", "#E89A2B"
WOOD, PEACH, NIGHT = "#D9A26B", "#FFD9C2", "#1E2166"
SK = ["#F7D6BC", "#EBB896", "#CF946B", "#A56B46", "#74482D"]      # skin tones
HR = ["#15163A", "#3B2318", "#7B4A2A", "#D08A3C"]                 # hair colours
S = f'stroke="{INK}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'


# ------------------------------------------------------------------ basic shapes
def R(x, y, w, h, rx=0, f=WHITE, o=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" {S} {o}/>'


def C(x, y, r, f=WHITE, o=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{f}" {S} {o}/>'


def E(x, y, rx, ry, f=WHITE, o=""):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" {S} {o}/>'


def P(d, f="none", o=""):
    return f'<path d="{d}" fill="{f}" {S} {o}/>'


def Ln(d, w=5, c=INK, o=""):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {o}/>'


def Rn(x, y, w, h, rx, f, op=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" opacity="{op}"/>'


def Cn(x, y, r, f, op=1):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{f}" opacity="{op}"/>'


def G(inner, x=0, y=0, s=1, r=0):
    return f'<g transform="translate({x} {y}) rotate({r}) scale({s})">{inner}</g>'


def T(x, y, txt, size=28, f=INK, anchor="middle"):
    return (f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-weight="800" '
            f'font-size="{size}" fill="{f}" text-anchor="{anchor}">{txt}</text>')


# ------------------------------------------------------------------ products (origin = bottom centre)
def dropper(c=AMBER, cap=INK, bulb=CORAL):
    return (P("M -17 -182 V -222 Q -17 -246 0 -246 Q 17 -246 17 -222 V -182 Z", bulb) + R(-20, -162, 40, 26, 4, c)
            + R(-46, -140, 92, 140, 18, c) + R(-27, -186, 54, 28, 6, cap) + R(-32, -102, 64, 64, 8, WHITE)
            + Ln("M -20 -80 H 20 M -20 -62 H 8", 4) + Ln("M -35 -124 V -116", 6, WHITE, 'opacity=".7"'))


def pump(c=PINK, cap=WHITE):
    return (R(-8, -246, 16, 30, 3, cap) + R(-70, -252, 78, 16, 7, cap) + R(-16, -204, 32, 26, 3, cap)
            + R(-52, -182, 104, 182, 26, c) + R(-34, -226, 68, 24, 8, cap) + R(-36, -132, 72, 86, 10, WHITE)
            + C(0, -100, 14, c) + Ln("M -20 -66 H 20", 4) + Ln("M -40 -160 V -146", 6, WHITE, 'opacity=".7"'))


def jar(c=MINT, lid=COBALT):
    return (R(-74, -84, 148, 84, 22, c) + R(-80, -120, 160, 42, 12, lid) + Ln("M -52 -100 H 52", 4, WHITE, 'opacity=".5"')
            + R(-44, -64, 88, 42, 8, WHITE) + Ln("M -28 -44 H 28", 4))


def tube(c=YELLOW, cap=INK):
    return (P("M -50 -232 L -34 -36 H 34 L 50 -232 Z", c) + R(-54, -252, 108, 22, 5, c)
            + Ln("M -40 -241 H 40", 3) + R(-30, -38, 60, 38, 8, cap) + C(0, -140, 28, WHITE) + Ln("M -12 -140 H 12", 4))


def spf(c=YELLOW, cap=COBALT):
    rays = "".join(f"M {26 * math.cos(a):.0f} {-112 + 26 * math.sin(a):.0f} L {36 * math.cos(a):.0f} {-112 + 36 * math.sin(a):.0f} "
                   for a in [i * math.pi / 4 for i in range(8)])
    return (R(-28, -232, 56, 40, 10, cap) + R(-50, -198, 100, 198, 36, c) + C(0, -112, 17, WHITE) + Ln(rays, 4)
            + T(0, -40, "SPF", 26) + Ln("M -36 -168 V -150", 6, WHITE, 'opacity=".7"'))


def mist(c=SKY, cap=WHITE):
    return (R(-44, -238, 26, 12, 4, cap) + R(-22, -244, 44, 42, 8, cap) + R(-30, -204, 60, 204, 18, c)
            + R(-20, -130, 40, 70, 8, WHITE) + Ln("M -62 -246 l -14 -8 M -64 -232 h -16 M -62 -218 l -14 8", 4))


def soap(c=LILAC):
    return R(-72, -52, 144, 52, 22, c) + R(-42, -38, 84, 24, 12, WHITE, 'fill-opacity=".5"') + C(60, -70, 12, WHITE) + C(80, -92, 8, WHITE)


def towels():
    return R(-86, -40, 172, 40, 16, WHITE) + R(-80, -78, 160, 40, 16, PINK) + R(-74, -116, 148, 40, 16, MINT) + Ln("M -50 -96 H 40", 4)


def pads():
    return "".join(E(0, -14 - i * 16, 46, 14, WHITE) for i in range(4))


# ------------------------------------------------------------------ plants, weather, small marks
def sprig(c=GREEN, n=4):
    out = Ln("M 0 0 Q 14 -90 0 -190")
    for i in range(n):
        y = -40 - i * 40
        for side in (-1, 1):
            out += G(E(0, -26, 13, 28, c), 4 + side * 2, y - (10 if side > 0 else 0), 1, side * 52)
    return out + G(E(0, -24, 12, 26, c), 0, -186, 1, 4)


def plant(pot=CORAL, c=GREEN):
    leaves = "".join(G(Ln("M 0 0 V -70") + E(0, -110, 30, 50, c) + Ln("M 0 -70 V -140", 3), 0, -58, 1, a) for a in (-38, 0, 36))
    return leaves + P("M -44 0 L -56 -64 H 56 L 44 0 Z", pot) + R(-62, -78, 124, 20, 6, pot)


def citrus(c=YELLOW, r=62):
    spokes = "".join(f"M 0 0 L {r * .78 * math.cos(a):.0f} {r * .78 * math.sin(a):.0f} " for a in [i * math.pi / 4 for i in range(8)])
    return C(0, 0, r, c) + C(0, 0, r * .8, "#FFF4B8") + Ln(spokes, 4) + C(0, 0, 7, c)


def drop(c=SKY):
    return P("M 0 -62 C 42 -10 46 30 0 42 C -46 30 -42 -10 0 -62 Z", c) + Ln("M -16 8 q 2 14 14 18", 5, WHITE)


def sparkle(c=WHITE):
    return P("M 0 -30 Q 4 -4 30 0 Q 4 4 0 30 Q -4 4 -30 0 Q -4 -4 0 -30 Z", c)


def sun(r=46, c=YELLOW):
    rays = "".join(f"M {(r + 14) * math.cos(a):.0f} {(r + 14) * math.sin(a):.0f} L {(r + 34) * math.cos(a):.0f} {(r + 34) * math.sin(a):.0f} "
                   for a in [i * math.pi / 6 for i in range(12)])
    return Ln(rays, 6) + C(0, 0, r, c)


def moon(c=YELLOW):
    return P("M 14 -56 A 58 58 0 1 0 56 22 A 46 46 0 0 1 14 -56 Z", c)


def cloud(c=WHITE):
    return P("M -62 22 H 62 A 26 26 0 0 0 50 -28 A 38 38 0 0 0 -18 -44 A 30 30 0 0 0 -64 -22 A 22 22 0 0 0 -62 22 Z", c)


def bubble(r=30):
    return C(0, 0, r, WHITE, 'fill-opacity=".35"') + Ln(f"M {-r * .5:.0f} {-r * .2:.0f} A {r * .55:.0f} {r * .55:.0f} 0 0 1 {-r * .1:.0f} {-r * .58:.0f}", 4, WHITE)


def heart(c=CORAL):
    return P("M 0 34 C -56 -8 -34 -54 0 -24 C 34 -54 56 -8 0 34 Z", c)


def check(c=GREEN, r=34):
    return C(0, 0, r, c) + Ln(f"M {-r * .42:.0f} 0 L {-r * .1:.0f} {r * .34:.0f} L {r * .46:.0f} {-r * .34:.0f}", 7, WHITE)


def cross(c=CORAL, r=34):
    return C(0, 0, r, c) + Ln(f"M {-r * .36:.0f} {-r * .36:.0f} L {r * .36:.0f} {r * .36:.0f} M {r * .36:.0f} {-r * .36:.0f} L {-r * .36:.0f} {r * .36:.0f}", 7, WHITE)


def shield(c=COBALT, mark=True):
    return P("M 0 -74 L 58 -50 V 0 C 58 42 28 64 0 78 C -28 64 -58 42 -58 0 V -50 Z", c) + (Ln("M -22 0 L -6 18 L 26 -20", 9, WHITE) if mark else "")


def lock(c=YELLOW):
    return Ln("M -28 -6 V -40 A 28 28 0 0 1 28 -40 V -6", 14) + Ln("M -28 -6 V -40 A 28 28 0 0 1 28 -40 V -6", 5, WHITE) + R(-48, -8, 96, 78, 14, c) + C(0, 22, 9, INK) + Ln("M 0 26 V 44", 6)


def bolt(c=YELLOW):
    return P("M 12 -54 L -26 6 H -2 L -12 54 L 28 -10 H 4 Z", c)


def speech(c=WHITE, w=150, h=90, txt="", flip=1):
    return R(-w / 2, -h, w, h, 24, c) + P(f"M {flip * -20} -4 L {flip * -34} 24 L {flip * 8} -4", c) + Rn(flip * -22 if flip > 0 else -6, -8, 28, 8, 0, c) + (T(0, -h / 2 + 12, txt, 34) if txt else "")


def envelope(c=WHITE):
    return R(-96, -64, 192, 128, 12, c) + Ln("M -96 -52 L 0 18 L 96 -52") + Ln("M -96 60 L -30 0 M 96 60 L 30 0", 4)


def plane(c=WHITE):
    return P("M -70 -6 L 70 -50 L 24 46 L 2 12 Z", c) + Ln("M 70 -50 L 2 12 L -6 44 L 24 46", 4)


def pin(c=CORAL):
    return P("M 0 64 C -54 4 -46 -62 0 -62 C 46 -62 54 4 0 64 Z", c) + C(0, -16, 16, WHITE)


def clock(c=WHITE, r=62):
    return C(0, 0, r, c) + Ln(f"M 0 0 V {-r * .6:.0f} M 0 0 L {r * .4:.0f} {r * .2:.0f}", 6) + Cn(0, 0, 6, INK)


def calendar(c=CORAL):
    dots = "".join(Cn(-54 + i * 36, -40 + j * 34, 8, COBALT if (i + j) % 3 == 0 else "#D9DBE8") for i in range(4) for j in range(3))
    return R(-84, -90, 168, 160, 16, WHITE) + P("M -84 -62 V -74 Q -84 -90 -68 -90 H 68 Q 84 -90 84 -74 V -62 Z", c) + Ln("M -44 -104 V -80 M 44 -104 V -80", 7) + dots


def chart(c=COBALT):
    return (R(-110, -90, 220, 160, 16, WHITE) + Ln("M -84 44 H 84 M -84 44 V -62", 4)
            + Ln("M -70 20 L -30 -6 L 4 8 L 40 -32 L 78 -50", 7, c) + "".join(C(x, y, 8, YELLOW) for x, y in [(-30, -6), (4, 8), (40, -32), (78, -50)]))


def coin(c=YELLOW, r=40):
    return C(0, 0, r, c) + C(0, 0, r * .68, c) + T(0, 9, "Rs", int(r * .6))


def tag(c=PINK, txt=""):
    return P("M -70 -36 H 36 L 74 0 L 36 36 H -70 Z", c) + C(40, 0, 8, WHITE) + (T(-18, 11, txt, 30) if txt else "")


def database(c=COBALT):
    return (P("M -70 -80 V 60 A 70 24 0 0 0 70 60 V -80", c) + E(0, -80, 70, 24, SKY)
            + Ln("M -70 -34 A 70 24 0 0 0 70 -34 M -70 12 A 70 24 0 0 0 70 12", 5))


def trash(c=WHITE):
    return P("M -50 -70 L -40 60 Q -38 74 -24 74 H 24 Q 38 74 40 60 L 50 -70 Z", c) + R(-62, -90, 124, 22, 8, c) + R(-20, -106, 40, 18, 6, c) + Ln("M -18 -44 L -14 46 M 18 -44 L 14 46", 5)


def bulb(c=YELLOW):
    return (Ln("M -80 -40 h -22 M 80 -40 h 22 M -60 -104 l -16 -16 M 60 -104 l 16 -16 M 0 -128 v -22", 6)
            + P("M -34 20 C -34 -4 -56 -14 -56 -46 A 56 56 0 0 1 56 -46 C 56 -14 34 -4 34 20 Z", c) + R(-30, 20, 60, 34, 8, WHITE) + Ln("M -30 37 H 30", 4))


def toggle(on=True, c=GREEN):
    return R(-60, -30, 120, 60, 30, c if on else "#D9DBE8") + C(30 if on else -30, 0, 22, WHITE)


def gear(c=LILAC, r=44):
    pts = []
    for i in range(16):
        a = i * math.pi / 8
        rr = r + (14 if i % 2 == 0 else 0)
        for da in (-.12, .12):
            pts.append(f"{rr * math.cos(a + da):.1f} {rr * math.sin(a + da):.1f}")
    return P("M " + " L ".join(pts) + " Z", c) + C(0, 0, r * .4, WHITE)


def magnifier(c=SKY):
    return Ln("M 40 40 L 96 96", 20) + Ln("M 40 40 L 96 96", 9, WOOD) + C(0, 0, 58, c, 'fill-opacity=".55"') + Ln("M -30 -14 A 34 34 0 0 1 -6 -36", 6, WHITE)


def beaker(c=PINK):
    return (R(-46, -132, 92, 132, 12, WHITE, 'fill-opacity=".7"') + P("M -46 -66 Q -23 -78 0 -66 Q 23 -54 46 -66 V -12 Q 46 0 34 0 H -34 Q -46 0 -46 -12 Z", c)
            + Ln("M -56 -132 H 56", 6) + Ln("M 24 -110 H 40 M 24 -92 H 40", 3))


def flask(c=MINT):
    return (P("M -18 -150 H 18 V -92 L 62 -8 Q 66 0 56 0 H -56 Q -66 0 -62 -8 L -18 -92 Z", WHITE, 'fill-opacity=".7"')
            + P("M -42 -46 H 42 L 62 -8 Q 66 0 56 0 H -56 Q -66 0 -62 -8 Z", c) + R(-24, -160, 48, 14, 5, WHITE) + C(-12, -24, 6, WHITE) + C(14, -18, 4, WHITE))


def testtube(c=YELLOW):
    return R(-15, -122, 30, 122, 15, WHITE, 'fill-opacity=".7"') + P("M -15 -58 H 15 V -15 A 15 15 0 0 1 -15 -15 Z", c) + Ln("M -20 -122 H 20", 6)


def molecule(c=YELLOW):
    pts = [(46 * math.cos(math.pi / 3 * i + math.pi / 6), 46 * math.sin(math.pi / 3 * i + math.pi / 6)) for i in range(6)]
    ring = "M " + " L ".join(f"{x:.0f} {y:.0f}" for x, y in pts) + " Z"
    return Ln(ring) + Ln(f"M {pts[5][0]:.0f} {pts[5][1]:.0f} l 40 -24 M {pts[2][0]:.0f} {pts[2][1]:.0f} l -40 24") + "".join(C(x, y, 11, c) for x, y in pts) + C(pts[5][0] + 40, pts[5][1] - 24, 11, CORAL) + C(pts[2][0] - 40, pts[2][1] + 24, 11, COBALT)


def camera(c=COBALT):
    return R(-26, -76, 52, 24, 6, c) + R(-90, -58, 180, 120, 20, c) + C(0, 2, 40, WHITE) + C(0, 2, 24, SKY) + Cn(-8, -6, 7, WHITE) + C(62, -32, 8, YELLOW)


def clipboard(c=YELLOW):
    rows = "".join(C(-48, -58 + i * 44, 12, GREEN if i < 2 else WHITE) + Ln(f"M -24 {-58 + i * 44} H {50 - i * 12}", 5) for i in range(4))
    return R(-84, -110, 168, 220, 14, c) + R(-70, -92, 140, 192, 8, WHITE) + R(-34, -124, 68, 30, 8, INK) + rows


def docs(c=WHITE):
    page = R(-70, -90, 140, 180, 8, c) + Ln("M -46 -56 H 46 M -46 -28 H 46 M -46 0 H 20 M -46 28 H 40 M -46 56 H 6", 4)
    return G(page, 16, 6, 1, 8) + G(R(-70, -90, 140, 180, 8, c) + Rn(-48, -64, 60, 14, 4, COBALT) + Ln("M -46 -28 H 46 M -46 0 H 46 M -46 28 H 20 M -46 56 H 40", 4), -10, 0, 1, -5)


def funnel(c=LILAC):
    return P("M -80 -70 H 80 L 18 0 V 60 L -18 76 V 0 Z", c) + Ln("M -52 -46 H 52", 4, WHITE)


def net():
    cols = [(-90, [-60, 0, 60]), (0, [-90, -30, 30, 90]), (90, [-30, 30])]
    lines = "".join(f"M {x1} {y1} L {x2} {y2} " for (x1, ys1), (x2, ys2) in zip(cols, cols[1:]) for y1 in ys1 for y2 in ys2)
    cs = [YELLOW, PINK, MINT]
    return Ln(lines, 3) + "".join(C(x, y, 16, cs[i]) for i, (x, ys) in enumerate(cols) for y in ys)


def key(c=YELLOW):
    return Ln("M 20 0 H 110 M 80 0 V 24 M 104 0 V 18", 12) + Ln("M 20 0 H 110 M 80 0 V 24 M 104 0 V 18", 4, c) + C(-16, 0, 36, c) + C(-16, 0, 12, WHITE)


def idcard(c=WHITE):
    return R(-100, -64, 200, 128, 14, c) + C(-52, -8, 26, PINK) + Ln("M 0 -28 H 70 M 0 -2 H 50 M 0 24 H 64", 5) + Rn(-100, 40, 200, 8, 0, COBALT)


def umbrella(c=CORAL):
    return Ln("M 0 -20 V 80 Q 0 100 20 100", 7) + P("M -100 -10 A 100 90 0 0 1 100 -10 Q 75 -34 50 -10 Q 25 -34 0 -10 Q -25 -34 -50 -10 Q -75 -34 -100 -10 Z", c)


def thermo(c=CORAL):
    return R(-16, -130, 32, 150, 16, WHITE) + C(0, 36, 30, c) + Rn(-6, -70, 12, 100, 6, c) + Ln("M 26 -100 H 40 M 26 -70 H 40 M 26 -40 H 40", 4)


def scarf(c=COBALT):
    return R(-70, -30, 140, 46, 20, c) + P("M 20 10 L 12 110 H 56 L 50 10 Z", c) + Ln("M 16 90 H 54 M -40 -30 V 16 M -10 -30 V 16", 4, WHITE)


def gift(c=PINK):
    return (R(-70, -70, 140, 110, 10, c) + R(-80, -96, 160, 34, 8, c) + Rn(-12, -96, 24, 136, 0, YELLOW) + Ln("M -12 -96 V 40 M 12 -96 V 40", 5)
            + P("M 0 -96 C -50 -150 -70 -100 0 -96 C 50 -150 70 -100 0 -96 Z", YELLOW))


def receipt():
    zig = "M -60 -100 H 60 V 90 " + " ".join(f"L {60 - 15 * (i + 1)} {80 if i % 2 == 0 else 90}" for i in range(8)) + " Z"
    return P(zig, WHITE) + Ln("M -40 -70 H 40 M -40 -40 H 20 M -40 -10 H 34 M -40 20 H 10", 4) + Ln("M -40 50 H 40", 6, CORAL)


def cup(c=WHITE):
    return Ln("M -16 -110 q -10 -14 0 -28 M 12 -110 q -10 -14 0 -28", 4) + Ln("M 46 -72 H 62 A 20 20 0 0 1 62 -28 H 46", 12) + Ln("M 46 -72 H 62 A 20 20 0 0 1 62 -28 H 46", 4, c) + P("M -50 -96 H 50 V -30 Q 50 0 20 0 H -20 Q -50 0 -50 -30 Z", c) + Rn(-46, -92, 92, 12, 0, WOOD)


def books():
    return (R(-90, -34, 180, 34, 6, COBALT) + R(-78, -66, 160, 32, 6, YELLOW) + R(-84, -100, 150, 34, 6, PINK)
            + Ln("M -60 -17 H -20 M -50 -50 H 10 M -56 -83 H -30", 4, WHITE))


def notes():
    return G(R(-40, -40, 80, 80, 4, YELLOW) + Ln("M -22 -10 H 22 M -22 12 H 8", 4), -60, 0, 1, -8) + G(R(-40, -40, 80, 80, 4, PINK) + Ln("M -22 -10 H 22 M -22 12 H 12", 4), 30, -30, 1, 6) + G(R(-40, -40, 80, 80, 4, MINT) + Ln("M -20 0 l 12 12 l 26 -26", 5), 50, 60, 1, -4)


def board():
    return (R(-170, -120, 340, 220, 10, WHITE) + R(-140, -92, 80, 46, 8, PINK) + R(-40, -92, 80, 46, 8, YELLOW) + R(60, -92, 80, 46, 8, MINT)
            + Ln("M -60 -69 H -44 M 40 -69 H 56 M 0 -46 V -10", 4) + R(-50, -10, 100, 50, 8, SKY) + Ln("M -130 60 H -60 M -130 78 H -90 M 70 60 H 130", 4) + R(-178, 100, 356, 14, 4, WOOD))


def laptop(inner=""):
    return R(-170, -232, 340, 222, 14, INK) + R(-156, -218, 312, 194, 6, WHITE) + G(inner, -156, -218) + P("M -214 0 H 214 L 196 -14 H -196 Z", "#C9CBE0") + Ln("M -30 -6 H 30", 4)


def code_screen():
    cs = [COBALT, CORAL, GREEN, AMBER, COBALT, CORAL, GREEN]
    return Rn(0, 0, 312, 26, 0, TILE) + Cn(16, 13, 5, CORAL) + Cn(32, 13, 5, YELLOW) + Cn(48, 13, 5, GREEN) + "".join(
        Rn(20 + (i % 3) * 16, 44 + i * 20, 60 + (i * 37) % 120, 9, 4, cs[i]) + Rn(92 + (i % 3) * 16 + (i * 37) % 120, 44 + i * 20, 50 + (i * 23) % 60, 9, 4, "#D9DBE8") for i in range(7))


def dash_screen():
    return (Rn(0, 0, 70, 194, 0, COBALT) + "".join(Rn(12, 24 + i * 24, 46, 9, 4, WHITE, .7) for i in range(5))
            + Rn(86, 18, 64, 44, 8, YELLOW) + Rn(160, 18, 64, 44, 8, PINK) + Rn(234, 18, 64, 44, 8, MINT)
            + "".join(Rn(86, 80 + i * 22, 212, 12, 5, "#E4E6F2" if i % 2 else "#D0D4EC") for i in range(5)))


def mail_screen():
    return Rn(0, 0, 312, 30, 0, COBALT) + "".join(Rn(14, 44 + i * 36, 284, 28, 8, TILE) + Cn(30, 58 + i * 36, 7, CORAL if i < 2 else "#C9CBE0") + Rn(46, 53 + i * 36, 150 - i * 20, 9, 4, INK, .7) for i in range(4))


def building():
    cols = "".join(R(-150 + i * 60, -150, 22, 150, 4, WHITE) for i in range(6))
    return (R(-200, -160, 400, 160, 0, PEACH) + cols + R(-28, -90, 56, 90, 28, COBALT) + P("M -220 -160 L 0 -250 L 220 -160 Z", CORAL)
            + C(0, -196, 20, WHITE) + R(-230, -176, 460, 18, 4, WHITE) + R(-236, -8, 472, 20, 4, WHITE) + Ln("M 0 -250 V -300", 5) + P("M 0 -300 H 44 L 34 -286 L 44 -272 H 0 Z", GREEN))


def tree(c=GREEN):
    return R(-8, -60, 16, 60, 4, WOOD) + C(0, -90, 44, c) + C(-26, -66, 26, c) + C(26, -66, 26, c)


def window(night=False):
    sky = NIGHT if night else SKY
    inner = (G(moon(), 30, -190, .8) + "".join(Cn(x, y, 4, WHITE) for x, y in [(-70, -230), (-40, -130), (70, -90), (-80, -70), (84, -250)])) if night \
        else (G(sun(34), 36, -200) + G(cloud(), -44, -100, .6))
    return P("M -124 0 V -210 A 124 124 0 0 1 124 -210 V 0 Z", sky) + inner + Ln("M 0 -334 V 0 M -124 -150 H 124", 5) + R(-140, -6, 280, 18, 6, WHITE)


def mirror(inner="", c=SKY):
    return E(0, -150, 112, 150, WOOD) + E(0, -150, 94, 132, c) + inner + Ln("M -50 -230 L -20 -262 M -62 -196 L -6 -256", 6, WHITE, 'opacity=".8"')


def shelf(w=440):
    return R(-w / 2, 0, w, 18, 5, WOOD) + P(f"M {-w / 2 + 40} 18 v 34 l 30 -34 Z", WHITE) + P(f"M {w / 2 - 40} 18 v 34 l -30 -34 Z", WHITE)


def qbubble(c=YELLOW, txt="?"):
    return speech(c, 110, 100, txt)


# ------------------------------------------------------------------ phone with small app screens
def phone(ui="", c=INK):
    return R(-112, -448, 224, 448, 38, c) + R(-98, -434, 196, 420, 26, TILE) + G(ui, -98, -434) + R(-30, -428, 60, 14, 7, c)


def ui_quiz():
    return (Rn(20, 44, 110, 12, 6, INK) + Rn(20, 66, 150, 8, 4, "#B9BCD3") + Rn(20, 96, 156, 8, 4, "#D9DBE8") + Rn(20, 96, 78, 8, 4, COBALT)
            + "".join(R(20, 124 + i * 62, 156, 46, 23, COBALT if i == 1 else WHITE) + Rn(46, 143 + i * 62, 80 + i * 10, 8, 4, WHITE if i == 1 else INK)
                      + (Cn(152, 147 + i * 62, 9, YELLOW) if i == 1 else "") for i in range(4)) + R(46, 372, 104, 32, 16, YELLOW))


def ui_scan(skin=1):
    return (Rn(0, 0, 196, 420, 26, COBALT) + G(face(skin, "bun", 1, PINK), 98, 196, .52) + Ln("M 30 98 V 70 H 58 M 166 98 V 70 H 138 M 30 296 V 324 H 58 M 166 296 V 324 H 138", 7, YELLOW)
            + Rn(30, 186, 136, 8, 4, YELLOW, .9) + R(34, 350, 128, 40, 20, WHITE) + G(check(GREEN, 12), 58, 370) + Rn(78, 366, 66, 8, 4, INK))


def ui_routine():
    cs = [SKY, PINK, MINT, YELLOW]
    return (G(sun(12), 36, 62, .9) + Rn(66, 54, 90, 12, 6, INK) + "".join(R(18, 96 + i * 70, 160, 56, 14, WHITE) + C(44, 124 + i * 70, 14, cs[i])
            + Rn(68, 112 + i * 70, 84 - i * 8, 9, 4, INK) + Rn(68, 130 + i * 70, 60, 7, 3, "#B9BCD3") for i in range(4)) + Rn(60, 386, 76, 8, 4, "#B9BCD3"))


def ui_form():
    return (Rn(20, 50, 120, 14, 7, INK) + "".join(Rn(20, 96 + i * 64, 80, 7, 3, "#B9BCD3") + R(20, 110 + i * 64, 156, 36, 10, WHITE) for i in range(3))
            + R(20, 316, 156, 44, 22, COBALT) + Rn(66, 334, 64, 8, 4, WHITE) + Rn(52, 380, 92, 7, 3, "#B9BCD3"))


def ui_bars():
    cs = [CORAL, COBALT, AMBER]
    return (Rn(20, 46, 96, 12, 6, INK) + R(20, 76, 156, 70, 16, YELLOW) + Rn(36, 94, 80, 10, 5, INK) + Rn(36, 116, 110, 8, 4, INK, .5)
            + "".join(Rn(20, 176 + i * 58, 70, 8, 4, INK) + Rn(20, 194 + i * 58, 156, 14, 7, WHITE) + Rn(20, 194 + i * 58, [98, 40, 62][i], 14, 7, cs[i]) for i in range(3))
            + R(20, 356, 156, 40, 20, COBALT) + Rn(62, 372, 72, 8, 4, WHITE))


def ui_history():
    return (Rn(20, 46, 86, 12, 6, INK) + R(20, 74, 156, 110, 14, WHITE) + Ln("M 34 160 L 64 138 L 92 148 L 122 112 L 160 98", 5, COBALT) + C(160, 98, 6, YELLOW)
            + "".join(R(20, 202 + i * 62, 156, 48, 12, WHITE) + C(44, 226 + i * 62, 11, [PINK, MINT, SKY][i]) + Rn(66, 216 + i * 62, 70, 8, 4, INK) + Rn(66, 232 + i * 62, 94, 6, 3, "#B9BCD3") for i in range(3)))


# ------------------------------------------------------------------ people (origin = centre of the face)
def face(skin=1, hair="bun", hc=0, shirt=COBALT, eyes="closed", mouth="smile", extras=(), hij=PINK):
    sk, h, o = SK[skin], HR[hc], []
    if hair == "long":
        o.append(R(-110, -110, 220, 310, 100, h))
    if hair == "bob":
        o.append(R(-106, -112, 212, 200, 86, h))
    if hair == "bun":
        o.append(C(0, -130, 42, h))
    if hair == "curly":
        o += [C(112 * math.cos(a), -22 + 112 * math.sin(a), 40, h) for a in [math.radians(d) for d in range(180, 361, 30)]]
    o.append(P("M -174 320 V 214 Q -174 152 -84 140 H 84 Q 174 152 174 214 V 320 Z", shirt))
    if hair == "hijab":
        o.append(P("M 0 -134 C 100 -134 126 -52 120 22 C 116 78 150 112 196 150 V 320 H -196 V 150 C -150 112 -116 78 -120 22 C -126 -52 -100 -134 0 -134 Z", hij))
        o.append(E(0, 4, 72, 90, sk))
        o.append(Ln("M -62 -44 Q 0 -86 62 -44", 4))
    else:
        o.append(P("M -30 70 V 142 Q 0 168 30 142 V 70 Z", sk))
        o += [C(-86, 6, 13, sk), C(86, 6, 13, sk), E(0, 0, 86, 102, sk)]
        if hair in ("bun", "long"):
            o.append(P("M -88 -4 C -98 -72 -60 -114 4 -112 C 66 -110 98 -68 88 -4 C 70 -58 30 -76 -18 -68 C -54 -62 -76 -40 -88 -4 Z", h))
        if hair == "bob":
            o.append(P("M -88 -8 C -98 -78 -56 -114 0 -114 C 56 -114 98 -78 88 -8 L 86 -48 Q 0 -22 -86 -48 Z", h))
        if hair == "short":
            o.append(P("M -89 -14 C -102 -82 -58 -120 2 -118 C 64 -116 102 -80 89 -14 C 84 -54 60 -72 24 -74 C -20 -76 -52 -82 -74 -58 C -84 -46 -87 -32 -89 -14 Z", h))
        if hair == "curly":
            o += [C(-52, -90, 30, h), C(0, -104, 32, h), C(52, -90, 30, h)]
    if "cuc" in extras:
        o += [C(-31, 0, 23, "#8FD98A"), C(-31, 0, 11, "#D9F5CC"), C(31, 0, 23, "#8FD98A"), C(31, 0, 11, "#D9F5CC")]
    elif "glasses" in extras:
        o += [R(-66, -18, 54, 36, 14, INK), R(12, -18, 54, 36, 14, INK), Ln("M -12 -4 H 12", 5), Ln("M -56 -8 l 10 -6 M 22 -8 l 10 -6", 4, WHITE)]
    else:
        o.append(Ln("M -46 -26 q 14 -8 28 -2 M 18 -28 q 14 -6 28 2", 4))
        if eyes == "closed":
            o.append(Ln("M -44 -2 q 13 11 26 0 M 18 -2 q 13 11 26 0"))
        elif eyes == "open":
            o += [Cn(-31, 0, 7.5, INK), Cn(31, 0, 7.5, INK), Cn(-29, -2, 2.5, WHITE), Cn(33, -2, 2.5, WHITE)]
        else:  # worried
            o += [Cn(-31, 2, 7, INK), Cn(31, 2, 7, INK), Ln("M -46 -22 l 26 -8 M 46 -22 l -26 -8", 4, SK[skin])]
    o.append(Ln("M 2 8 q -8 20 4 24", 4))
    o += [Cn(-50, 30, 15, CORAL, .32), Cn(50, 30, 15, CORAL, .32)]
    o.append({"smile": Ln("M -20 46 Q 0 62 20 46"), "grin": P("M -22 44 Q 0 72 22 44 Z", WHITE), "flat": Ln("M -14 52 H 14"),
              "oh": C(0, 52, 8, CORAL), "sad": Ln("M -16 56 Q 0 44 16 56")}[mouth])
    if "band" in extras:
        o += [R(-94, -90, 188, 36, 18, WHITE), C(4, -104, 18, WHITE), Ln("M -60 -72 H -30 M 40 -72 H 60", 3)]
    if "dots" in extras:
        o += [C(-50, 28, 10, WHITE), C(50, 28, 10, WHITE), C(0, -46, 10, WHITE), C(2, 24, 7, WHITE), C(0, 72, 8, WHITE)]
    if "shine" in extras:
        o.append(Ln("M -28 -60 q 28 -14 56 0 M -62 16 q 4 -12 14 -16 M 62 16 q -4 -12 -14 -16 M 10 6 v 12 M -12 76 q 12 6 24 0", 6, WHITE, 'opacity=".9"'))
    if "tshine" in extras:
        o.append(Ln("M -28 -60 q 28 -14 56 0 M 10 4 v 14 M -10 76 q 10 5 20 0", 6, WHITE, 'opacity=".9"'))
    if "flakes" in extras:
        o.append(Ln("M -66 22 l 8 -6 l 8 6 l 8 -6 M 42 22 l 8 -6 l 8 6 l 8 -6 M -18 -58 l 8 -6 l 8 6 l 8 -6 l 8 6", 3.5, WHITE))
    if "spots" in extras:
        o += [Cn(x, y, 4.5, CORAL) for x, y in [(-56, 18), (-44, 36), (-62, 40), (50, 14), (60, 34), (44, 42), (-12, -52), (16, -60), (8, 70)]]
    if "marks" in extras:
        o += [Cn(x, y, 6, SK[min(skin + 2, 4)], .55) for x, y in [(-54, 22), (-40, 40), (56, 20), (42, 38), (-8, -54), (20, -48)]]
    if "patch" in extras:
        o += [C(60, 58, 11, WHITE), Ln("M 78 70 l 30 20", 4)]
    if "hat" in extras:
        o += [E(0, -74, 160, 34, YELLOW), P("M -76 -78 C -76 -158 76 -158 76 -78 Z", YELLOW), Ln("M -74 -92 Q 0 -74 74 -92", 8, CORAL)]
    if "scan" in extras:
        o.append(Ln("M -140 -100 V -150 H -90 M 140 -100 V -150 H 90 M -140 100 V 150 H -90 M 140 100 V 150 H 90", 9, YELLOW))
        o.append(Rn(-140, -14, 280, 10, 5, YELLOW, .85))
    return "".join(o)


# ------------------------------------------------------------------ backgrounds and picture assembly
def bg(W, H, c, pat=None, c2=WHITE):
    s = f'<rect width="{W}" height="{H}" fill="{c}"/>'
    if pat == "tiles":
        s += "".join(f'<path d="M {x} 0 V {H}" stroke="{c2}" stroke-width="4" opacity=".6"/>' for x in range(0, W + 1, 75))
        s += "".join(f'<path d="M 0 {y} H {W}" stroke="{c2}" stroke-width="4" opacity=".6"/>' for y in range(0, H + 1, 75))
    if pat == "dots":
        s += "".join(Cn(x + (22 if (y // 44) % 2 else 0), y, 5, c2, .55) for y in range(22, H, 44) for x in range(22, W, 44))
    if pat == "stripes":
        s += "".join(f'<path d="M {x} 0 L {x - H} {H}" stroke="{c2}" stroke-width="18" opacity=".3"/>' for x in range(0, W + H, 70))
    if pat == "rays":
        cx, cy = W / 2, H * .52
        s += "".join(f'<path d="M {cx} {cy} L {cx + 1200 * math.cos(a):.0f} {cy + 1200 * math.sin(a):.0f} L {cx + 1200 * math.cos(a + .2):.0f} {cy + 1200 * math.sin(a + .2):.0f} Z" fill="{c2}" opacity=".3"/>'
                     for a in [i * math.pi / 8 for i in range(16)])
    if pat == "arch":
        s += f'<path d="M {W * .16} {H} V {H * .42} A {W * .34} {W * .34} 0 0 1 {W * .84} {H * .42} V {H} Z" fill="{c2}" opacity=".55"/>'
    if pat == "circle":
        s += Cn(W / 2, H * .46, min(W, H) * .36, c2, .5)
    if pat == "blob":
        s += f'<path d="M {W * .2} {H * .3} C {W * .3} {H * .05} {W * .8} {H * .1} {W * .85} {H * .4} C {W * .95} {H * .7} {W * .6} {H * .9} {W * .4} {H * .8} C {W * .1} {H * .75} {W * .05} {H * .5} {W * .2} {H * .3} Z" fill="{c2}" opacity=".5"/>'
    return s


def floor(W, H, h, c):
    return Rn(0, H - h, W, h, 0, c) + Ln(f"M 0 {H - h} H {W}")


GRAIN = ('<filter id="gr" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="7"/>'
         '<feColorMatrix values="0 0 0 0 .08  0 0 0 0 .08  0 0 0 0 .2  0 0 0 .13 0"/></filter>')
PICS = {}


def pic(name, W, H, *layers):
    PICS[name] = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{GRAIN}</defs>'
                  + "".join(layers) + f'<rect width="{W}" height="{H}" filter="url(#gr)"/></svg>')


def still(name, c, pat, fl, items, deco="", W=600, H=720, fh=170, c2=WHITE):
    base = H - fh + 46
    body = "".join(G(it[0], it[1], base + (it[4] if len(it) > 4 else 0), it[2], it[3] if len(it) > 3 else 0) for it in items)
    pic(name, W, H, bg(W, H, c, pat, c2), floor(W, H, fh, fl), deco, body)


def portrait(name, c, pat, f, deco="", W=600, H=720, s=1.5, y=None, c2=WHITE, front=""):
    pic(name, W, H, bg(W, H, c, pat, c2), deco, G(f, W / 2, y if y else H * .47, s), front)


def sp(x, y, s=1, c=WHITE, r=0):
    return G(sparkle(c), x, y, s, r)


def bub(x, y, r):
    return G(bubble(r), x, y)


# ================================================================== THE PICTURES
# ---- home
portrait("hero-scan", COBALT, "tiles", face(2, "bun", 0, PINK, extras=("scan",)), front=sp(90, 110, 1.1, YELLOW) + sp(520, 600, .8) + G(check(GREEN, 30), 500, 120), c2="#5B70FF")
still("hero-shelf", PINK, "arch", YELLOW, [(pump(WHITE, COBALT), 150, 1.05), (dropper(AMBER), 300, 1.15), (jar(MINT, COBALT), 455, 1.0), (sprig(), 545, .9, 12)],
      sp(110, 130, 1) + sp(500, 210, .7, YELLOW) + bub(470, 110, 26))
pic("hero-texture", 600, 600, bg(600, 600, YELLOW, "dots"), P("M 90 330 C 60 200 200 110 330 150 C 470 110 560 230 520 350 C 560 470 420 540 300 500 C 170 540 60 450 90 330 Z", WHITE),
    Ln("M 170 300 C 230 230 330 220 400 270 M 200 380 C 270 420 360 410 420 360", 7, PINK), G(drop(SKY), 150, 150, .9, -18), G(drop(PINK), 480, 470, .8, 20), sp(470, 130, .9, COBALT), bub(120, 480, 30))
still("shelf-chaos", MINT, "tiles", WOOD, [(tube(PINK), 70, .8, -8), (pump(LILAC), 165, .85), (dropper(COBALT, WHITE, YELLOW), 262, .9), (jar(YELLOW, CORAL), 370, .8),
      (spf(), 470, .8), (mist(SKY), 545, .8, 6)], G(qbubble(), 130, 190, 1, -8) + G(qbubble(PINK), 330, 150, 1.1, 6) + G(qbubble(WHITE), 500, 230, .9, -4), W=600, H=640)
for nm, ui, c, extra in [("phone-quiz", ui_quiz(), YELLOW, G(clipboard(PINK), 480, 520, .7, 10)), ("phone-selfie", ui_scan(), PINK, G(camera(), 110, 560, .6, -12)),
                         ("phone-routine", ui_routine(), MINT, G(dropper(AMBER), 500, 690, .7, 8)), ("phone-signup", ui_form(), SKY, G(key(), 100, 590, .7, -20)),
                         ("phone-bars", ui_bars(), LILAC, G(magnifier(), 470, 540, .7)), ("phone-history", ui_history(), PEACH, G(calendar(), 480, 560, .6, 8))]:
    pic(nm, 600, 720, bg(600, 720, c, "circle"), extra, G(phone(ui), 300, 640, 1.22, -4), sp(100, 120, .9, WHITE if c != YELLOW else COBALT), sp(510, 150, .6))
still("scene-am", SKY, None, PEACH, [(window(False), 210, 1.15, 0, -44), (spf(), 440, .85), (jar(PINK, WHITE), 530, .6)], G(cloud(), 500, 130, .8), fh=150)
still("scene-pm", NIGHT, None, COBALT, [(window(True), 210, 1.15, 0, -44), (dropper(LILAC, WHITE, PINK), 440, .9), (jar(MINT, YELLOW), 535, .6)],
      "".join(Cn(x, y, 4, WHITE) for x, y in [(420, 90), (520, 170), (470, 260), (560, 60), (390, 200)]), fh=150)
for nm, sk, hair, hc, sh, ex, c, pat, deco in [
        ("type-oily", 2, "long", 0, YELLOW, ("shine",), SKY, "dots", G(drop(YELLOW), 500, 130, .9, 14) + G(drop(YELLOW), 90, 560, .6, -10)),
        ("type-dry", 0, "bob", 2, MINT, ("flakes",), PEACH, "stripes", G(cloud(), 480, 120, .8) + sp(90, 150, .8, COBALT)),
        ("type-combo", 3, "curly", 0, PINK, ("tshine",), LILAC, "dots", Ln("M 300 60 V 660 M 60 300 H 540", 4, WHITE, 'stroke-dasharray="4 18" opacity=".8"')),
        ("type-normal", 1, "hijab", 0, COBALT, (), MINT, "rays", G(check(GREEN, 30), 500, 130) + sp(90, 140, .9))]:
    portrait(nm, c, pat, face(sk, hair, hc, sh, extras=ex, hij=CORAL if hair == "hijab" else PINK), deco)

# ---- how it works
still("how-crop", LILAC, "tiles", PINK, [], G(R(-150, -150, 300, 300, 0, COBALT) + G(face(1, "short", 1, YELLOW, "open"), 0, 10, .95)
      + Ln("M -150 -150 h 40 M -150 -150 v 40 M 150 -150 h -40 M 150 -150 v 40 M -150 150 h 40 M -150 150 v -40 M 150 150 h -40 M 150 150 v -40", 10, YELLOW), 300, 300)
      + G(tag(YELLOW, "224"), 300, 560, 1.1) + Ln("M 120 480 H 480 M 120 468 V 492 M 480 468 V 492", 5), fh=120)
pic("how-engine", 600, 720, bg(600, 720, YELLOW, "stripes"), G(gear(LILAC, 70), 210, 250, 1, 10), G(gear(PINK, 50), 370, 340, 1, 0), G(gear(MINT, 40), 250, 430),
    G(clipboard(WHITE), 130, 590, .6, -10), G(dropper(COBALT, WHITE, CORAL), 470, 690, .9, 6), Ln("M 190 560 C 260 520 330 600 400 560", 6, INK, 'stroke-dasharray="2 16"'), sp(480, 130, 1), sp(90, 110, .7, COBALT))
pic("how-filter", 600, 720, bg(600, 720, PINK, "dots"), G(dropper(AMBER), 150, 250, .62, -14), G(jar(MINT, COBALT), 300, 190, .62), G(tube(YELLOW), 450, 250, .56, 14),
    G(cross(), 150, 110, .8), G(funnel(LILAC), 300, 360, 1.5), G(pump(WHITE, COBALT), 300, 700, .62), G(check(), 400, 640, .9), sp(90, 560, .9), sp(520, 470, .7, YELLOW))
still("how-routine", MINT, "arch", WHITE, [(pump(SKY), 100, .78), (dropper(AMBER), 240, .85), (jar(PINK, COBALT), 380, .8), (spf(), 510, .8)],
      "".join(G(C(0, 0, 30, YELLOW) + T(0, 11, str(i + 1), 32), 100 + i * 137, 250) for i in range(4)) + Ln("M 140 250 H 196 M 278 250 H 334 M 416 250 H 472", 5, INK, 'stroke-dasharray="2 14"'), c2=WHITE)
pic("how-privacy", 600, 720, bg(600, 720, COBALT, "tiles", "#5B70FF"), G(R(-130, -160, 260, 320, 14, WHITE) + R(-110, -140, 220, 230, 6, SKY) + G(face(3, "bob", 0, PINK), 0, -40, .62) + Ln("M -90 122 H 60", 6), 280, 330, 1, -6),
    G(lock(), 430, 500, 1.6, 8), sp(100, 110, 1, YELLOW), sp(500, 150, .7), G(check(GREEN, 30), 120, 600))
for nm, ex, c in [("selfie-good", "", MINT), ("selfie-dark", "dark", SKY), ("selfie-blur", "blur", PINK), ("selfie-far", "far", YELLOW)]:
    f = G(face(2, "bun", 0, COBALT, "open"), 200, 190 if ex != "far" else 250, .95 if ex != "far" else .3)
    if ex == "blur":
        f = f'<filter id="bl"><feGaussianBlur stdDeviation="7"/></filter><g filter="url(#bl)">{f}</g>'
    pic(nm, 400, 400, bg(400, 400, c, "tiles"), f, Rn(0, 0, 400, 400, 0, "#0A0B24", .72) if ex == "dark" else "")

# ---- features
pic("feat-analysis", 720, 600, bg(720, 600, LILAC, "dots"), G(R(-150, -200, 300, 400, 24, COBALT) + G(face(2, "long", 1, YELLOW, extras=("scan",)), 0, -10, .8), 210, 300, 1, -4),
    G(R(-150, -120, 300, 240, 20, WHITE) + "".join(Rn(-120, -84 + i * 60, 90, 10, 5, INK) + Rn(-120, -64 + i * 60, 240, 18, 9, TILE) + Rn(-120, -64 + i * 60, [200, 90, 140][i], 18, 9, [CORAL, COBALT, AMBER][i]) for i in range(3)), 520, 330, 1, 5), sp(600, 110, 1, YELLOW), sp(400, 90, .6))
pic("feat-photo", 720, 600, bg(720, 600, YELLOW, "rays"), G(camera(COBALT), 360, 310, 2.1, -6), G(check(GREEN, 44), 560, 150), G(sun(26), 130, 130), sp(120, 480, 1), sp(620, 470, .8, PINK))
pic("feat-allergy", 720, 600, bg(720, 600, MINT, "tiles"), G(shield(COBALT), 360, 300, 2.5), G(mist(PINK), 130, 520, .9, -12), G(cross(), 180, 250, 1.1),
    G(sprig(GREEN), 610, 520, 1, 14), G(cross(), 590, 250, 1.1), sp(120, 110, .9, YELLOW), sp(620, 110, .7))
pic("feat-conflict", 720, 600, bg(720, 600, PINK, "stripes"), floor(720, 600, 120, WHITE), G(dropper(AMBER), 190, 520, 1.3, -6), G(dropper(COBALT, WHITE, YELLOW), 530, 520, 1.3, 6),
    G(bolt(), 360, 270, 2.2), G(cross(CORAL, 30), 360, 440), sp(110, 110, .9), sp(620, 130, .8, COBALT))
pic("feat-explain", 720, 600, bg(720, 600, SKY, "dots"), floor(720, 600, 120, YELLOW), G(pump(WHITE, COBALT), 200, 540, 1.35),
    G(R(-170, -110, 340, 200, 28, WHITE) + P("M -120 86 L -160 130 L -70 88", WHITE) + Rn(-128, 80, 62, 9, 0, WHITE) + Ln("M -120 -60 H 120 M -120 -20 H 90 M -120 20 H 110", 9) + Ln("M -120 56 H 20", 9, CORAL), 490, 250), sp(620, 470, .9), sp(90, 120, .7, COBALT))
pic("feat-history", 720, 600, bg(720, 600, PEACH, "blob"), G(calendar(CORAL), 220, 300, 1.7, -6), G(chart(COBALT), 510, 330, 1.25, 5), sp(620, 120, 1, COBALT), sp(110, 500, .8))
pic("feat-admin", 720, 600, bg(720, 600, COBALT, "tiles", "#5B70FF"), floor(720, 600, 110, YELLOW), G(laptop(dash_screen()), 360, 520, 1.35), G(cup(PINK), 620, 520, .8), sp(110, 110, 1, YELLOW), sp(640, 150, .7))
pic("feat-safe", 720, 600, bg(720, 600, PINK, "rays"), G(heart(CORAL), 360, 300, 3.4), G(shield(WHITE, False), 360, 300, 1.1), G(check(GREEN, 30), 360, 300), G(dropper(LILAC, WHITE, YELLOW), 130, 560, .9, -10), G(cross(INK, 26), 180, 300), sp(600, 130, 1), sp(600, 480, .7, YELLOW))
pic("feat-budget", 720, 600, bg(720, 600, MINT, "dots"), floor(720, 600, 120, WHITE), G(coin(), 130, 500, 1.2), G(coin(), 190, 470, 1.2), G(coin(), 160, 420, 1.2),
    G(dropper(AMBER), 360, 540, 1.0), G(jar(PINK, COBALT), 520, 540, 1.0), G(tag(YELLOW, "Rs"), 560, 200, 1.2, -12), G(tag(WHITE, "Rs"), 300, 160, 1, 8), sp(110, 130, .9, COBALT))
pic("feat-hero", 720, 600, bg(720, 600, YELLOW, "tiles"), G(shield(COBALT), 150, 200, 1.3, -8), G(phone(ui_bars()), 360, 590, 1.12, 3), G(heart(), 590, 180, 1.3, 10), G(drop(SKY), 600, 440, 1.2), G(bolt(PINK), 130, 440, 1.3, -10), sp(250, 90, .7), sp(500, 80, .9, COBALT))

# ---- ingredients
still("ing-hero", MINT, "arch", PINK, [(sprig(GREEN, 5), 110, 1.35, -8), (dropper(AMBER), 300, 1.35), (flask(YELLOW), 490, 1.05)], G(molecule(), 480, 170, 1, 10) + sp(110, 120, 1), c2=WHITE)
pic("ing-hydrators", 600, 600, bg(600, 600, SKY, "dots"), G(drop(WHITE), 300, 290, 3.6), G(drop(COBALT), 130, 430, 1.2, -14), G(drop(MINT), 480, 150, 1.1, 16), bub(470, 440, 40), bub(120, 150, 28), sp(300, 300, 1, YELLOW))
pic("ing-exfoliants", 600, 600, bg(600, 600, PINK, "stripes"), floor(600, 600, 130, WHITE), G(beaker(CORAL), 190, 520, 1.6), G(testtube(YELLOW), 370, 520, 1.5, 8), G(testtube(LILAC), 450, 520, 1.3, 14), G(molecule(), 430, 170, 1.1), sp(110, 110, .9))
pic("ing-antiox", 600, 600, bg(600, 600, YELLOW, "rays"), floor(600, 600, 130, COBALT), G(citrus(AMBER), 170, 250, 1.7), G(citrus(YELLOW), 440, 190, 1.1), G(dropper(AMBER, WHITE, COBALT), 390, 540, 1.3), G(citrus(AMBER, 40), 150, 520, 1), sp(520, 380, .8))
pic("ing-retinoids", 600, 600, bg(600, 600, NIGHT, "dots", LILAC), floor(600, 600, 130, COBALT), G(moon(), 150, 170, 1.4), G(dropper(LILAC, WHITE, PINK), 330, 540, 1.5), G(jar(YELLOW, PINK), 500, 540, .7), sp(470, 150, 1, YELLOW), sp(520, 290, .6), sp(90, 340, .6))
pic("ing-soothers", 600, 600, bg(600, 600, MINT, "blob"), floor(600, 600, 130, PEACH), G(jar(WHITE, GREEN), 340, 540, 1.5), G(sprig(GREEN, 5), 130, 540, 1.5, -12), G(sprig(GREEN, 3), 520, 400, 1, 20), G(heart(PINK), 450, 160, 1), sp(120, 130, .9, YELLOW))
pic("ing-sunscreens", 600, 600, bg(600, 600, SKY, None), G(sun(80), 440, 170), G(cloud(), 150, 150, 1.1), floor(600, 600, 130, YELLOW), G(spf(YELLOW, CORAL), 250, 540, 1.5), G(face(1, "short", 0, WHITE, extras=("hat", "glasses")), 480, 500, .42))
pic("ing-label", 600, 720, bg(600, 720, LILAC, "tiles"), G(R(-150, -260, 300, 520, 60, WHITE) + R(-70, -330, 140, 76, 14, COBALT) + R(-118, -190, 236, 400, 12, TILE)
    + T(-100, -150, "INGREDIENTS", 22, INK, "start") + Ln("M -100 -120 H 100 M -100 -90 H 80 M -100 -60 H 96 M -100 -30 H 40", 6) + Rn(-104, -134, 150, 28, 8, YELLOW, .6)
    + T(-100, 30, "DIRECTIONS", 22, INK, "start") + Ln("M -100 60 H 100 M -100 90 H 60", 6) + C(-70, 160, 26, WHITE) + T(-70, 168, "12M", 18) + R(-20, 136, 110, 48, 8, WHITE) + Ln("M -8 150 v 20 M 4 150 v 20 M 12 150 v 20 M 26 150 v 20 M 40 150 v 20 M 52 150 v 20 M 66 150 v 20 M 76 150 v 20", 4), 300, 400),
    G(magnifier(SKY), 440, 250, 1.2), sp(90, 110, 1, YELLOW))
pic("ing-lab", 720, 600, bg(720, 600, COBALT, "tiles", "#5B70FF"), floor(720, 600, 130, PINK), G(flask(YELLOW), 170, 520, 1.5), G(beaker(MINT), 360, 520, 1.5), G(testtube(PINK), 510, 520, 1.5, -6), G(testtube(WHITE), 580, 520, 1.5, 6),
    G(molecule(YELLOW), 560, 150, 1), bub(170, 180, 30), bub(230, 120, 18), sp(380, 120, .9, YELLOW))
pic("ing-mix", 720, 600, bg(720, 600, YELLOW, "stripes"), floor(720, 600, 120, WHITE), G(dropper(LILAC, WHITE, PINK), 170, 520, 1.25, -8), G(tube(CORAL, WHITE), 550, 520, 1.2, 8),
    G(C(0, 0, 80, WHITE) + Ln("M -34 -34 L 34 34 M 34 -34 L -34 34", 16, CORAL), 360, 270), sp(110, 110, .9, COBALT), sp(620, 120, .8))

# ---- skin guide
portrait("guide-hero", PINK, "rays", face(1, "long", 2, YELLOW, extras=("band", "dots")), sp(90, 120, 1) + sp(520, 560, .8, COBALT) + G(jar(MINT, COBALT), 500, 690, .7) + bub(500, 130, 30))
pic("art-skin-type", 720, 540, bg(720, 540, SKY, "tiles"), floor(720, 540, 90, PEACH), G(mirror(G(face(2, "bob", 0, PINK, "open"), 0, -150, .62)), 250, 500, 1.35), G(pads(), 520, 480, 1.1), G(clock(YELLOW, 50), 560, 170), sp(110, 110, .8))
pic("art-order", 720, 540, bg(720, 540, MINT, "arch"), floor(720, 540, 110, WHITE), "".join(G(it, 130 + i * 155, 470, .78) for i, it in enumerate([pump(SKY), dropper(AMBER), jar(PINK, COBALT), spf()])),
    "".join(G(C(0, 0, 26, YELLOW) + T(0, 10, str(i + 1), 28), 130 + i * 155, 140) for i in range(4)) + Ln("M 166 140 H 250 M 320 140 H 404 M 476 140 H 560", 5, INK, 'stroke-dasharray="2 14"'))
pic("art-mix", 720, 540, bg(720, 540, LILAC, "stripes"), floor(720, 540, 110, YELLOW), G(dropper(AMBER), 200, 480, 1.1, -8), G(beaker(CORAL), 520, 480, 1.3, 6), G(bolt(), 360, 240, 1.9), G(cross(CORAL, 26), 360, 390), sp(110, 100, .8), sp(620, 110, .8, COBALT))
pic("art-sunscreen", 720, 540, bg(720, 540, YELLOW, "rays"), G(sun(60), 600, 120), G(face(3, "long", 0, COBALT, extras=("hat", "glasses"), mouth="grin"), 280, 300, 1.25), G(spf(WHITE, CORAL), 590, 520, 1.05, 8))
pic("art-patch", 720, 540, bg(720, 540, MINT, "dots"), G(face(1, "hijab", 0, COBALT, "open", extras=("patch",), hij=LILAC), 270, 300, 1.25), G(clock(WHITE, 70), 570, 200) + T(570, 330, "24 h", 40), G(tube(PINK, WHITE), 590, 530, .7, 14))
pic("art-acne", 720, 540, bg(720, 540, PEACH, "blob"), G(face(2, "curly", 1, MINT, "open", "flat", extras=("spots",)), 260, 300, 1.2), G(dropper(COBALT, WHITE, YELLOW), 560, 500, 1.15, 6), G(heart(CORAL), 590, 130, .9, 10), sp(120, 90, .8, COBALT))
pic("season-summer", 600, 600, bg(600, 600, YELLOW, "rays"), G(sun(90), 300, 240), G(thermo(), 120, 420, 1.3, -8), G(spf(WHITE, COBALT), 470, 590, 1.1, 6), G(drop(SKY), 500, 150, .8))
pic("season-monsoon", 600, 600, bg(600, 600, SKY, "stripes"), G(cloud(), 200, 130, 1.3), G(cloud(), 430, 190, 1), G(umbrella(), 300, 330, 1.6), "".join(G(drop(COBALT), x, y, .45) for x, y in [(90, 300), (150, 430), (500, 400), (520, 290), (430, 520), (120, 540)]))
pic("season-winter", 600, 600, bg(600, 600, LILAC, "dots"), G(face(0, "bob", 3, COBALT, extras=("flakes",)), 300, 250, 1.1), G(scarf(CORAL), 300, 420, 1.9), G(jar(WHITE, PINK), 500, 590, .8), sp(100, 110, 1), sp(510, 120, .8), sp(90, 470, .6))

# ---- pricing
pic("price-hero", 720, 600, bg(720, 600, YELLOW, "dots"), floor(720, 600, 120, COBALT), G(tag(PINK, "0"), 220, 190, 2, -10), G(tag(WHITE, "Rs"), 520, 150, 1.4, 8), G(pump(WHITE, CORAL), 250, 540, 1.1), G(dropper(AMBER), 400, 540, 1.1), G(jar(MINT, PINK), 550, 540, 1), sp(110, 400, .9), sp(630, 350, .8))
pic("price-free", 600, 600, bg(600, 600, PINK, "rays"), G(gift(YELLOW), 300, 360, 2.2), sp(110, 120, 1), sp(500, 110, .8, COBALT), sp(500, 500, .7), G(heart(), 110, 480, .8, -10))
pic("price-premium", 600, 600, bg(600, 600, LILAC, "tiles"), G(calendar(COBALT), 220, 300, 1.6, -6), G(phone(ui_history()), 440, 590, .95, 6), sp(110, 110, 1, YELLOW), sp(520, 110, .8))
pic("price-clinic", 600, 600, bg(600, 600, MINT, None), floor(600, 600, 130, PEACH), G(R(-170, -260, 340, 260, 8, WHITE) + P("M -190 -260 H 190 L 160 -310 H -160 Z", COBALT) + R(-40, -130, 80, 130, 6, SKY) + R(-140, -200, 70, 70, 6, SKY) + R(70, -200, 70, 70, 6, SKY)
    + C(0, -200, 34, CORAL) + Ln("M 0 -218 V -182 M -18 -200 H 18", 9, WHITE), 300, 500), G(plant(), 90, 500, .8), G(plant(YELLOW), 520, 500, .7), G(cloud(), 480, 110, .8))
pic("price-calc", 720, 600, bg(720, 600, SKY, "stripes"), floor(720, 600, 120, WHITE), G(receipt(), 200, 320, 1.8, -6), G(coin(), 430, 500, 1.3), G(coin(), 500, 460, 1.3), G(coin(), 470, 400, 1.3), G(coin(), 560, 510, 1.1),
    G(tube(PINK), 620, 320, .7, 16), sp(420, 130, 1, YELLOW), sp(110, 110, .7))
still("price-waste", PEACH, "tiles", LILAC, [(tube(PINK), 90, .75, -10), (jar(YELLOW, CORAL), 200, .75), (mist(SKY), 300, .8), (pump(MINT), 395, .75), (dropper(COBALT, WHITE, YELLOW), 490, .8)],
      G(trash(WHITE), 300, 200, 1.4) + sp(100, 110, .8, COBALT) + sp(510, 130, .9), W=600, H=600)

# ---- about
pic("about-hero", 720, 600, bg(720, 600, MINT, "tiles"), floor(720, 600, 120, WOOD), G(laptop(code_screen()), 330, 520, 1.25), G(cup(YELLOW), 610, 520, .9), G(books(), 100, 520, .7), G(notes(), 590, 180, 1), G(bulb(), 130, 190, .9, -8))
pic("about-problem", 600, 600, bg(600, 600, YELLOW, "dots"), G(face(2, "long", 1, COBALT, "worry", "sad"), 300, 300, 1.25), G(qbubble(WHITE), 110, 170, 1, -10), G(qbubble(PINK), 500, 150, 1.1, 8), G(tube(PINK), 90, 590, .6, -12), G(dropper(AMBER), 520, 590, .7, 10))
pic("about-idea", 600, 600, bg(600, 600, COBALT, "rays", "#5B70FF"), G(bulb(YELLOW), 300, 300, 2.3), G(phone(ui_scan(3)), 480, 600, .6, 10), sp(110, 110, 1, YELLOW), sp(110, 480, .8), G(heart(PINK), 500, 130, .8))
pic("about-proposal", 600, 600, bg(600, 600, PINK, "stripes"), G(docs(), 300, 300, 2.1), G(check(GREEN, 40), 470, 170), G(cup(WHITE), 110, 560, .8), sp(110, 110, .9, YELLOW))
pic("about-srs", 600, 600, bg(600, 600, LILAC, "tiles"), G(board(), 300, 300, 1.45), G(notes(), 480, 500, .8), sp(100, 110, .9))
pic("about-proto", 600, 600, bg(600, 600, YELLOW, "arch"), floor(600, 600, 110, COBALT), G(laptop(code_screen()), 300, 520, 1.2), G(phone(ui_routine()), 500, 540, .55, 8), sp(110, 110, .9, COBALT))
pic("about-model", 600, 600, bg(600, 600, MINT, "dots"), G(R(-220, -170, 440, 340, 30, WHITE), 300, 300), G(net(), 300, 300, 1.5), G(face(1, "bun", 0, PINK), 70, 300, .3), G(tag(YELLOW, "oily"), 520, 530, 1, -6), sp(500, 90, .9, COBALT))
pic("about-campus", 900, 560, bg(900, 560, SKY, None), G(sun(44), 760, 110), G(cloud(), 170, 110, 1.1), G(cloud(), 560, 80, .7), floor(900, 560, 90, MINT), G(building(), 450, 480, 1.35), G(tree(), 110, 480, 1.2), G(tree(), 800, 480, 1.3), G(tree(), 720, 480, .8))
pic("about-team", 720, 600, bg(720, 600, PEACH, "dots"), floor(720, 600, 110, WHITE), G(face(1, "hijab", 0, COBALT, hij=PINK), 170, 300, .78), G(face(2, "long", 0, YELLOW, "open", "grin"), 360, 280, .78), G(face(2, "short", 0, MINT, "open"), 550, 300, .78), G(laptop(code_screen()), 360, 590, .7))

# ---- faq / contact / privacy / sign in
pic("faq-hero", 720, 600, bg(720, 600, LILAC, "tiles"), G(qbubble(YELLOW), 200, 260, 2.3, -8), G(speech(WHITE, 150, 100, "!"), 520, 330, 1.7, 6), G(qbubble(PINK), 560, 150, 1, 10), G(face(3, "bun", 0, COBALT, "open", "oh"), 330, 520, .6), sp(100, 110, .9), sp(640, 470, .8, YELLOW))
pic("faq-account", 600, 600, bg(600, 600, YELLOW, "dots"), G(idcard(), 300, 250, 1.8, -6), G(key(), 300, 470, 1.5, -14), sp(110, 110, .9, COBALT), sp(500, 480, .8))
pic("faq-safety", 600, 600, bg(600, 600, PINK, "rays"), G(shield(COBALT), 300, 290, 2.6), G(heart(YELLOW), 480, 470, .9, 10), sp(110, 120, 1), sp(500, 110, .7, COBALT))
pic("faq-help", 600, 600, bg(600, 600, MINT, "stripes"), G(speech(WHITE, 220, 130), 240, 250, 1.3, -4) + Ln("M 150 170 H 330 M 150 210 H 280", 9), G(speech(COBALT, 200, 110, flip=-1), 380, 430, 1.2, 4) + Ln("M 300 372 H 450 M 300 404 H 400", 8, WHITE), G(heart(), 500, 140, .8), sp(100, 480, .8, YELLOW))
pic("contact-hero", 720, 600, bg(720, 600, SKY, "tiles"), G(envelope(), 300, 330, 2, -6), G(heart(), 300, 350, 1), G(plane(YELLOW), 560, 160, 1.3, -10), Ln("M 470 230 C 420 280 440 330 380 350", 5, INK, 'stroke-dasharray="2 14"'), G(cloud(), 130, 120, .8), sp(620, 470, .9), sp(110, 500, .7, COBALT))
pic("contact-inbox", 600, 600, bg(600, 600, PINK, "dots"), floor(600, 600, 110, YELLOW), G(laptop(mail_screen()), 300, 520, 1.2), G(plane(WHITE), 480, 130, .9, -12), sp(110, 110, .9))
pic("contact-reply", 600, 600, bg(600, 600, YELLOW, "stripes"), G(speech(WHITE, 240, 140), 240, 260, 1.2, -4), G(face(2, "short", 0, COBALT, "open"), 150, 200, .28), Ln("M 220 160 H 340 M 220 200 H 310", 8),
    G(speech(COBALT, 240, 130, flip=-1), 370, 470, 1.2, 4), Ln("M 270 400 H 440 M 270 436 H 400", 8, WHITE), G(clock(WHITE, 44), 500, 130), sp(90, 480, .8, COBALT))
pic("contact-map", 720, 600, bg(720, 600, MINT, None), Ln("M 0 150 C 200 120 300 260 720 200 M 0 420 C 240 460 420 340 720 430 M 200 0 C 240 200 160 400 260 600 M 520 0 C 480 220 560 380 500 600", 26, WHITE),
    Rn(60, 220, 110, 130, 12, PINK, .9), Rn(300, 60, 150, 90, 12, YELLOW, .9), Rn(560, 260, 110, 120, 12, LILAC, .9), Rn(320, 440, 130, 110, 12, SKY, .9), G(building(), 380, 330, .42), G(pin(), 380, 150, 1.5), sp(110, 110, .8, COBALT))
pic("contact-clock", 600, 600, bg(600, 600, LILAC, "rays"), G(clock(WHITE, 62), 300, 280, 2.6), G(calendar(CORAL), 480, 480, .8, 8), G(cup(YELLOW), 110, 560, .8), sp(110, 110, .9), sp(500, 110, .7, YELLOW))
pic("priv-hero", 720, 600, bg(720, 600, COBALT, "tiles", "#5B70FF"), G(lock(YELLOW), 360, 330, 3.2), G(shield(PINK), 590, 170, .9, 10), G(key(WHITE), 110, 470, .9, -24), sp(120, 120, 1, YELLOW), sp(620, 480, .8))
pic("priv-consent", 600, 600, bg(600, 600, YELLOW, "dots"), G(R(-180, -150, 360, 300, 20, WHITE) + R(-150, -110, 60, 60, 12, GREEN) + Ln("M -136 -80 l 12 14 l 22 -28", 8, WHITE) + Ln("M -66 -94 H 140 M -66 -66 H 90", 8)
    + R(-150, -10, 300, 120, 12, SKY) + G(face(1, "bob", 1, PINK), -90, 50, .32) + Ln("M -30 30 H 120 M -30 62 H 80", 7), 300, 300, 1, -4), sp(100, 100, .9, COBALT), sp(510, 500, .8))
pic("priv-store", 600, 600, bg(600, 600, MINT, "tiles"), G(database(), 300, 320, 2.2), G(lock(), 440, 440, 1, 8), G(cloud(), 140, 130, .9), sp(500, 120, .9, YELLOW))
pic("priv-delete", 600, 600, bg(600, 600, PINK, "stripes"), G(trash(WHITE), 300, 340, 2.2), G(R(-50, -60, 100, 120, 8, SKY) + G(face(2, "bun", 0, COBALT), 0, -6, .26), 300, 150, 1, 12), Ln("M 300 230 V 250", 6, INK, 'stroke-dasharray="2 12"'), sp(110, 120, .9), sp(500, 480, .8, YELLOW))
pic("priv-control", 600, 600, bg(600, 600, LILAC, "dots"), G(R(-200, -190, 400, 380, 26, WHITE) + "".join(Ln(f"M -160 {-120 + i * 110} H {-20 - i * 20}", 9) + G(toggle(i != 1), 110, -120 + i * 110, .9) for i in range(3)), 300, 300, 1, -3), sp(100, 100, .9, YELLOW), sp(520, 520, .8))
portrait("auth-login", COBALT, "rays", face(3, "curly", 0, YELLOW, "open", "grin"), G(key(YELLOW), 120, 600, .9, -20) + sp(100, 110, 1, YELLOW) + sp(510, 130, .8) + G(heart(PINK), 500, 580, .8), c2="#5B70FF")
portrait("auth-register", PINK, "tiles", face(1, "hijab", 0, YELLOW, extras=("dots",), hij=COBALT), sp(90, 120, 1, YELLOW) + sp(520, 110, .8) + G(dropper(AMBER), 500, 700, .7, 8) + G(jar(MINT, COBALT), 100, 700, .6))
portrait("notfound", YELLOW, "dots", face(2, "bob", 1, COBALT, "worry", "oh"), G(qbubble(WHITE), 480, 200, 1.2, 8) + G(magnifier(), 110, 560, .9), W=600, H=600, s=1.2)


def write_pictures(out_dir=OUT) -> int:
    """Write all pictures as .svg files and return how many were written."""
    os.makedirs(out_dir, exist_ok=True)
    for name, svg in PICS.items():
        with open(os.path.join(out_dir, name + ".svg"), "w", encoding="utf-8") as fh:
            fh.write(svg)
    return len(PICS)


if __name__ == "__main__":
    print(f"{write_pictures()} pictures written to {os.path.normpath(OUT)}")
