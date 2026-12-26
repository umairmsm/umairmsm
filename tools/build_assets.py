#!/usr/bin/env python3
"""Generates every SVG in assets/. Run: python3 tools/build_assets.py

Everything is drawn on one isometric grid. +x runs right and down, +y runs left
and down, +z runs up. Motion is CSS only and stops under prefers-reduced-motion.
"""
import html
import math
import os
import random

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
C = math.sqrt(3) / 2
DEEP, NAVY, NAVY2, LINE = '#050D1C', '#0B1B33', '#14305A', '#2F5688'
SKY, RED, CREAM, MUTE = '#6CC9FF', '#E5383B', '#FFF3DC', '#B9C9DE'
# palette: top, left, right, edge
SKYP = ('#A9E1FF', '#4FB0EA', '#2B78B4', '#D6F1FF')
REDP = ('#FF7A7C', '#E5383B', '#A51E26', '#FFB3B4')
CREP = ('#FFFAEE', '#F0DDB3', '#C9B083', '#FFFFFF')
NAVP = ('#285089', '#193A69', '#0F274A', '#4F86C6')
DARP = ('#1A3860', '#112A4E', '#0B1D38', '#34609A')
f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
esc = html.escape


class Iso:
    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s

    def p(self, x, y, z=0):
        return self.ox + (x - y) * C * self.s, self.oy + ((x + y) / 2 - z) * self.s

    def d(self, x, y, z=0):
        """CSS translate for a move of (x, y, z) grid units."""
        return f'translate({f((x - y) * C * self.s)}px,{f(((x + y) / 2 - z) * self.s)}px)'

    def poly(self, pts, **a):
        at = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
        return f'<path d="M{"L".join(f"{f(u)} {f(v)}" for u, v in (self.p(*q) for q in pts))}Z" {at}/>'

    def box(self, x, y, z, w, d, h, pal, sw=1.2):
        t, l, r, e = pal
        X, Y, Z = x + w, y + d, z + h
        return (self.poly([(x, Y, Z), (X, Y, Z), (X, Y, z), (x, Y, z)], fill=l)
                + self.poly([(X, y, Z), (X, Y, Z), (X, Y, z), (X, y, z)], fill=r)
                + self.poly([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], fill=t, stroke=e, stroke_width=sw, stroke_linejoin='round'))

    def wire(self, x, y, z, w, d, h, col, cls=''):
        X, Y, Z = x + w, y + d, z + h
        q = lambda *v: ' '.join(f(c) for c in self.p(*v))
        return (f'<path class="{cls}" d="M{q(x, y, Z)}L{q(X, y, Z)}L{q(X, Y, Z)}L{q(x, Y, Z)}ZM{q(x, Y, Z)}V{f(self.p(x, Y, z)[1])}'
                f'L{q(X, Y, z)}L{q(X, y, z)}V{f(self.p(X, y, Z)[1])}M{q(X, Y, Z)}V{f(self.p(X, Y, z)[1])}" fill="{col}" fill-opacity=".1" '
                f'stroke="{col}" stroke-width="2.4" stroke-dasharray="7 6" stroke-linejoin="round"/>')

    def ring(self, x, y, z, r, col, cls='', sw=3):
        u, v = self.p(x, y, z)
        return f'<ellipse class="{cls}" cx="{f(u)}" cy="{f(v)}" rx="{f(r * 1.2247 * self.s)}" ry="{f(r * .7071 * self.s)}" fill="none" stroke="{col}" stroke-width="{sw}"/>'

    def top(self, x, y, z, k, inner):
        """Lay flat artwork on a horizontal face."""
        u, v = self.p(x, y, z)
        return f'<g transform="matrix({C * k:.3f} {k / 2:.3f} {-C * k:.3f} {k / 2:.3f} {f(u)} {f(v)})">{inner}</g>'

    def grid(self, n, step=1, col=SKY, op=.16):
        o = ''
        for i in range(-n, n + 1, step):
            for a, b in (((i, -n), (i, n)), ((-n, i), (n, i))):
                (u, v), (w, t) = self.p(*a), self.p(*b)
                o += f'M{f(u)} {f(v)}L{f(w)} {f(t)}'
        return f'<path d="{o}" fill="none" stroke="{col}" stroke-opacity="{op}" mask="url(#fade)"/>'


def kf(name, *stops):
    return f'@keyframes {name}{{' + ''.join(f'{a}{{{b}}}' for a, b in stops) + '}\n'


BASE = '''.m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace}
.s{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;font-weight:800}
.fb{transform-box:fill-box;transform-origin:center}
.belt{animation:belt 1.4s linear infinite}
@keyframes belt{to{stroke-dashoffset:-28}}
.mote{opacity:0;animation:mote 7s linear infinite}
@keyframes mote{0%{transform:translateY(0);opacity:0}25%{opacity:.8}100%{transform:translateY(-110px);opacity:0}}
.sweep{animation:sweep 7s ease-in-out infinite}
@keyframes sweep{0%,35%{transform:translateX(0)}75%,100%{transform:translateX(1700px)}}
.eye{animation:eye 4.2s infinite}
@keyframes eye{0%,94%,100%{opacity:1}97%{opacity:.1}}
'''


def text(x, y, t, size, fill=CREAM, cls='m', anchor='start', extra=''):
    a = '' if anchor == 'start' else f' text-anchor="{anchor}"'
    return f'<text class="{cls}" x="{f(x)}" y="{f(y)}" font-size="{size}" fill="{fill}"{a} {extra}>{esc(t)}</text>'


BOLD = 'font-weight="700" letter-spacing="1"'


def svg(name, w, h, title, desc, body, css='', still='', glow=(.7, .5), r=16):
    gx, gy = glow
    out = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">
