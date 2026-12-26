#!/usr/bin/env python3
"""Generates assets/banner.svg and assets/banner-mobile.svg.

Run: python3 tools/build_assets.py
Drawn on an isometric grid: +x runs right and down, +y left and down, +z up.
Motion is CSS only and stops under prefers-reduced-motion.
"""
import html
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
NAVY, STEEL, SLATE, WHITE, GREEN = '#0F2A4A', '#2B5B84', '#1E293B', '#F8FAFC', '#10B981'
NAME = 'Mohomed Umair'
ROLE = 'Operations Support Specialist (L3)'
FOCUS = 'Azure, Microsoft 365, Sophos and hybrid cloud'
STATUS = 'Open to global remote'
ZONE = 'UTC+5:30'

C = math.sqrt(3) / 2
# box palettes: top, left face, right face, edge
FLOOR = (NAVY, STEEL, SLATE, STEEL)
RACK = (WHITE, STEEL, SLATE, WHITE)
DESK = (STEEL, STEEL, SLATE, WHITE)
f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
esc = html.escape


class Iso:
    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s

    def p(self, x, y, z=0):
        return self.ox + (x - y) * C * self.s, self.oy + ((x + y) / 2 - z) * self.s

    def poly(self, pts, **a):
        at = ' '.join(f'{k.rstrip("_").replace("_", "-")}="{v}"' for k, v in a.items())
        return f'<path d="M{"L".join(f"{f(u)} {f(v)}" for u, v in (self.p(*q) for q in pts))}Z" {at}/>'

    def box(self, x, y, z, w, d, h, pal, sw=1.2):
        t, l, r, e = pal
        X, Y, Z = x + w, y + d, z + h
        return (self.poly([(x, Y, Z), (X, Y, Z), (X, Y, z), (x, Y, z)], fill=l)
                + self.poly([(X, y, Z), (X, Y, Z), (X, Y, z), (X, y, z)], fill=r)
                + self.poly([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], fill=t, stroke=e, stroke_width=sw, stroke_linejoin='round'))

    def grid(self, n, col, op):
        o = ''
        for i in range(-n, n + 1):
            for a, b in (((i, -n), (i, n)), ((-n, i), (n, i))):
                (u, v), (w, t) = self.p(*a), self.p(*b)
                o += f'M{f(u)} {f(v)}L{f(w)} {f(t)}'
        return f'<path d="{o}" fill="none" stroke="{col}" stroke-opacity="{op}" mask="url(#fade)"/>'


CSS = '''text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;font-weight:800}
.led{animation:led 3s steps(1) infinite}
.dot{transform-box:fill-box;transform-origin:center;animation:dot 2.8s ease-out infinite}
.link{animation:link 1.8s linear infinite}
.ck{animation:ck 9s linear infinite}
@keyframes led{50%{opacity:.25}}
@keyframes dot{0%{transform:scale(1);opacity:.8}80%,100%{transform:scale(2.6);opacity:0}}
@keyframes link{to{stroke-dashoffset:-32}}
@keyframes ck{0%{opacity:.15}6%,94%{opacity:1}100%{opacity:.15}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.dot{opacity:0}}'''


def text(x, y, t, size, fill=WHITE, extra=''):
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" fill="{fill}"{extra}>{esc(t)}</text>'


def link(g, *pts):
    d = 'L'.join(' '.join(f(c) for c in g.p(*q)) for q in pts)
    return f'<path class="link" d="M{d}" fill="none" stroke="{GREEN}" stroke-width="3" stroke-dasharray="8 8"/>'


