#!/usr/bin/env python3
"""Builds every image in assets/.

  pip install fonttools brotli uharfbuzz numpy scipy
  npm pack @fontsource-variable/archivo@6.0.0 && tar xzf fontsource-variable-archivo-6.0.0.tgz
  ARCHIVO=package/files/archivo-latin-standard-normal.woff2 python3 tools/build_assets.py

Change NAME, ROLE, FOCUS, STATUS or ZONE below to change the header film.
Shapes use an isometric grid: +x runs right and down, +y left and down, +z up.
"""
import html
import math
import os

import film
from film import NAVY, STEEL, SLATE, WHITE, GREEN

NAME = 'Mohomed Umair'
ROLE = 'Operations Support Specialist (L3)'
FOCUS = 'Sophos firewalls, VPN, voice and Microsoft 365'
STATUS = 'Open to global remote'
ZONE = 'UTC+5:30'
STORY = ('A server module fails in production. An agent drafts a replacement, which passes a review gate, '
         'a scoped-access corridor, a wall that keeps customer data out, and an audit log, then docks and '
         'brings production back.')

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
C = math.sqrt(3) / 2
# box palettes: top, left face, right face, edge
FLOOR = (NAVY, STEEL, SLATE, STEEL)
RACK = (WHITE, STEEL, SLATE, WHITE)
DESK = (STEEL, STEEL, SLATE, WHITE)
GR = (GREEN, GREEN, NAVY, WHITE)
WH = (WHITE, STEEL, NAVY, WHITE)
f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
esc = html.escape


def text(x, y, t, size, fill=WHITE, extra=''):
    """Archivo outlines, so the panels look the same on every device"""
    anchor = .5 if 'middle' in extra else 0
    face = film.MED if '500' in extra else film.BOLD
    k = size * .92 / 1000
    glyphs, adv = face.shape(t)
    o = ''
    for g, gx, _ in glyphs:
        pen = film.SVGPathPen(face.gs, ntos=lambda v: str(int(round(v))))
        face.gs[g].draw(pen)
        if pen.getCommands():
            o += f'<path transform="translate({film.f(x - adv * k * anchor + gx * k)} {film.f(y)}) scale({k:.4f} -{k:.4f})" d="{pen.getCommands()}"/>'
    return f'<g fill="{fill}">{o}</g>'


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


# --- small isometric objects, all centred on (0, 0) ---
def face(g,pts,**a): return g.poly(pts,**a)
def line(g,pts,col=GREEN,w=3):
    return f'<path d="M'+'L'.join(' '.join(f(c) for c in g.p(*q)) for q in pts)+f'" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
# --- small isometric objects, all centred on (0,0) ---
def base(g,r=2.6): return g.box(-r,-r,-.3,2*r,2*r,.3,FLOOR)
def console(g):
    o=g.box(-1.6,-.6,0,3.2,1.9,.3,DESK)+g.box(-1.6,-.5,.3,3.2,.3,2.2,RACK,1.4)
    o+=face(g,[(-1.4,-.2,2.3),(1.4,-.2,2.3),(1.4,-.2,.5),(-1.4,-.2,.5)],fill=NAVY)
    return o+line(g,[(-1.1,-.2,1.75),(-.7,-.2,1.4),(-1.1,-.2,1.05)],w=2.5)+line(g,[(-.3,-.2,1.05),(.8,-.2,1.05)],WHITE,2.5)
def stack(g): return ''.join(g.box(-1.8,-1.8,i*1.05,3.6,3.6,.6,(WHITE if i==2 else STEEL,STEEL,SLATE,WHITE)) + face(g,[(.9,1.8,i*1.05+.4),(1.4,1.8,i*1.05+.4),(1.4,1.8,i*1.05+.18),(.9,1.8,i*1.05+.18)],fill=GREEN) for i in range(3))
def cubes(g):
    o=''
    for x,y,p,h in((-1.9,-1.9,WH,1.5),(.3,-1.9,DESK,1.5),(-1.9,.3,DESK,1.5),(.3,.3,GR,1.5)): o+=g.box(x,y,0,1.6,1.6,h,p)
    return o