<title id="t">{esc(title)}</title>
<desc id="d">{esc(desc)}</desc>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{DEEP}"/><stop offset=".55" stop-color="{NAVY}"/><stop offset="1" stop-color="{NAVY2}"/></linearGradient>
<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{gx * w}" cy="{gy * h}" r="{max(w, h) * .45}"><stop offset="0" stop-color="{SKY}" stop-opacity=".24"/><stop offset="1" stop-color="{SKY}" stop-opacity="0"/></radialGradient>
<radialGradient id="fg" gradientUnits="userSpaceOnUse" cx="{gx * w}" cy="{gy * h}" r="{max(w, h) * .48}"><stop offset=".2" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="url(#fg)"/></mask>
<linearGradient id="shine"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="card"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{r}"/></clipPath>
</defs>
<style>
{BASE}{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}{still}}}
</style>
<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#glow)"/>
{body}
</g>
<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="{r}" fill="none" stroke="{LINE}" stroke-width="3"/>
</svg>
'''
    with open(os.path.join(OUT, name + '.svg'), 'w') as fh:
        fh.write(out)


def motes(x0, x1, y0, y1, n, seed=4):
    rnd = random.Random(seed)
    return ''.join(f'<circle class="mote" cx="{rnd.randint(x0, x1)}" cy="{rnd.randint(y0, y1)}" r="{rnd.choice([1.6, 2.2, 3])}" '
                   f'fill="{rnd.choice([SKY, SKY, CREAM])}" style="animation-delay:-{rnd.random() * 7:.1f}s"/>' for _ in range(n))


def sweep(w, h, clip=''):
    return f'<g {clip}><g class="sweep"><path d="M-260 0H-120L-200 {h}H-340Z" fill="url(#shine)"/></g></g>'


# ---- shared props ----------------------------------------------------------
def robot(g, x, y, z=0, cls='', pal=CREP, awake=True):
    """Agent: a rounded-visor head on a neck and base, centred on (x, y)."""
    s = g.s
    face = lambda a, b, lo, hi, col: g.poly([(x + a, y + .85, z + hi), (x + b, y + .85, z + hi), (x + b, y + .85, z + lo), (x + a, y + .85, z + lo)], fill=col)
    o = g.box(x - .6, y - .6, z, 1.2, 1.2, .3, NAVP) + g.box(x - .3, y - .3, z + .3, .6, .6, .25, DARP)
    o += g.box(x - 1.05, y - .25, z + .85, .2, .5, .6, REDP) + g.box(x - .85, y - .85, z + .55, 1.7, 1.7, 1.25, pal) + g.box(x + .85, y - .25, z + .85, .2, .5, .6, REDP)
    o += face(-.68, .68, .75, 1.6, DEEP)
    col = SKY if awake else LINE
    eyes = ''
    for e in (-.36, .36):
        u, v = g.p(x + e, y + .85, z + 1.2)
        eyes += f'<ellipse cx="{f(u)}" cy="{f(v)}" rx="{f(.15 * s)}" ry="{f((.22 if awake else .04) * s)}" fill="{col}"/>'
    u, v = g.p(x, y, z + 1.8)
    o += f'<path d="M{f(u)} {f(v)}V{f(v - .45 * s)}" stroke="{CREAM}" stroke-width="{f(.1 * s)}"/><circle cx="{f(u)}" cy="{f(v - .5 * s)}" r="{f(.17 * s)}" fill="{RED if awake else LINE}"/>'
    return f'<g class="{cls}">{o}<g class="eye">{eyes}</g></g>'


def belt(g, y0, y1, w=.8):
    m = g.box(-w, y1, 0, 2 * w, y0 - y1, .3, DARP)
    (a, b), (c, d) = g.p(0, y0, .3), g.p(0, y1, .3)
    return m + f'<path class="belt" d="M{f(a)} {f(b)}L{f(c)} {f(d)}" stroke="{SKY}" stroke-opacity=".75" stroke-width="{f(.12 * g.s)}" stroke-dasharray="14 14"/>'


def gate_back(g, y, h=3):
    return g.box(-1.75, y - .3, 0, .6, .6, h, CREP)


def gate_front(g, y, h=3, bar=REDP):
    return g.box(1.15, y - .3, 0, .6, .6, h, CREP) + g.box(-1.75, y - .3, h, 3.5, .6, .5, bar)


def curtain(g, y, col, cls='', h=3):
    return g.poly([(-1.15, y, .3), (1.15, y, .3), (1.15, y, h), (-1.15, y, h)], fill=col, class_=cls).replace('class-=', 'class=')


def cube(g, y, pal, cls, x=0, k=.9, z=.3):
    return f'<g class="{cls}">{g.box(x - k / 2, y - k / 2, z, k, k, k, pal)}</g>'


# ---- hero -------------------------------------------------------------------
def floor(g, w, h):
    lights = ''
    for i, (x, y) in enumerate([(4, 3), (-5, -1), (5, -4), (-4, 5), (3, 8), (-6, -6), (6, 1), (-3, 2)]):
        lights += g.poly([(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)], fill=SKY, opacity=0, style=f'animation:tile 8s -{i * 1.7:.1f}s infinite')
    return g.grid(16) + lights


def hero_scene(g):
    T = 12
    an = lambda n: f'.{n}{{opacity:0;animation:{n} {T}s linear infinite}}\n'
    d = g.d
    css = kf('tile', ('0%,60%,100%', 'opacity:0'), ('80%', 'opacity:.28'))
    css += an('pa') + an('pb') + an('pr')
    E = 'animation-timing-function:ease-in-out'
    css += kf('pa', ('0%', f'opacity:0;transform:{d(-2.6, 7)}'), ('2%', f'opacity:1;transform:{d(-2.6, 7)};{E}'), ('7%', f'transform:{d(0, 7)};{E}'),
              ('16%,21%', f'transform:{d(0, 2.4)};{E}'), ('34%', f'opacity:1;transform:{d(0, -6)}'), ('36%,100%', f'opacity:0;transform:{d(0, -6.6)}'))
    css += kf('pr', ('0%,28%', f'opacity:0;transform:{d(0, 8)}'), ('30%', f'opacity:1;transform:{d(0, 8)};{E}'), ('43%,50%', f'opacity:1;transform:{d(0, 2.4)};{E}'),
              ('56%', f'opacity:1;transform:{d(4.6, 2.4)};animation-timing-function:ease-in'), ('60%,100%', f'opacity:0;transform:{d(5.2, 2.4, -2.4)}'))
    css += kf('pb', ('0%,57%', f'opacity:0;transform:{d(2.6, 7)}'), ('59%', f'opacity:1;transform:{d(2.6, 7)};{E}'), ('64%', f'transform:{d(0, 7)};{E}'),
              ('73%,78%', f'transform:{d(0, 2.4)};{E}'), ('91%', f'opacity:1;transform:{d(0, -6)}'), ('93%,100%', f'opacity:0;transform:{d(0, -6.6)}'))
    css += f'.sky{{opacity:.3;animation:cs {T}s linear infinite}}.stop{{opacity:0;animation:cr {T}s linear infinite}}\n'
    css += kf('cs', ('0%,20%', 'opacity:.34'), ('22%,29%', 'opacity:.05'), ('31%,42%', 'opacity:.34'), ('44%,57%', 'opacity:0'), ('59%,77%', 'opacity:.34'), ('79%,86%', 'opacity:.05'), ('88%,100%', 'opacity:.34'))
    css += kf('cr', ('0%,43%', 'opacity:0'), ('45%,56%', 'opacity:1'), ('58%,100%', 'opacity:0'))
    css += f'.t1{{opacity:0;animation:t1 {T}s linear infinite}}.t2{{animation:t2 {T}s linear infinite}}.t3{{opacity:0;animation:cr {T}s linear infinite}}\n'
    css += kf('t1', ('0%,14%', 'opacity:0'), ('15%,20%', 'opacity:1'), ('21%,71%', 'opacity:0'), ('72%,77%', 'opacity:1'), ('78%,100%', 'opacity:0'))
    css += kf('t2', ('0%,14%', 'opacity:1'), ('15%,20%', 'opacity:0'), ('21%,42%', 'opacity:1'), ('44%,57%', 'opacity:0'), ('59%,71%', 'opacity:1'), ('72%,77%', 'opacity:0'), ('78%,100%', 'opacity:1'))
    css += f'.land{{opacity:0;transform-box:fill-box;transform-origin:center;animation:land {T}s linear infinite}}\n'
    css += kf('land', ('0%,33%', 'opacity:0;transform:scale(.2)'), ('35%', 'opacity:1;transform:scale(.3)'), ('46%,47%', 'opacity:0;transform:scale(1.5)'), ('48%,90%', 'opacity:0;transform:scale(.2)'), ('92%', 'opacity:1;transform:scale(.3)'), ('100%', 'opacity:0;transform:scale(1.3)'))
    css += ''.join(f'.h{i}{{animation:h{i} {T}s ease-in-out infinite}}' + kf(f'h{i}', (f'0%,{a}%', 'transform:translateY(0)'), (f'{a + 2}%', f'transform:translateY(-{f(.45 * g.s)}px)'), (f'{a + 4}%,100%', 'transform:translateY(0)')) for i, a in ((1, .1), (2, 27), (3, 56)))
    css += '.led{animation:led 2.2s steps(1) infinite}' + kf('led', ('50%', 'opacity:.2'))
    css += '.float{animation:float 9s ease-in-out infinite}' + kf('float', ('50%', 'transform:translateY(-7px)'))
    o = floor(g, 0, 0) + '<g class="float">'
    # production racks, drawn back to front
    o += g.ring(0, -6.6, 0, 3.4, SKY, 'land', 4)
    racks = ''
    for n, x in enumerate((-2.3, 0, 2.3)):
        yy = -8.9
        racks += g.box(x - .9, yy, 0, 1.8, 1.6, 3.6, SKYP if n == 1 else NAVP)
        for k in range(5):
            z = .5 + k * .6
            ink = DEEP if n == 1 else SKY
            racks += g.poly([(x - .65, yy + 1.6, z), (x + .3, yy + 1.6, z), (x + .3, yy + 1.6, z + .16), (x - .65, yy + 1.6, z + .16)], fill=ink, opacity=.75)
            racks += g.poly([(x + .45, yy + 1.6, z), (x + .65, yy + 1.6, z), (x + .65, yy + 1.6, z + .2), (x + .45, yy + 1.6, z + .2)], fill=CREAM, class_='led', style=f'animation-delay:-{(k * 7 + n * 5) % 11 * .2:.1f}s').replace('class-=', 'class=')
    o += racks
    # side feeders, then belt
    o += robot(g, -3.9, 7, 0, 'h1')
    o += g.box(-3, 6.5, 0, 2.2, 1, .3, DARP)
    o += gate_back(g, 0) + belt(g, 9, -7.4) + g.box(.8, 6.5, 0, 2.2, 1, .3, DARP)
    o += g.box(.8, 1.9, 0, 3.4, 1, .16, DARP[:3] + (RED,), 2.4)
    o += curtain(g, 0, SKY, 'sky') + f'<g opacity=".6">{curtain(g, 0, RED, "stop")}</g>'
    # far to near on the belt
    o += cube(g, 0, SKYP, 'pa') + cube(g, 0, SKYP, 'pb')
    o += gate_front(g, 0) + f'<g class="stop">{g.ring(0, 2.4, .32, 1.1, RED, "", 3)}</g>'
    o += cube(g, 0, REDP, 'pr')
    o += robot(g, 0, 10, 0, 'h2') + robot(g, 3.9, 7, 0, 'h3')
    # status tag above the gate
    u, v = g.p(0, 0, 3.5)
    k = g.s / 34
    o += f'<path d="M{f(u)} {f(v)}V{f(v - 34 * k)}" stroke="{CREAM}" stroke-width="2"/><g transform="translate({f(u)} {f(v - 58 * k)}) scale({max(k, .84):.2f})">'
    for cls, t, bg, ink in (('t2', 'GATE CLEAR', SKY, DEEP), ('t1', 'REVIEWING', CREAM, DEEP), ('t3', 'BLOCKED', RED, '#FFFFFF')):
        o += f'<g class="{cls}"><rect x="-78" y="-22" width="156" height="42" rx="8" fill="{bg}"/>{text(0, 6, t, 21, ink, "m", "middle", BOLD)}</g>'
    o += '</g></g>'
    return o, css


FOCUS = ['Azure / Microsoft 365 / Sophos', 'Hybrid-cloud infrastructure', 'Guardrails before AI agents']


def name_block(x, y, size, w):
    """Big name: rises in once, then a light sweep crosses it."""
    o = f'<defs><clipPath id="nm">{text(x, y, "MOHOMED", size, "#fff", "s")}{text(x, y + size, "UMAIR", size, "#fff", "s")}</clipPath></defs>'
    o += f'<g class="rise">{text(x, y, "MOHOMED", size, CREAM, "s")}{text(x, y + size, "UMAIR", size, CREAM, "s")}</g>'
    return o + sweep(w, 900, 'clip-path="url(#nm)"').replace('url(#shine)', 'url(#ns)') + f'<defs><linearGradient id="ns"><stop offset="0" stop-color="{SKY}" stop-opacity="0"/><stop offset=".5" stop-color="{SKY}"/><stop offset="1" stop-color="{SKY}" stop-opacity="0"/></linearGradient></defs>'


NCSS = '.rise{animation:rise 1s cubic-bezier(.2,.8,.2,1) both}' + kf('rise', ('0%', 'transform:translateY(36px);opacity:0'))
NCSS += '.fo{opacity:0;animation:fo 12s infinite}.fo1{animation-delay:4s}.fo2{animation-delay:8s}'
NCSS += kf('fo', ('0%', 'opacity:0;transform:translateY(14px)'), ('3%,30%', 'opacity:1;transform:translateY(0)'), ('33%,100%', 'opacity:0;transform:translateY(-14px)'))
NCSS += '.bar{animation:bar 12s linear infinite}' + kf('bar', ('0%', 'transform:scaleX(.02)'), ('33%', 'transform:scaleX(1)'), ('33.4%', 'transform:scaleX(.02)'), ('66%', 'transform:scaleX(1)'), ('66.4%', 'transform:scaleX(.02)'), ('100%', 'transform:scaleX(1)'))
HT = 'Command Center: Mohomed Umair, Operations Support Specialist (L3)'
HD = 'An isometric operations floor. Three agents put work on a conveyor that leads to a gate. Reviewed work goes through to the production servers. A red item is blocked and pushed off the belt.'
STILL = '.fo0{opacity:1}'


def chip(x, y, w, h, t, size):
    return f'<path d="M{x + 12} {y}H{x + w}L{x + w - 12} {y + h}H{x}Z" fill="{RED}"/>' + text(x + w / 2, y + h / 2 + size * .35, t, size, '#FFFFFF', 'm', 'middle', 'font-weight="700" letter-spacing="2"')


def focus(x, y, size):
    return ''.join(text(x, y, t, size, CREAM, f'm fo fo{i}') for i, t in enumerate(FOCUS))


def hero():
    g = Iso(862, 338, 29)
    sc, css = hero_scene(g)
    b = sc + motes(560, 1160, 200, 560, 22)
    b += f'<path d="M0 0H18V600H0Z" fill="{RED}"/><path d="M18 0H26V600H18Z" fill="{CREAM}"/>'
    b += chip(64, 104, 240, 38, 'COMMAND CENTER', 19) + name_block(60, 236, 88, 600)
    b += f'<path d="M64 354H464" stroke="{LINE}" stroke-width="4"/><path class="bar" style="transform-origin:64px 0" d="M64 354H464" stroke="{RED}" stroke-width="6"/>'
    b += text(64, 402, 'Operations Support Specialist (L3)', 27, SKY, 's') + focus(64, 446, 22)
    b += text(64, 500, 'UTC+5:30 / OPEN TO GLOBAL REMOTE', 18, MUTE)
    svg('hero', 1200, 600, HT, HD, b, css + NCSS, STILL, (.72, .52))
    g = Iso(304, 640, 23.5)
    sc, css = hero_scene(g)
    b = f'<path d="M0 0H600V12H0Z" fill="{RED}"/><path d="M0 12H600V18H0Z" fill="{CREAM}"/>' + sc + motes(40, 560, 520, 880, 16)
    b += chip(32, 48, 276, 42, 'COMMAND CENTER', 22) + name_block(30, 174, 86, 600)
    b += f'<path d="M32 288H568" stroke="{LINE}" stroke-width="4"/><path class="bar" style="transform-origin:32px 0" d="M32 288H568" stroke="{RED}" stroke-width="6"/>'
    b += text(32, 336, 'Operations Support Specialist (L3)', 29, SKY, 's') + focus(32, 380, 25)
    svg('hero-mobile', 600, 870, HT, HD, b, css + NCSS, STILL, (.5, .7))


# ---- section banners ---------------------------------------------------------
def emblem(n, g):
    """Small isometric object for each section, plus its CSS."""
    up = f(.5 * g.s)
    css = f'.bob{{animation:bob 4s ease-in-out infinite}}' + kf('bob', ('50%', f'transform:translateY(-{up}px)'))
    base = g.box(-2, -2, -.4, 4, 4, .4, DARP)
    if n == 1:
        return base + g.ring(0, 0, 0, 1.4, SKY, 'fb ping') + robot(g, 0, 0, .2, 'bob'), css + '.ping{animation:ping 4s ease-out infinite}' + kf('ping', ('0%', 'transform:scale(.6);opacity:1'), ('100%', 'transform:scale(1.5);opacity:0'))
    if n == 2:
        o = base
        for i, p in enumerate((SKYP, REDP, CREP)):
            o += f'<g style="animation:l{i} 5s ease-in-out infinite">{g.box(-1.3, -1.3, .1 + i * .75, 2.6, 2.6, .5, p)}</g>'
        return o, ''.join(kf(f'l{i}', ('0%,15%,85%,100%', 'transform:translateY(0)'), ('45%,60%', f'transform:translateY(-{f(i * .55 * g.s)}px)')) for i in range(3))
    if n == 3:
        o = base
        for i, (x, y) in enumerate(((-1.5, .1), (-1.5, -1.5), (.1, .1), (.1, -1.5))):
            pass
        for i, (x, y, p) in enumerate(((-1.5, -1.5, NAVP), (.1, -1.5, SKYP), (-1.5, .1, CREP), (.1, .1, NAVP))):
            o += f'<g style="animation:bob 4s -{i}s ease-in-out infinite">{g.box(x, y, .1, 1.4, 1.4, 1.5, p)}</g>'
        return o, css
    if n == 4:
        css = f'.pk{{animation:pk 4s ease-in-out infinite}}' + kf('pk', ('0%', f'transform:{g.d(0, 2.4)};opacity:0'), ('12%', 'opacity:1'), ('80%', 'opacity:1'), ('100%', f'transform:{g.d(0, -2.6)};opacity:0'))
        return g.box(-2, -2.8, -.4, 4, 5.6, .4, DARP) + gate_back(g, 0, 2.4) + cube(g, 0, SKYP, 'pk', z=0) + gate_front(g, 0, 2.4), css
    if n == 5:
        css = '.gh{animation:gh 4s ease-in-out infinite}' + kf('gh', ('0%,100%', f'transform:translateY(-{f(1.1 * g.s)}px);opacity:.25'), ('50%', 'transform:translateY(0);opacity:1'))
        return base + g.box(-1.2, -1.2, 0, 2.4, 2.4, 1.1, SKYP) + g.wire(-1.2, -1.2, 1.2, 2.4, 2.4, 1.1, CREAM, 'gh'), css
    css = '.w{opacity:0;animation:w 3s ease-out infinite}' + kf('w', ('0%', 'transform:scale(.2);opacity:1'), ('100%', 'transform:scale(1);opacity:0'))
    o = base + g.box(-.7, -.7, 0, 1.4, 1.4, 1.6, CREP) + g.box(-.3, -.3, 1.6, .6, .6, .9, REDP)
    return o + ''.join(g.ring(0, 0, 2.6, 2.6, SKY, 'fb w', 2.5).replace('/>', f' style="animation-delay:-{i}s"/>') for i in range(3)), css


SEC = [('OPERATOR', 'Background, education and focus'), ('ARSENAL', 'The stack, grouped by job'), ('PROOF DATABASE', 'Public repos you can inspect'),
       ('GUARDRAILS', 'What comes before agent access'), ('ROADMAP', 'Open work from real issues'), ('CONNECT', 'Open a channel')]


def route(x0, x1, y, n):
    st = (x1 - x0) / 5
    cur = x0 + st * (n - 1)
    o = f'<path d="M{x0} {y}H{x1}" stroke="{LINE}" stroke-width="4"/><path d="M{x0} {y}H{f(cur)}" stroke="{SKY}" stroke-width="4"/>'
    if n > 1:
        o += f'<circle class="run" cx="{x0}" cy="{y}" r="5" fill="{CREAM}"/>'
    for i in range(6):
        x = x0 + st * i
        if i == n - 1:
            o += f'<circle class="fb now" cx="{f(x)}" cy="{y}" r="8" fill="none" stroke="{RED}" stroke-width="3"/><circle cx="{f(x)}" cy="{y}" r="8" fill="{RED}" stroke="{CREAM}" stroke-width="3"/>'
        else:
            o += f'<circle cx="{f(x)}" cy="{y}" r="6" fill="{SKY if i < n - 1 else NAVY}" stroke="{SKY if i < n - 1 else LINE}" stroke-width="3"/>'
    css = '.now{animation:now 2.6s ease-out infinite}' + kf('now', ('0%', 'transform:scale(1);opacity:.9'), ('80%,100%', 'transform:scale(2.8);opacity:0'))
    css += '.run{opacity:0;animation:run 5.2s ease-in-out infinite}' + kf('run', ('0%', 'transform:translateX(0);opacity:0'), ('8%,60%', 'opacity:1'), ('70%,100%', f'transform:translateX({f(cur - x0)}px);opacity:0'))
    return o, css


def banners():
    for i, (t, sub) in enumerate(SEC, 1):
        d = f'Section banner {i} of 6. A six-stop route line marks stop {i}.'
        g = Iso(1080, 104, 21)
        e, c1 = emblem(i, g)
        rt, c2 = route(232, 890, 134, i)
        b = Iso(1080, 104, 21).grid(14, 1, SKY, .2) + e
        b += f'<path d="M0 0H180L132 170H0Z" fill="{CREAM}"/><path d="M194 0H214L166 170H146Z" fill="{RED}"/>'
        b += text(76, 114, f'0{i}', 84, NAVY, 's', 'middle') + text(240, 74, t, 52, CREAM, 's', 'start', 'letter-spacing="3"') + text(240, 107, sub, 21, SKY) + rt
        svg(f'section-0{i}', 1200, 170, f'0{i} {t.title()}', d, b + sweep(1200, 170), c1 + c2, '.now{opacity:0}', (.9, .6))
        g = Iso(530, 74, 13)
        e, c1 = emblem(i, g)
        rt, c2 = route(166, 566, 130, i)
        size = 32 if len(t) > 12 else 42
        b = e + f'<path d="M0 0H126L90 154H0Z" fill="{CREAM}"/><path d="M136 0H150L114 154H100Z" fill="{RED}"/>'
        b += text(52, 98, f'0{i}', 60, NAVY, 's', 'middle') + text(166, 62, t, size, CREAM, 's', 'start', 'letter-spacing="1"') + text(164, 96, sub.replace(' you can inspect', '').replace('Background, education', 'Education').replace('What comes before', 'Before').replace(' from real', ','), 21, SKY) + rt
        svg(f'section-0{i}-mobile', 600, 154, f'0{i} {t.title()}', d, b + sweep(600, 154), c1 + c2, '.now{opacity:0}', (.88, .5))


# ---- 01 operator: a globe that really turns -----------------------------------
def globe(cx, cy, R):
    """Meridians are half ellipses whose width follows sin(longitude)."""
    N, D = 9, 18
    css = kf('mer', *[(f'{k * 100 / 18:.2f}%', f'transform:scaleX({math.sin(math.radians(-90 + k * 10)):.4f})') for k in range(19)])
    css += f'.mer{{animation:mer {D}s linear infinite}}.orb{{animation:orb 9s linear infinite}}' + kf('orb', ('to', 'stroke-dashoffset:-100'))
    o = f'<defs><radialGradient id="ball" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#2E639F"/><stop offset=".55" stop-color="{NAVY2}"/><stop offset="1" stop-color="{DEEP}"/></radialGradient></defs>'
    o += f'<g transform="translate({cx} {cy}) rotate(-18)">'
    arc = lambda half: f'<path d="M{-R * 1.38:.1f} 0A{R * 1.38:.1f} {R * .4:.1f} 0 0 {half} {R * 1.38:.1f} 0" fill="none" stroke="{LINE}" stroke-width="2.5"/>'
    sat = lambda half: f'<path class="orb" pathLength="100" d="M{-R * 1.38:.1f} 0A{R * 1.38:.1f} {R * .4:.1f} 0 0 {half} {R * 1.38:.1f} 0" fill="none" stroke="{CREAM}" stroke-width="7" stroke-linecap="round" stroke-dasharray="1 99"/>'
    o += arc(1) + f'<circle r="{R}" fill="url(#ball)" stroke="{SKY}" stroke-width="3"/><g fill="none" stroke="{SKY}" stroke-opacity=".5" stroke-width="2">'
    for lat in (-60, -30, 0, 30, 60):
        o += f'<path d="M{-R * math.cos(math.radians(lat)):.1f} {-R * math.sin(math.radians(lat)):.1f}H{R * math.cos(math.radians(lat)):.1f}"/>'
    for i in range(N):
        first = i == 0
        lam = math.sin(math.radians(-90 + (i + .5) * 180 / N))
        o += f'<path class="mer" vector-effect="non-scaling-stroke" transform="scale({lam:.3f} 1)" d="M0 {-R}A{R} {R} 0 0 1 0 {R}" style="animation-delay:-{(i + .5) * D / N:.2f}s"' + (f' stroke="{RED}" stroke-opacity="1" stroke-width="5"' if first else '') + '/>'
    return o + '</g>' + arc(0) + sat(0) + '</g>', css


OT = 'Operator file: Mohomed Umair'
OD = 'Role: Operations Support Specialist (L3). Day work: Azure, Microsoft 365, Sophos and hybrid-cloud infrastructure. Focus: guardrails before AI agents reach production. Education: BSc Cyber Security, University of Gloucestershire, 2025; Qualifi Level 5 Diploma in IT, Networking, 2023. Beside it, a turning globe labelled UTC+5:30.'


def operator():
    scan = lambda w, h: f'<g class="scan"><rect y="-90" width="{w}" height="90" fill="url(#sc)"/><rect width="{w}" height="2" fill="{SKY}" fill-opacity=".5"/></g><defs><linearGradient id="sc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY}" stop-opacity="0"/><stop offset="1" stop-color="{SKY}" stop-opacity=".16"/></linearGradient></defs>'
    SC = lambda h: '.scan{animation:scan 8s linear infinite}' + kf('scan', ('from', 'transform:translateY(60px)'), ('to', f'transform:translateY({h + 100}px)'))
    ST = '.scan{opacity:0}'

    def field(x, y, l, rows, ls, rs, step, i):
        o = f'<rect class="tick" style="animation-delay:{i * .8}s" x="{x - 16}" y="{y - ls + 2}" width="6" height="{ls + len(rows) * step}" rx="3" fill="{RED}"/>' + text(x, y, l, ls, SKY, 'm', 'start', 'letter-spacing="2" font-weight="700"')
        return o + ''.join(text(x, y + step + j * step, r, rs, CREAM) for j, r in enumerate(rows))
    TC = '.tick{animation:tick 3.2s ease-in-out infinite}' + kf('tick', ('0%,100%', f'fill:{RED}'), ('50%', f'fill:{SKY}'))
    gl, css = globe(960, 256, 132)
    head = lambda w, h, s: f'<rect width="{w}" height="{h}" fill="{CREAM}"/><rect y="{h}" width="{w}" height="6" fill="{RED}"/>'
    b = scan(1200, 500) + gl + motes(760, 1160, 200, 480, 12) + head(1200, 56, 22)
    b += text(40, 37, 'OPERATOR FILE', 23, NAVY, 'm', 'start', 'font-weight="700" letter-spacing="3"') + text(1160, 37, 'MOHOMED UMAIR', 23, NAVY, 'm', 'end', BOLD)
    b += field(60, 116, 'ROLE', ['Operations Support', 'Specialist (L3)'], 18, 23, 32, 0) + field(420, 116, 'FOCUS', ['Guardrails before AI', 'agents near production'], 18, 23, 32, 1)
    b += field(60, 248, 'BY DAY', ['Azure / Microsoft 365 / Sophos', 'Hybrid-cloud infrastructure'], 18, 23, 32, 2) + field(60, 380, 'EDUCATION', ['BSc Cyber Security (2025)', 'Qualifi L5 Diploma, IT Networking (2023)'], 18, 23, 32, 3)
    b += f'<rect x="876" y="420" width="168" height="42" rx="8" fill="{CREAM}"/>' + text(960, 449, 'UTC+5:30', 25, NAVY, 'm', 'middle', BOLD) + text(960, 482, 'EU MORNINGS + APAC', 18, MUTE, 'm', 'middle', 'letter-spacing="1"')
    svg('operator', 1200, 500, OT, OD, b, css + SC(500) + TC, ST, (.8, .5))
    gl, css = globe(170, 760, 98)
    b = scan(600, 910) + gl + head(600, 60, 26) + text(30, 40, 'OPERATOR FILE', 26, NAVY, 'm', 'start', 'font-weight="700" letter-spacing="2"')
    b += field(48, 114, 'ROLE', ['Operations Support', 'Specialist (L3)'], 22, 26, 36, 0) + field(48, 240, 'BY DAY', ['Azure / Microsoft 365 / Sophos', 'Hybrid-cloud infrastructure'], 22, 26, 36, 1)
    b += field(48, 366, 'FOCUS', ['Guardrails before AI agents', 'near production'], 22, 26, 36, 2) + field(48, 492, 'EDUCATION', ['BSc Cyber Security (2025)', 'Qualifi L5 Diploma,', 'IT Networking (2023)'], 22, 26, 36, 3)
    b += f'<rect x="346" y="700" width="180" height="46" rx="8" fill="{CREAM}"/>' + text(436, 732, 'UTC+5:30', 27, NAVY, 'm', 'middle', BOLD) + text(436, 784, 'EU MORNINGS', 23, MUTE, 'm', 'middle') + text(436, 816, '+ APAC COVER', 23, MUTE, 'm', 'middle')
    svg('operator-mobile', 600, 910, OT, OD, b, css + SC(910) + TC, ST, (.3, .83))


# ---- 02 arsenal: stacks that open up -------------------------------------------
GROUPS = [('IDENTITY & CLOUD', ['Azure', 'Microsoft Entra ID', 'Microsoft 365'], SKYP, SKY), ('SECURITY & ENDPOINTS', ['Windows', 'Sophos'], REDP, '#FF8A8C'), ('SYSTEMS & AUTOMATION', ['WordPress', 'n8n', 'Docker', 'Linux'], CREP, CREAM)]
AT = 'Arsenal: the stack in three groups'
AD = 'Three isometric stacks that open layer by layer. Identity and Cloud: Microsoft 365, Microsoft Entra ID, Azure. Security and Endpoints: Sophos, Windows. Systems and Automation: Linux, Docker, n8n, WordPress.'


def stack(g, k, tools, pal, ink, fs, lx):
    o = g.box(-2.3, -2.3, -.4, 4.6, 4.6, .4, DARP) + g.ring(0, 0, 0, 2.2, ink, f'fb pulse', 2)
    css = ''
    for i, t in enumerate(tools):
        n = f's{k}{i}'
        z = .15 + i * 1.25
        lift = f(i * .42 * g.s)
        p = pal if i % 2 == 0 else tuple(NAVP)
        u, v = g.p(1.7, -1.7, z + .35)
        o += f'<g class="{n}">{g.box(-1.7, -1.7, z, 3.4, 3.4, .7, p)}{g.box(-.35, -.35, z + .7, .7, .7, .12, CREP if p is not CREP else SKYP)}'
        o += f'<path d="M{f(u + 4)} {f(v)}H{lx - 10}" stroke="{ink}" stroke-width="2.5"/><circle cx="{f(u + 4)}" cy="{f(v)}" r="4.5" fill="{ink}"/>{text(lx, v + fs * .35, t, fs, CREAM, "m", "start", "font-weight=" + chr(34) + "700" + chr(34))}</g>'
        css += f'.{n}{{animation:{n} 7s {k * .5}s ease-in-out infinite}}' + kf(n, ('0%,12%,88%,100%', 'transform:translateY(0)'), ('42%,62%', f'transform:translateY(-{lift}px)'))
    return o, css


def arsenal():
    pc = '.pulse{animation:pulse 3.5s ease-out infinite}' + kf('pulse', ('0%', 'transform:scale(.7);opacity:1'), ('100%', 'transform:scale(1.45);opacity:0'))
    b, css = Iso(600, 300, 40).grid(14), pc
    for k, (t, tools, pal, ink) in enumerate(GROUPS):
        x = 34 + k * 392
        o, c = stack(Iso(x + 86, 314, 21.5), k, tools, pal, ink, 19, x + 166)
        b += o + text(x, 54, t, 22, ink, 'm', 'start', BOLD) + f'<rect x="{x}" y="68" width="346" height="4" fill="{ink}" fill-opacity=".8"/>'
        css += c
    svg('arsenal', 1200, 380, AT, AD, b + motes(30, 1170, 200, 400, 18), css, '', (.5, .7))
    b, css, y = '', pc, 0
    for k, (t, tools, pal, ink) in enumerate(GROUPS):
        h = 172 + len(tools) * 44
        o, c = stack(Iso(130, y + h - 32, 24), k, tools, pal, ink, 27, 224)
        b += text(30, y + 48, t, 26, ink, 'm', 'start', BOLD) + f'<rect x="30" y="{y + 62}" width="540" height="4" fill="{ink}" fill-opacity=".8"/>' + o
        css += c
        y += h + 30
    svg('arsenal-mobile', 600, y + 6, AT, AD, b, css, '', (.3, .5))


# ---- 03 proof database: inspected one at a time ----------------------------------
REPOS = ['agent-loop-kit', 'wp-site-kit', 'agent-skills-kit', 'second-brain-kit', 'wsl2-devbox']
GLY = ['<path d="M13-9A16 16 0 1 0 16 4M16-14V-6H8"/>', '<path d="M-15-13H15V13H-15ZM-15-5H15M-5-5V13"/>', '<path d="M-14-14H-3V-3H-14ZM3-14H14V-3H3ZM-14 3H-3V14H-14ZM3 3H14V14H3Z"/>',
       '<path d="M0-6V-14M-5 3L-13 9M5 3L13 9"/><circle r="6"/><circle cx="0" cy="-15" r="2"/><circle cx="-14" cy="10" r="2"/><circle cx="14" cy="10" r="2"/>', '<path d="M-14-10L-3 0L-14 10M2 11H15"/>']
PT = 'Proof Database: five public repositories'
PD = 'Five equal server blocks, one per repository, lift in turn as they are inspected: agent-loop-kit, wp-site-kit, agent-skills-kit, second-brain-kit and wsl2-devbox.'


def proof():
    def unit(g, i, fs, ty):
        o = g.box(-2.1, -2.1, -.35, 4.2, 4.2, .35, DARP) + f'<g class="r{i}">{g.ring(0, 0, 0, 2, SKY, "", 4)}</g>'
        b = g.box(-1.5, -1.5, 0, 3, 3, .8, NAVP) + g.box(-1.5, -1.5, .9, 3, 3, .8, NAVP) + g.box(-1.5, -1.5, 1.8, 3, 3, .8, (SKYP, CREP, SKYP, CREP, SKYP)[i])
        for z in (.3, 1.2):
            b += g.poly([(-1.1, 1.5, z), (.5, 1.5, z), (.5, 1.5, z + .2), (-1.1, 1.5, z + .2)], fill=SKY, opacity=.8) + g.poly([(.8, 1.5, z), (1.1, 1.5, z), (1.1, 1.5, z + .2), (.8, 1.5, z + .2)], fill=RED)
        b += g.top(0, 0, 2.6, g.s / 15, f'<g fill="none" stroke="{NAVY}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">{GLY[i]}</g>')
        u, _ = g.p(0, 0)
        return o + f'<g class="b{i}">{b}</g>' + text(u, ty, REPOS[i], fs, CREAM, 'm', 'middle', 'font-weight="700"') + f'<rect class="r{i}" x="{f(u - 60)}" y="{ty + 14}" width="120" height="5" rx="2.5" fill="{RED}"/>'

    def css(s):
        c = ''
        for i in range(5):
            a = i * 20
            c += f'.b{i}{{animation:b{i} 10s ease-in-out infinite}}.r{i}{{opacity:0;animation:r{i} 10s linear infinite}}'
            c += kf(f'b{i}', (f'0%,{a + .1}%', 'transform:translateY(0)'), (f'{a + 6}%,{a + 13}%', f'transform:translateY(-{f(1.1 * s)}px)'), (f'{a + 19.5}%,100%', 'transform:translateY(0)'))
            c += kf(f'r{i}', (f'0%,{a + .1}%', 'opacity:0'), (f'{a + 5}%,{a + 14}%', 'opacity:1'), (f'{a + 19.5}%,100%', 'opacity:0'))
        return c
    b = Iso(600, 200, 40).grid(16)
    for i in range(5):
        b += unit(Iso(130 + i * 235, 190, 25), i, 20, 296)
    svg('proof', 1200, 340, PT, PD, b + motes(30, 1170, 150, 330, 18), css(25), '', (.5, .6))
    b = Iso(300, 400, 40).grid(16)
    for i in range(5):
        b += unit(Iso(150 + (i % 2) * 300 if i < 4 else 300, 160 + i // 2 * 246, 27), i, 26, 266 + i // 2 * 246)
    svg('proof-mobile', 600, 800, PT, PD, b, css(27), '', (.5, .5))


# ---- 04 guardrails: four gates open in order --------------------------------------
RAILS = [('REVIEW', 'GATES'), ('SCOPED', 'PERMISSIONS'), ('AUDIT', 'LOGGING'), ('CUSTOMER-DATA', 'EXCLUSIONS')]
RT = 'Guardrails: four gates before agent access'
RD = 'An access request rides a conveyor through four gates in order: review gates, scoped permissions, audit logging and customer-data exclusions. Each barrier lifts only when the request reaches it. The agent at the end wakes last.'


def rails(g, labels):
    ys = [9, 3.6, -1.8, -7.2]
    arrive = [10, 28, 46, 64]
    d = g.d
    stops = [('0%', f'opacity:0;transform:{d(0, 13)}'), ('2%', f'opacity:1;transform:{d(0, 13)};animation-timing-function:ease-in-out')]
    for y, a in zip(ys, arrive):
        stops.append((f'{a}%,{a + 6}%', f'transform:{d(0, y + 1.6)};animation-timing-function:ease-in-out'))
    stops += [('84%', f'opacity:1;transform:{d(0, -11.6)}'), ('86%,100%', f'opacity:0;transform:{d(0, -11.6)}')]
    css = '.req{opacity:0;animation:req 14s linear infinite}' + kf('req', *stops)
    back = belt(g, 13.6, -12.2)
    out = Iso.grid(g, 20)
    out += robot(g, 0, -14, 0, '', DARP, False) + f'<g class="wake">{g.ring(0, -14, 0, 2, SKY, "", 4)}{robot(g, 0, -14, 0, "", CREP)}</g>'
    css += '.wake{opacity:0;animation:wake 14s linear infinite}' + kf('wake', ('0%,83%', 'opacity:0'), ('86%,97%', 'opacity:1'), ('100%', 'opacity:0'))
    for y in reversed(ys):
        out += gate_back(g, y)
    out += back
    fr = ''
    for i, y in list(enumerate(ys))[::-1]:
        a = arrive[i]
        out += f'<g class="br{i}">{g.box(-1.15, y - .12, .9, 2.3, .24, .4, REDP)}</g>'
        fr += g.box(1.15, y - .3, 0, .6, .6, 3, CREP) + g.box(-1.75, y - .3, 3, 3.5, .6, .5, NAVP) + f'<g class="ok{i}">{g.box(-1.75, y - .3, 3, 3.5, .6, .5, SKYP)}</g>'
        css += f'.br{i}{{animation:br{i} 14s ease-in-out infinite}}.ok{i}{{opacity:0;animation:ok{i} 14s linear infinite}}'
        css += kf(f'br{i}', (f'0%,{a + 3}%', 'transform:translateY(0)'), (f'{a + 6}%,{a + 13}%', f'transform:translateY(-{f(1.7 * g.s)}px)'), (f'{a + 16}%,100%', 'transform:translateY(0)'))
        css += kf(f'ok{i}', (f'0%,{a + 3}%', 'opacity:0'), (f'{a + 5}%,96%', 'opacity:1'), ('100%', 'opacity:0'))
    out += cube(g, 0, SKYP, 'req', k=1.1) + fr
    if labels:
        for i, y in enumerate(ys):
            u, v = g.p(1.75, y)
            out += f'<path d="M{f(u + 6)} {f(v + 4)}L{f(u + 30)} {f(v + 18)}H{f(u + 40)}" fill="none" stroke="{CREAM}" stroke-opacity=".6" stroke-width="2"/>'
            for j, t in enumerate(RAILS[i]):
                out += text(u + 48, v + 24 + j * 25, t, 21, CREAM, 'm', 'start', BOLD) + text(u + 48, v + 24 + j * 25, t, 21, SKY, f'm ok{i}', 'start', BOLD)
    return out, css


def guardrails():
    g = Iso(560, 330, 29)
    o, css = rails(g, True)
    b = o + motes(200, 1100, 200, 560, 18) + text(48, 66, 'GUARDRAILS FIRST', 30, CREAM, 's', 'start', 'letter-spacing="1"') + text(48, 100, 'Agent access last', 22, SKY)
    u, v = g.p(1.2, -14)
    b += text(u + 26, v + 10, 'AGENT', 21, CREAM, 'm', 'start', BOLD) + text(u + 26, v + 35, 'ACCESS', 21, CREAM, 'm', 'start', BOLD)
    svg('guardrails', 1200, 600, RT, RD, b, css, '', (.48, .55))
    o, css = rails(Iso(292, 262, 19.5), False)
    b = o + text(30, 54, 'GUARDRAILS FIRST', 30, CREAM, 's') + text(30, 88, 'Agent access last', 25, SKY)
    for i, (p, q) in enumerate(RAILS):
        y = 510 + i * 50
        for col, cl in ((CREAM, 'm'), (SKY, f'm ok{i}')):
            b += text(88, y, f'{p} {q}', 26, col, cl, 'start', 'font-weight="700"')
        b += f'<rect x="38" y="{y - 24}" width="30" height="30" rx="6" fill="{NAVY}" stroke="{CREAM}" stroke-width="3"/><g class="ok{i}"><rect x="38" y="{y - 24}" width="30" height="30" rx="6" fill="{SKY}"/><path d="M45 {y - 9}l6 7 11-13" fill="none" stroke="{NAVY}" stroke-width="4"/></g>'
    svg('guardrails-mobile', 600, 700, RT, RD, b, css, '', (.5, .4))


# ---- 05 roadmap: blueprint blocks that never claim to be finished ------------------
ROAD = [('agent-loop-kit', ['Gate presets', 'Webhook notifiers'], SKYP), ('agent-skills-kit', ['Stack profile', 'Setup guide'], CREP), ('second-brain-kit', ['MCP template', 'Migration guide'], SKYP)]
DT = 'Roadmap: what comes next, drawn as blueprints'
DD = 'Three solid bases with dashed blueprint blocks hovering above them. agent-loop-kit: gate presets and webhook notifiers. agent-skills-kit: stack profile and setup guide. second-brain-kit: MCP template and migration guide. The dashed blocks are planned, not built.'


def roadmap():
    def unit(g, k, fs, lx, tx, ty):
        t, items, pal = ROAD[k]
        o = g.box(-2.5, -2.5, -.4, 5, 5, .4, DARP) + g.box(-1.7, -1.7, 0, 3.4, 3.4, 1, pal)
        for i, it in enumerate(items):
            z = 1.7 + i * 1.6
            u, v = g.p(1.7, -1.7, z + .5)
            o += f'<g class="g{i}" style="animation-delay:-{k * 1.3:.1f}s">{g.wire(-1.7, -1.7, z, 3.4, 3.4, 1, SKY if pal is CREP else CREAM, "dash")}<path d="M{f(u + 5)} {f(v)}H{lx - 10}" stroke="{RED}" stroke-width="2.5"/><circle cx="{f(u + 5)}" cy="{f(v)}" r="4.5" fill="{RED}"/>{text(lx, v + fs * .35, it, fs, CREAM)}</g>'
        return o + text(tx, ty, t, fs + 3, SKY, 'm', 'start', BOLD)
    css = lambda s: f'.dash{{animation:belt 1.6s linear infinite}}.g0{{animation:g0 6s ease-in-out infinite}}.g1{{animation:g1 6s ease-in-out infinite}}' + kf('g0', ('50%', f'transform:translateY(-{f(.35 * s)}px)')) + kf('g1', ('50%', f'transform:translateY(-{f(.95 * s)}px)'))
    b = Iso(600, 250, 40).grid(16)
    for k in range(3):
        x = 34 + k * 392
        b += unit(Iso(x + 82, 262, 19), k, 20, x + 154, x, 58)
    svg('roadmap', 1200, 340, DT, DD, b + motes(30, 1170, 160, 330, 16), css(19), '', (.5, .6))
    b = ''
    for k in range(3):
        b += unit(Iso(130, 232 + k * 270, 25), k, 25, 230, 30, 50 + k * 270)
    svg('roadmap-mobile', 600, 830, DT, DD, b, css(25), '', (.3, .5))


# ---- 06 connect, footer ----------------------------------------------------------
def connect():
    g = Iso(66, 72, 13)
    e, css = emblem(6, g)
    b = e + text(142, 42, 'OPEN CHANNEL', 18, SKY, 'm', 'start', 'letter-spacing="2"') + text(142, 74, 'LinkedIn / mohomedumair', 22, CREAM, 'm', 'start', 'font-weight="700"')
    b += f'<path class="nx" d="M462 40L478 56L462 72" fill="none" stroke="{RED}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
    svg('connect-linkedin', 510, 110, 'LinkedIn: mohomedumair', 'Button linking to the LinkedIn profile, with a signal tower.', b + sweep(510, 110), css + '.nx{animation:nx 1.6s ease-in-out infinite}' + kf('nx', ('50%', 'transform:translateX(7px)')), '', (.13, .5))


def footer():
    for n, w, h, f1, f2 in (('footer', 1200, 280, 46, 22), ('footer-mobile', 600, 270, 37, 24)):
        cy = h * .56
        b = Iso(w / 2, cy, 40).grid(18, 1, SKY, .14)
        for i, (col, sw, op, A, L) in enumerate(((LINE, 3, 1, 26, w / 5), (SKY, 3, .55, 34, w / 4), (CREAM, 4, 1, 42, w / 3))):
            pts = []
            for k in range(0, w + 1, 10):
                env = math.exp(-((k - w / 2) / (w * .2)) ** 2)
                pts.append(f'{k} {A * env * math.sin(k / L * 2 * math.pi * 1.5 + i):.1f}')
            b += f'<g transform="translate(0 {cy:.0f})"><path class="wv w{i}" d="M{"L".join(pts)}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{sw}" vector-effect="non-scaling-stroke"/></g>'
        b += text(w / 2, h * .28, 'TRANSMISSION END', f1, CREAM, 's', 'middle', 'letter-spacing="5"') + text(w / 2, h * .87, 'SMALL CHANGES. VERIFY BEFORE MERGE.', f2, SKY, 'm', 'middle', 'letter-spacing="1"')
        b += f'<path d="M0 {h - 14}H{w}V{h - 7}H0Z" fill="{CREAM}"/><path d="M0 {h - 7}H{w}V{h}H0Z" fill="{RED}"/>'
        css = '.wv{animation:wv 3s ease-in-out infinite alternate}.w1{animation-duration:4.1s}.w2{animation-duration:5.3s}' + kf('wv', ('0%', 'transform:scaleY(1)'), ('100%', 'transform:scaleY(-1)'))
        svg(n, w, h, 'Transmission end', 'Footer. Signal waves rise and settle between the words Transmission end and Small changes, verify before merge.', b + sweep(w, h), css, '', (.5, .55))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for build in (hero, banners, operator, arsenal, proof, guardrails, roadmap, connect, footer):
        build()