def scene(g):
    """Three racks feed a console that shows three checks."""
    o = g.grid(14, STEEL, .5) + g.box(-4.6, -4.6, -.4, 9.2, 9.4, .4, FLOOR)
    for n, x in enumerate((-3.9, -1.1, 1.7)):
        y = -2.1
        o += g.box(x, -4.1, 0, 2.2, 2, 4.6, RACK, 1.6)
        for k in range(6):
            z = .45 + k * .68
            o += g.poly([(x + .25, y, z), (x + 1.45, y, z), (x + 1.45, y, z + .2), (x + .25, y, z + .2)], fill=WHITE, opacity=.85)
            o += g.poly([(x + 1.65, y, z), (x + 1.92, y, z), (x + 1.92, y, z + .24), (x + 1.65, y, z + .24)], fill=GREEN, class_='led', style=f'animation-delay:-{(k * 5 + n * 3) % 8 * .37:.2f}s')
    for x in (-2.8, 0, 2.8):
        o += link(g, (x, -2), (x, .3), (0, .3))
    o += link(g, (0, .3), (0, 1.7))
    o += g.box(-2.3, 1.7, 0, 4.6, 1.7, .35, DESK) + g.box(-.5, 2.1, .35, 1, .3, .5, RACK) + g.box(-2.1, 2, .8, 4.2, .35, 2.5, RACK, 1.6)
    y = 2.35
    o += g.poly([(-1.95, y, 3.15), (1.95, y, 3.15), (1.95, y, .95), (-1.95, y, .95)], fill=NAVY, stroke=WHITE, stroke_width=1.5)
    for i in range(3):
        z = 2.7 - i * .62
        d = 'L'.join(' '.join(f(c) for c in g.p(a, y, b)) for a, b in ((-1.6, z), (-1.38, z - .22), (-.95, z + .2)))
        o += f'<path class="ck" style="animation-delay:{i * .6:.1f}s" d="M{d}" fill="none" stroke="{GREEN}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        o += g.poly([(-.55, y, z + .1), (1.6 - i * .35, y, z + .1), (1.6 - i * .35, y, z - .1), (-.55, y, z - .1)], fill=WHITE)
    return o


def pill(x, y, w, h, size):
    cy = y + h / 2
    dot = f'cx="{x + 22}" cy="{f(cy)}" r="6" fill="{NAVY}"/>'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{f(h / 2)}" fill="{GREEN}"/><circle class="dot" {dot}<circle {dot}' + text(x + 40, cy + size * .35, STATUS, size, NAVY)


def svg(name, w, h, cx, cy, body):
    r = max(w, h) * .48
    out = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">
<title id="t">{esc(NAME)}, {esc(ROLE)}</title>
<desc id="d">{esc(STATUS)}, {ZONE}. Three server racks with green status lights feed a console that shows three green checks.</desc>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset=".55" stop-color="{NAVY}"/><stop offset="1" stop-color="{SLATE}"/></linearGradient>
<radialGradient id="fg" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{f(r)}"><stop offset=".2" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="url(#fg)"/></mask>
<clipPath id="card"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16"/></clipPath>
</defs>
<style>
{CSS}
</style>
<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#bg)"/>
{body}
</g>
<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="16" fill="none" stroke="{STEEL}" stroke-width="3"/>
</svg>
'''
    with open(os.path.join(OUT, name + '.svg'), 'w') as fh:
        fh.write(out)


def main():
    os.makedirs(OUT, exist_ok=True)
    thin = ' style="font-weight:500"'
    b = scene(Iso(945, 212, 21.5)) + f'<rect width="14" height="360" fill="{GREEN}"/>'
    b += text(64, 116, NAME, 66) + text(66, 166, ROLE, 33) + f'<rect x="66" y="190" width="96" height="5" fill="{GREEN}"/>'
    b += text(66, 234, FOCUS, 22, WHITE, thin) + pill(66, 268, 304, 42, 21) + text(392, 296, ZONE, 21)
    svg('banner', 1200, 360, 936, 180, b)
    b = scene(Iso(300, 510, 26)) + f'<rect width="600" height="12" fill="{GREEN}"/>'
    b += text(34, 88, NAME, 62) + text(36, 136, ROLE, 31) + f'<rect x="36" y="160" width="96" height="5" fill="{GREEN}"/>'
    b += text(36, 204, FOCUS, 23.5, WHITE, thin) + pill(36, 226, 330, 46, 24) + text(388, 257, ZONE, 24)
    svg('banner-mobile', 600, 670, 300, 480, b)


if __name__ == '__main__':
    main()