def gate(g):
    o=g.box(-.4,-2.1,0,.8,.8,3,RACK)
    o+=g.box(-.55,-.55,.35,1.1,1.1,1.1,GR)
    return o+g.box(-.4,1.3,0,.8,.8,3,RACK)+g.box(-.4,-2.1,3,.8,4.2,.6,RACK)
def steps(g): return ''.join(g.box(-2.1+i*1.45,-1.2,0,1.35,2.4,.8+i*.9,(GREEN if i==2 else WHITE,STEEL,SLATE,WHITE)) for i in range(3))
def letter(g):
    o=g.box(-2,-1.4,0,4,2.8,.45,WH)
    return o+line(g,[(-2,-1.4,.45),(0,.35,.45),(2,-1.4,.45)],STEEL,3)+face(g,[(.9,.4,.46),(1.6,.4,.46),(1.6,1,.46),(.9,1,.46)],fill=GREEN)
def scoped(g):
    o=g.box(-1,-1,0,2,2,1.7,GR)
    for a in((-2,-2),(2,-2),(-2,2),(2,2)): o+=line(g,[(*a,0),(*a,2.4)],WHITE,2.5)
    return o+line(g,[(-2,-2,2.4),(2,-2,2.4),(2,2,2.4),(-2,2,2.4),(-2,-2,2.4)],WHITE,2.5)
def excl(g):
    o=g.box(-2,-1.9,0,1.5,1.5,1.4,DESK)+g.box(.4,-1.9,0,1.5,1.5,1.4,DESK)
    o+=g.box(-2.1,.3,0,4.2,.45,2.5,RACK)
    return o+line(g,[(-1,.75,1.9),(1,.75,.7)],GREEN,4)+line(g,[(1,.75,1.9),(-1,.75,.7)],GREEN,4)
def log(g):
    o=g.box(-1.6,-.5,0,3.2,.7,3.2,WH)
    for i in range(4): o+=line(g,[(-1.2,.2,2.7-i*.62),(-.9,.2,2.7-i*.62)],GREEN,4)+line(g,[(-.5,.2,2.7-i*.62),(1.2-i%2*.5,.2,2.7-i*.62)],WHITE,3)
    return o
def racks(g):
    o=''
    for x in(-2.1,.2):
        o+=g.box(x,-1.1,0,1.9,2,3.5,RACK)
        for k in range(5): o+=line(g,[(x+.3,.9,.5+k*.62),(x+1.1,.9,.5+k*.62)],WHITE,3)+line(g,[(x+1.5,.9,.5+k*.62),(x+1.55,.9,.5+k*.62)],GREEN,5)
    return o
def shelf(g):
    o=g.box(-2.1,-1,0,4.2,2,.35,RACK)
    for i,p in enumerate((DESK,GR,DESK,WH)): o+=g.box(-1.9+i*1,-.8,.35,.8,1.6,1.5+i%2*.6,p)
    return o
def drive(g):
    o=g.box(-2.1,-1.6,0,4.2,3.2,.8,RACK)+line(g,[(-1.7,1.6,.4),(-.2,1.6,.4)],WHITE,3)+line(g,[(1.5,1.6,.4),(1.6,1.6,.4)],GREEN,6)
    for i,p in enumerate((DESK,DESK,GR)): o+=g.box(-1.7+i*1.2,-.9,.8,1,1.6,1.1,p)
    return o
def net(g):
    o=''
    for p in((-2.3,-1.7),(2.0,-1.7),(-2.3,1.9),(2.0,1.9)): o+=line(g,[(0,0,0),(*p,0)],GREEN,3)
    for x,y in((-2.3,-1.7),(2.0,-1.7),(-2.3,1.9)): o+=g.box(x-.5,y-.5,0,1,1,.8,DESK)
    return o+g.box(-.8,-.8,0,1.6,1.6,1.7,GR)+g.box(1.5,1.4,0,1,1,.8,DESK)
def branch(g):
    o=g.box(-1.5,-1.3,0,3,2.6,1.9,RACK)
    for i in range(3): o+=face(g,[(-1.15+i*.85,1.3,1.35),(-.6+i*.85,1.3,1.35),(-.6+i*.85,1.3,.7),(-1.15+i*.85,1.3,.7)],fill=GREEN if i==1 else NAVY)
    return o
def head(g):
    o=g.box(-2.7,-2.3,0,2,2,3.6,RACK)+g.box(-.3,-2.3,0,2,2,3.6,RACK)
    for x in(-2.7,-.3):
        for k in range(5): o+=line(g,[(x+.35,-.3,.6+k*.6),(x+1.2,-.3,.6+k*.6)],WHITE,3)+line(g,[(x+1.6,-.3,.6+k*.6),(x+1.66,-.3,.6+k*.6)],GREEN,5)
    o+=g.box(-2.5,.7,0,4.6,.9,1.1,GR)          # the firewall, in front of everything
    return o+line(g,[(-2.5,1.6,.55),(2.1,1.6,.55)],NAVY,2)+''.join(line(g,[(-1.4+i*1.2,1.6,1.1),(-1.4+i*1.2,1.6,.55)],NAVY,2)+line(g,[(-.8+i*1.1,1.6,.55),(-.8+i*1.1,1.6,0)],NAVY,2) for i in range(3))
def estate():
    T='A remote engineer connected to a head office, which links to Microsoft 365 and to every branch over site-to-site VPN.'
    def draw(name,w,h,me,hub,ms,br,sc,fs):
        D=f'stroke="{GREEN}" stroke-width="4" stroke-dasharray="9 8" fill="none"';b=''
        for q in(me,ms): b+=f'<path d="M{q[0]} {q[1]}L{hub[0]} {hub[1]}" {D}/>'
        for q in br: b+=f'<path d="M{hub[0]} {hub[1]+20}L{q[0]} {q[1]}" {D}/>'
        def put(q,s,fn,r): g=Iso(q[0],q[1],s);return base(g,r)+fn(g)
        b+=put(me,sc[0],console,2.4)+put(ms,sc[0],stack,2.4)+put(hub,sc[1],head,3.2)
        for q in br: b+=put(q,sc[2],branch,2.1)
        c=' text-anchor="middle"';dy=sc[0]*2.9+fs*.8
        b+=text(me[0],me[1]+dy,'Me, remote',fs,WHITE,c)+text(ms[0],ms[1]+dy,'Microsoft 365',fs,WHITE,c)
        lw=len('Head office')*fs*.6+28;ly=hub[1]+sc[1]*3.6+fs*.3
        b+=f'<rect x="{f(hub[0]-lw/2)}" y="{f(ly-fs*1.05)}" width="{f(lw)}" height="{f(fs*1.6)}" rx="{f(fs*.8)}" fill="{NAVY}"/>'+text(hub[0],ly,'Head office',fs,WHITE,c)
        b+=text(w/2,h-24,'Branches, over site-to-site VPN',fs,WHITE,c)
        wrap(name,w,h,T,b)
    draw('estate',1200,540,(170,140),(600,170),(1030,140),[(140,390),(370,415),(600,425),(830,415),(1060,390)],(24,25,21),22)
    draw('estate-mobile',600,660,(112,120),(300,255),(480,120),[(66,490),(183,530),(300,545),(417,530),(534,490)],(17,20,13.5),27)

def wrap(name,w,h,title,body,rx=14,gap=0):  # gap: empty space below, GitHub strips margins
    s=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h+gap}" width="{w}" height="{h+gap}" role="img" aria-labelledby="t">
<title id="t">{esc(title)}</title>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset=".5" stop-color="{NAVY}"/><stop offset="1" stop-color="{SLATE}"/></linearGradient><clipPath id="c"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{rx}"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#bg)"/>
{body}</g>
<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{rx}" fill="none" stroke="{STEEL}" stroke-width="3"/>
</svg>'''
    open(os.path.join(OUT,name+'.svg'),'w').write(s)

SEC=[('What I do',console),('Infrastructure I run',net),('Core skills',stack),('Featured work',cubes),('Protecting production',gate),('Roadmap',steps),('Education and contact',letter)]
def headers():
    for i,(t,fn) in enumerate(SEC,1):
        for sfx,w,fs in(('',1200,40),('-mobile',600,33)):
            h=112; ox=w-88
            b=f'<rect width="{14 if w==1200 else 10}" height="{h}" fill="{GREEN}"/><rect x="38" y="30" width="76" height="52" rx="10" fill="{GREEN}"/>'+text(76,68,f'0{i}',34,NAVY,' text-anchor="middle"')+text(138 if w==1200 else 130,68,t,fs)
            if w==1200: b+=f'<path d="M{640} 56H{ox-70}" stroke="{STEEL}" stroke-width="4" stroke-dasharray="8 8" fill="none"/>'
            zs={console:14,stack:11.5,cubes:13,gate:12,net:11,steps:14,letter:15}[fn]; g=Iso(ox if w==1200 else 552,{stack:72,gate:80,cubes:62,letter:56}.get(fn,68),zs if w==1200 else zs*.8); b+=fn(g)
            wrap(f'section-0{i}{sfx}',w,h,f'Section 0{i}: {t}',b)

CARDS=[('wsl2-devbox',('One command builds it,','a verify script proves it'),'Shell',drive),('agent-loop-kit',('Every agent commit','goes through a gate'),'Python',gate),('second-brain-kit',('An always-on assistant','with no shell access'),'Python',scoped),('agent-skills-kit',('Skills matched to','your stack'),'HTML',shelf)]
def cards():
    for n,ls,lang,fn in CARDS:
        g=Iso(640,205,29)
        b=f'<rect width="792" height="10" fill="{GREEN}"/>'+base(g,2.75)+fn(g)+text(40,86,n,42)
        for k,l in enumerate(ls): b+=text(40,146+k*38,l,29,WHITE,' style="font-weight:500"')
        b+=f'<rect x="40" y="232" width="{len(lang)*17+44}" height="46" rx="23" fill="{STEEL}"/>'+text(62,263,lang,25)
        wrap('card-'+n,792,320,f'{n}: {" ".join(ls)}. {lang}.',b,18,16)

FLOW=[('Agent proposes',console),('Review gate',gate),('Scoped access',scoped),('No customer data',excl),('Audit log',log),('Production',racks)]
def flow():
    T='How an agent change reaches production: agent proposes, review gate, scoped access, customer data kept out, audit log, production.'
    b=f'<path d="M100 146H1100" stroke="{GREEN}" stroke-width="4" stroke-dasharray="8 8"/>'
    for i,(t,fn) in enumerate(FLOW):
        x=100+i*200; g=Iso(x,143,21); b+=base(g,2.25)+fn(g)+text(x,248,t,21,WHITE,' text-anchor="middle"')
    wrap('flow',1200,284,T,b)
    b=f'<path d="M130 90V790" stroke="{GREEN}" stroke-width="5" stroke-dasharray="8 8"/>'
    for i,(t,fn) in enumerate(FLOW):
        y=100+i*140; g=Iso(130,y,17); b+=base(g,2.25)+fn(g)+text(262,y+8,t,32)
    wrap('flow-mobile',600,880,T,b)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    headers();cards();flow();estate()
    for name, v in (('banner', 'd'), ('banner-mobile', 'm')):
        with open(os.path.join(OUT, name + '.svg'), 'w') as fh:
            fh.write(film.build(v, NAME, ROLE, FOCUS, STATUS, ZONE, STORY))
