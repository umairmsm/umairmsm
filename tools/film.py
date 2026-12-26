"""The profile header: a 24 second isometric film in one camera move.

Camera and module movement are simulated here, then reduced to the few CSS
keyframes needed to replay them, so the SVG needs no script. Lettering is
Archivo (SIL Open Font License) converted to outlines.
"""
import math,html,os,io
import numpy as np
from scipy.interpolate import PchipInterpolator
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
import uharfbuzz as hb
FONT=os.environ.get('ARCHIVO',os.path.join(os.path.dirname(os.path.abspath(__file__)),'archivo-latin-standard-normal.woff2'))
NAVY,STEEL,SLATE,WHITE,GREEN='#0F2A4A','#2B5B84','#1E293B','#F8FAFC','#10B981'
T=24.0;U=40;C=math.sqrt(3)/2;FPS=30
f=lambda v:(f'{v:.1f}'.rstrip('0').rstrip('.') or '0').replace('-0','0') if abs(v)<.05 else f'{v:.1f}'.rstrip('0').rstrip('.')
f3=lambda v:f'{v:.3f}'.rstrip('0').rstrip('.') or '0'
P=lambda x,y,z=0:((x-y)*C*U,((x+y)/2-z)*U)
# ---------- type ----------
class Face:
    def __init__(s,wght,wdth,tag):
        t=instantiateVariableFont(TTFont(FONT),{'wght':wght,'wdth':wdth});t.flavor=None
        b=io.BytesIO();t.save(b);s.t=t;s.gs=t.getGlyphSet();s.order=t.getGlyphOrder();s.hf=hb.Font(hb.Face(b.getvalue()));s.tag=tag
    def shape(s,txt):
        b=hb.Buffer();b.add_str(txt);b.guess_segment_properties();hb.shape(s.hf,b);x=0;o=[]
        for i,p in zip(b.glyph_infos,b.glyph_positions): o.append((s.order[i.codepoint],x+p.x_offset,i.cluster));x+=p.x_advance
        return o,x
BOLD=Face(760,112,'b');MED=Face(520,104,'m')
class Out:
    def __init__(s): s.css=[];s.defs=[];s.gl={};s.n=0
    def uid(s,p='k'): s.n+=1;return f'{p}{s.n}'
    def glyph(s,face,g):
        k=(face.tag,g)
        if k not in s.gl:
            pen=SVGPathPen(face.gs,ntos=lambda v:str(int(round(v))));face.gs[g].draw(pen);d=pen.getCommands()
            i=f'{face.tag}{len(s.gl)}';s.gl[k]=i if d else None
            if d: s.defs.append(f'<path id="{i}" d="{d}"/>')
        return s.gl[k]
    def words(s,face,txt,size):
        """[(x, width, markup)] per word, drawn at the origin baseline"""
        gl,adv=face.shape(txt);k=size/1000;res=[];cur=None
        for g,x,c in gl:
            if txt[c]==' ': cur=None;continue
            if cur is None: cur=[x*k,''];res.append(cur)
            i=s.glyph(face,g)
            if i: cur[1]+=f'<use href="#{i}" transform="translate({f(x*k)} 0) scale({f3(k)} -{f3(k)})"/>'
        return res,adv*k
    def text(s,face,txt,size,x,y,fill=WHITE,anchor=0,extra=''):
        w,adv=s.words(face,txt,size)
        return f'<g fill="{fill}" transform="translate({f(x-adv*anchor)} {f(y)})"{extra}>'+''.join(m for _,m in w)+'</g>'
    # ---------- keyframes ----------
    def kf(s,rows,name=None):
        name=name or s.uid();o=''
        rows=sorted(rows,key=lambda r:r[0])
        for t,c in rows: o+=f'{f3(round(t/T*100,3))}%{{{c}}}'
        s.css.append(f'@keyframes {name}{{{o}}}');return name
    def bake(s,arr,tol,fmt,name=None):
        """arr: samples over [0,T]; keep only the samples linear playback needs"""
        a=np.asarray(arr,float);n=len(a);keep=[0];i=0
        if a.ndim==1:a=a[:,None]
        while i<n-1:
            j=min(i+1,n-1);best=j
            lo=2
            while i+lo<n:
                j=i+lo;q=np.linspace(0,1,lo+1)[:,None];e=np.abs(a[i]*(1-q)+a[j]*q-a[i:j+1]).max()
                if e>tol: break
                best=j;lo+=1
            i=best;keep.append(i)
        ts=np.linspace(0,T,n)
        return s.kf([(ts[k],fmt(a[k])) for k in keep],name)
an=lambda n,d=0,e='linear':f' style="animation:{n} {T:g}s {e} {f3(d-T if d>0 else d)}s infinite"'
EO='animation-timing-function:cubic-bezier(.16,1,.3,1)';EI='animation-timing-function:cubic-bezier(.7,0,.84,0)';EB='animation-timing-function:cubic-bezier(.34,1.56,.64,1)';ST='animation-timing-function:steps(1)'
# ---------- geometry ----------
def poly(p,**a):
    return '<path d="M'+'L'.join(f'{f(u)} {f(v)}' for u,v in (P(*q) for q in p))+'Z"'+''.join(f' {k.rstrip("_").replace("_","-")}="{v}"' for k,v in a.items())+'/>'
def line(p,col=WHITE,w=2,extra=''):
    return '<path d="M'+'L'.join(f'{f(u)} {f(v)}' for u,v in (P(*q) for q in p))+f'" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'
def box(x,y,z,w,d,h,top=WHITE,l='url(#gl)',r='url(#gr)',edge=1):
    X,Y,Z=x+w,y+d,z+h
    o=poly([(x,Y,Z),(X,Y,Z),(X,Y,z),(x,Y,z)],fill=l)+poly([(X,y,Z),(X,Y,Z),(X,Y,z),(X,y,z)],fill=r)+poly([(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],fill=top)
    if edge: o+=line([(x,Y,Z),(X,Y,Z),(X,y,Z)],WHITE,1.1,' opacity=".75"')+line([(X,Y,Z),(X,Y,z)],WHITE,1,' opacity=".22"')
    return o
def slab(x,y,w,d,h=.35):
    X,Y=x+w,y+d
    return poly([(x,Y,0),(X,Y,0),(X,Y,-h),(x,Y,-h)],fill='url(#gl)')+poly([(X,y,0),(X,Y,0),(X,Y,-h),(X,y,-h)],fill='url(#gr)')+poly([(x,y,0),(X,y,0),(X,Y,0),(x,Y,0)],fill='url(#ft)',stroke=STEEL,stroke_width=1.5)
# ---------- timeline ----------
WAY=[(0,0),(0,-6),(7,-6),(7,-13),(14,-13),(14,-18.2)]
SEG=[math.dist(a,b) for a,b in zip(WAY,WAY[1:])];LEN=sum(SEG)
def raw(d):
    d=min(max(d,0),LEN)
    for a,b,l in zip(WAY,WAY[1:],SEG):
        if d<=l+1e-9: return (a[0]+(b[0]-a[0])*d/l,a[1]+(b[1]-a[1])*d/l)
        d-=l
    return WAY[-1]
def path(d,r=.9):
    r=min(r,d,LEN-d);r=max(r,1e-3);q=[raw(d+r*k/8) for k in range(-8,9)];return (sum(a for a,_ in q)/17,sum(b for _,b in q)/17)
KEY=[(7.9,0),(8.85,2.9),(10.0,3.05),(11.0,7.0),(12.9,12.0),(13.9,14.7),(15.4,18.3),(16.3,21.2),(18.0,25.4),(18.85,LEN-.25),(19.15,LEN)]
_s=PchipInterpolator(*zip(*KEY))
def dist(t): return 0 if t<=7.9 else LEN if t>=19.15 else float(_s(t))
def when(d):
    a,b=7.9,19.15
    for _ in range(40):
        m=(a+b)/2
        if dist(m)<d:a=m
        else:b=m
    return a
BREAK,BUILD,DOCK=3.7,5.9,19.85
TX,TY,TH=14,-20.7,2.5           # rack that loses its top module
def smooth(u): u=min(max(u,0),1);return u*u*(3-2*u)
def cube(t):
    """x,y,z,opacity,squash of the travelling module"""
    if t<BREAK: return TX,TY,TH,1,1
    if t<BREAK+1.1:
        u=t-BREAK
        if u<.45: return TX+.09*math.sin(u*75)*(u/.45),TY,TH,1,1
        v=(u-.45)/.65;return TX+.25*v,TY+2.6*v,TH+1.3*v-4.2*v*v,1-smooth((v-.55)/.45),1
    if t<BUILD-.1: return 0,0,0,0,1
    if t<19.15: x,y=path(dist(t));return x,y,0,1,1
    x0,y0=path(LEN)
    if t<DOCK:
        v=(t-19.15)/(DOCK-19.15);e=smooth(v);return x0+(TX-x0)*e,y0+(TY-y0)*e,TH*e+2.3*4*v*(1-v)*(.6+.4*v),1,1+.1*math.sin(math.pi*v)
    u=t-DOCK;return TX,TY,TH,1,1-.2*math.exp(-6*u)*math.cos(u*22)
SHOTS={'d':dict(W=1200,H=600,wide=((700,-118),.655),close=1.66,at=(.56,.44),widec=(.5,.695)),
       'm':dict(W=600,H=760,wide=((1010,-140),.80),close=1.4,at=(.5,.45),widec=(.5,.745))}
def camera(v):
    s=SHOTS[v];W,H=s['W'],s['H'];cl=s['close']
    prod=P(TX,TY-1.2,2.0);ag=P(-.7,-.2,1.3)
    def goal(t):
        if t<2.75 or t>=20.75: return s['wide'][0],s['wide'][1],s['widec'],3.4
        if t<5.35: return prod,cl*.86,s['at'],6
        if t<7.95: return ag,cl*1.12,s['at'],5.2
        if t<18.7:
            x,y=path(min(dist(t)+.9,LEN));z=cl*(1.12 if 8.6<t<10.1 else .98 if 10.8<t<12.8 else 1.0)
            off=(0,-1.0) if 13.2<t<15.6 else (0,-1.5) if 16<t<18.1 else (0,-.6)
            p=P(x,y,1);return (p[0]+off[0]*U,p[1]+off[1]*U),z,s['at'],4.6
        return P(TX,TY-.6,2.2),cl*.84,s['at'],4.2
    dt=1/240;st=None;out=[];n=int(T*FPS)
    for lap in range(2):
        for k in range(int(T/dt)):
            t=k*dt;(fx,fy),z,(ax,ay),w=goal(t);g=np.array([fx,fy,math.log(z),ax*W,ay*H])
            if st is None: st=[g.copy(),np.zeros(5)]
            st[1]+=(w*w*(g-st[0])-2*w*st[1])*dt;st[0]+=st[1]*dt
            if lap and k%(240//FPS)==0:
                q=st[0];z=math.exp(q[2]);sx=sy=0
                for t0,a in((BREAK,7),(DOCK,9)):
                    if 0<=t-t0<.7:e=a*math.exp(-6*(t-t0));sx+=e*math.sin((t-t0)*70);sy+=e*math.cos((t-t0)*83)
                out.append((q[3]-z*q[0]+sx,q[4]-z*q[1]+sy,z*600))
    out.append(out[0]);return out
def build(v,name,role,focus,status,zone,alt):
    s=SHOTS[v];W,H=s['W'],s['H'];o=Out();M=v=='m';ts=np.linspace(0,T,int(T*FPS)+1)
    cam=camera(v);cf=lambda a:f'transform:translate({f(a[0])}px,{f(a[1])}px) scale({f3(a[2]/600)})'
    cn=o.bake(cam,.9,cf);z0=s['wide'][1];cam0=f'translate({f(s["widec"][0]*W-z0*s["wide"][0][0])} {f(s["widec"][1]*H-z0*s["wide"][0][1])}) scale({z0})'
    far=o.bake([(a[0]*.45,a[1]*.45) for a in cam],1.2,lambda a:f'transform:translate({f(a[0])}px,{f(a[1])}px)')
    fl,back,front=[],[],[]          # floor, (depth, markup), front
    # floor grid
    d=''
    for i in range(-14,34,2):
        a,b=P(i,-40),P(i,14);d+=f'M{f(a[0])} {f(a[1])}L{f(b[0])} {f(b[1])}'
    for j in range(-40,16,2):
        a,b=P(-14,j),P(32,j);d+=f'M{f(a[0])} {f(a[1])}L{f(b[0])} {f(b[1])}'
    fl.append(f'<path d="{d}" fill="none" stroke="{STEEL}" stroke-width="1" opacity=".34"/>')
    # platforms and track
    for q in((-2.9,-1.9,4.8,4.2),(9.4,-28.2,9.4,9.4),(8,-16.2,5.2,1.7),(2.9,-12.2,2.5,4.8),(-2.4,-3.9,5.1,1.8)): fl.append(slab(*q))
    pts=[path(k*LEN/120) for k in range(121)];ds='M'+'L'.join(f'{f(a)} {f(b)}' for a,b in (P(*p) for p in pts))
    for w,c,op in((62,STEEL,1),(56,SLATE,1)): fl.append(f'<path d="{ds}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" opacity="{op}"/>')
    fl.append(f'<path class="fl" d="{ds}" fill="none" stroke="{STEEL}" stroke-width="3" stroke-dasharray="10 14"/>')
    lit=[]
    for t in ts: lit.append(1000 if t<BREAK else 1000*(1-smooth((t-BREAK)/1.0)) if t<BUILD else 1000*dist(t)/LEN)
    ln=o.bake(lit,1.5,lambda a:f'stroke-dashoffset:{f(1000-a[0])}')
    for w,op in((22,.16),(4.5,1)): fl.append(f'<path d="{ds}" pathLength="1000" stroke-dasharray="1000 1010" fill="none" stroke="{GREEN}" stroke-width="{w}" stroke-linecap="butt" opacity="{op}"{an(ln)}/>')
    pu=o.kf([(0,'opacity:1'),(2.8,'opacity:1'),(3.4,f'opacity:0;{ST}'),(DOCK+.3,'opacity:0'),(DOCK+.9,'opacity:1'),(T,'opacity:1')])
    fl.append(f'<g{an(pu)}><path class="pu" d="{ds}" pathLength="1000" stroke-dasharray="16 234" fill="none" stroke="{WHITE}" stroke-width="6" stroke-linecap="round"/></g>')
    # agent console, facing +x
    b=box(-2.3,-1.7,0,.34,3.5,3.15);X=-1.96
    b+=poly([(X,1.6,2.95),(X,-1.5,2.95),(X,-1.5,.35),(X,1.6,.35)],fill=NAVY,stroke=STEEL,stroke_width=1)
    ty=o.kf([(0,'stroke-dashoffset:0'),(5.0,f'stroke-dashoffset:0;{ST}'),(5.05,f'stroke-dashoffset:1;{EO}'),(5.75,f'stroke-dashoffset:1;{EO}'),(6.3,'stroke-dashoffset:0'),(T,'stroke-dashoffset:0')])
    for i,(a,w,c) in enumerate(((1.3,.35,GREEN),(1.3,1.7,WHITE),(1.0,1.5,STEEL),(1.0,1.9,WHITE),(1.3,.8,GREEN))):
        zz=2.6-i*.46;b+=line([(X,a,zz),(X,a-w,zz)],c,5,f' pathLength="1" stroke-dasharray="1 2"{an(ty,.01+i*.2)}')
    back.append((-2.3,b))
    # review gate across the first leg
    y=-3.05
    back.append((-6,box(-2.05,y-.3,0,.6,.6,3.1)))
    lamp=o.kf([(0,f'opacity:1;{ST}'),(BREAK,f'opacity:0;{ST}'),(9.85,f'opacity:1;{ST}'),(T,'opacity:1')])
    sc=o.kf([(0,'transform:translateY(0);opacity:0'),(8.8,f'transform:translateY(0);opacity:0'),(8.9,'transform:translateY(0);opacity:1;animation-timing-function:ease-in-out'),(9.4,'transform:translateY(112px);opacity:1;animation-timing-function:ease-in-out'),(9.85,'transform:translateY(8px);opacity:1'),(9.95,'transform:translateY(0);opacity:0'),(T,'transform:translateY(0);opacity:0')])
    r=1.12;zt=2.9;a,b_,c_,d_=(-r,y-r,zt),(r,y-r,zt),(r,y+r,zt),(-r,y+r,zt)
    back.append((-5,f'<g opacity="0"{an(sc)}>'+line([d_,a,b_],GREEN,3)+'</g>'))
    front.append(f'<g opacity="0"{an(sc)}>'+poly([a,b_,c_,d_],fill=GREEN,opacity='.22')+line([d_,c_,b_],GREEN,4)+'</g>')
    front.append(box(1.75,y-.3,0,.6,.6,3.1)+box(-2.05,y-.3,3.1,4.4,.6,.6)+line([(-1.6,y+.3,3.4),(1.9,y+.3,3.4)],SLATE,7)+f'<g{an(lamp)}>'+line([(-1.6,y+.3,3.4),(1.9,y+.3,3.4)],GREEN,7)+'</g>')
    # scoped access: other systems stay behind bollards that rise as the module passes
    for x in(1.9,3.7,5.5):
        fl.append(line([(x,-5.0,0),(x,-3.4,0)],SLATE,16)+line([(x,-5.0,0),(x,-3.4,0)],STEEL,2,' stroke-dasharray="5 7"'))
        fl.append(slab(x-.75,-3.5,1.5,1.5,.25)+box(x-.5,-3.25,0,1,1,.8+.25*(x>3)+.25*(x>5),STEEL,'url(#gl)','url(#gr)'))
    o.defs.append(f'<clipPath id="up"><path d="M-40 -400V0L0 24L40 0V-400Z"/></clipPath>')
    def riser(x,y,w,dp,h,tc,lead,hold,top,clipid):
        hh=h*U+30
        key=(h,lead,hold)
        if key not in riser.k: riser.k[key]=o.kf([(0,f'transform:translateY({f(hh)}px)'),(10-lead,f'transform:translateY({f(hh)}px);{EB}'),(10-lead+.42,'transform:translateY(0)'),(10+hold,f'transform:translateY(0);{EI}'),(10+hold+.4,f'transform:translateY({f(hh)}px)'),(T,f'transform:translateY({f(hh)}px)')])
        px,py=P(x,y);L=P(-w/2,dp/2);R=P(w/2,-dp/2);Bt=P(w/2,dp/2)
        if clipid not in riser.c:
            riser.c.add(clipid);o.defs.append(f'<clipPath id="{clipid}"><path d="M{f(L[0]-3)} -300V{f(L[1])}L{f(Bt[0])} {f(Bt[1]+1)}L{f(R[0]+3)} {f(R[1])}V-300Z"/></clipPath>')
        return f'<g transform="translate({f(px)} {f(py)})"><g clip-path="url(#{clipid})"><g transform="translate(0 {f(hh)})"{an(riser.k[key],tc-10)}>{box(-w/2,-dp/2,0,w,dp,h,top)}</g></g></g>'
    riser.k={};riser.c=set()
    for i in range(9):
        x=1.25+i*.58;tc=when(6+x);fl.append(poly([(x-.16,-7.4,0),(x+.16,-7.4,0),(x+.16,-7.08,0),(x-.16,-7.08,0)],fill=NAVY)+poly([(x-.16,-4.92,0),(x+.16,-4.92,0),(x+.16,-4.6,0),(x-.16,-4.6,0)],fill=NAVY))
        back.append((x-7.24,riser(x,-7.24,.3,.3,1.35,tc,.75,.55,GREEN,'pb')));front.append(riser(x,-4.76,.3,.3,.85,tc,.75,.55,GREEN,'pb'))
    # customer data: people cards behind a wall that rises before the module arrives
    b=''
    for i in range(3):
        yy=-8.9-i*1.2;xx=4.3;
        c=box(xx-.12,yy-.48,0,.24,.96,2.3);X=xx+.12
        cx,cy=P(X,yy,1.62);c+=f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="7.5" ry="9.5" transform="rotate(-8 {f(cx)} {f(cy)})" fill="{WHITE}"/>'
        q=[P(X,yy+.33,.72),P(X,yy+.33,1.0),P(X,yy,1.42),P(X,yy-.33,1.0),P(X,yy-.33,.72)]
        c+=f'<path d="M{f(q[0][0])} {f(q[0][1])}L{f(q[1][0])} {f(q[1][1])}Q{f(q[2][0]-6)} {f(q[2][1])} {f(q[2][0])} {f(q[2][1]+2)}Q{f(q[3][0])} {f(q[3][1]-10)} {f(q[3][0])} {f(q[3][1])}L{f(q[4][0])} {f(q[4][1])}Z" fill="{WHITE}"/>'
        back.append((xx+yy,c))
    for i in range(5):
        yy=-7.75-i*.98;back.append((5.75+yy+1,riser(5.75,yy,.22,.92,1.45,when(13+(-6-yy)),1.15,.9,GREEN,'pw')))
    # audit ledger, facing +y
    Y=-14.9;b=box(8.3,Y-.34,0,4.6,.34,3.5)+poly([(8.5,Y,3.3),(12.7,Y,3.3),(12.7,Y,.3),(8.5,Y,.3)],fill=NAVY,stroke=STEEL,stroke_width=1)
    wr=o.kf([(0,'opacity:1;transform:none'),(4.6,f'opacity:1;transform:none;{ST}'),(4.7,f'opacity:0;transform:translateX(-26px);{ST}'),(16.2,f'opacity:0;transform:translateX(-26px);{EO}'),(16.75,'opacity:1;transform:none'),(T,'opacity:1;transform:none')])
    for i,w in enumerate(('REVIEWED','SCOPED','DATA KEPT OUT','LOGGED')):
        px,py=P(8.75,Y,2.62-i*.68)
        b+=f'<g transform="matrix({f3(C)} .5 0 1 {f(px)} {f(py)})"><g{an(wr,.01+i*.38)}><path d="M0 -8L7 -1L19 -17" fill="none" stroke="{GREEN}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'+o.text(BOLD,w,12.6,28,-1)+'</g></g>'
    back.append((-4.7,b))
    # production
    led=o.kf([(0,'opacity:1'),(BREAK+.05,f'opacity:1;{ST}'),(BREAK+.12,f'opacity:.1;{ST}'),(BREAK+.22,f'opacity:.9;{ST}'),(BREAK+.3,f'opacity:0;{ST}'),(DOCK+.1,f'opacity:0;{EO}'),(DOCK+.5,'opacity:1'),(T,'opacity:1')])
    hop=o.kf([(0,'transform:none'),(DOCK,f'transform:none;{EO}'),(DOCK+.2,f'transform:translateY(-20px);{EI}'),(DOCK+.42,f'transform:none;{EO}'),(DOCK+.52,f'transform:translateY(-5px);{EI}'),(DOCK+.64,'transform:none'),(T,'transform:none')])
    racks=[]
    for r_,(yy,h) in enumerate(((-20.7,3.7),(-23.5,4.7),(-26.3,5.9))):
        for x in(11.2,14,16.8):
            tgt=(x,yy)==(TX,TY);hh=TH if tgt else h;w=.8;b=box(x-w,yy-w,0,1.6,1.6,hh)
            n=int((hh-.3)/.42);v1=v2='';g1=''
            for k in range(n):
                zz=.35+k*.42;a,c=P(x-.6,yy+w,zz),P(x+.22,yy+w,zz);v1+=f'M{f(a[0])} {f(a[1])}L{f(c[0])} {f(c[1])}'
                a,c=P(x+.45,yy+w,zz),P(x+.6,yy+w,zz);g1+=f'M{f(a[0])} {f(a[1])}L{f(c[0])} {f(c[1])}'
                a,c=P(x+w,yy+.55,zz),P(x+w,yy-.55,zz);v2+=f'M{f(a[0])} {f(a[1])}L{f(c[0])} {f(c[1])}'
            b+=f'<path d="{v1}" stroke="{NAVY}" stroke-width="7"/><path d="{v2}" stroke="{NAVY}" stroke-width="5" opacity=".7"/>'
            dl=.01+.085*math.hypot(x-TX,yy-TY)
            b+=f'<g{an(led,dl)}><path d="{v1}" stroke="{WHITE}" stroke-width="3" opacity=".9"/><path class="tw{(r_+int(x))%3}" d="{g1}" stroke="{GREEN}" stroke-width="7"/></g>'
            racks.append((x+yy,f'<g{an(hop,dl) if not tgt else ""}>{b}</g>'))
    back+=racks
    # floor light that dies and returns
    px,py=P(14,-23.5);fl.insert(7,f'<ellipse cx="{f(px)}" cy="{f(py)}" rx="330" ry="190" fill="url(#gg)"{an(led)}/>')
    px,py=P(TX,TY);rg=o.kf([(0,'transform:scale(.1);opacity:0'),(DOCK,f'transform:scale(.1);opacity:0;{ST}'),(DOCK+.01,f'transform:scale(.1);opacity:1;{EO}'),(DOCK+1.7,'transform:scale(1);opacity:0'),(T,'transform:scale(1);opacity:0')])
    rings=f'<g transform="translate({f(px)} {f(py)})">'+''.join(f'<ellipse rx="{r}" ry="{f(r*.577)}" fill="none" stroke="{GREEN}" stroke-width="{w}" opacity="0"{an(rg,.01+k*.16)}/>' for k,(r,w) in enumerate(((620,9),(520,5),(400,3))))+'</g>'
    al=[(0,'transform:scale(.1);opacity:0')]
    for k in range(3): t0=BREAK+.35+k*.62;al+=[(t0,f'transform:scale(.1);opacity:0;{ST}'),(t0+.01,f'transform:scale(.1);opacity:1;{EO}'),(t0+.6,'transform:scale(1);opacity:0')]
    al.append((T,'transform:scale(1);opacity:0'));al=o.kf(al)
    rings+=f'<g transform="translate({f(px)} {f(py-TH*U)})"><ellipse rx="190" ry="110" fill="none" stroke="{WHITE}" stroke-width="4" opacity="0"{an(al)}/></g>'
    fl.append(rings)
    # ---------- the module ----------
    cs=[cube(t) for t in ts];cp=[P(c[0],c[1],c[2]) for c in cs]
    # jump cuts need hard steps, so bake position and visibility separately
    vis=o.bake([c[3] for c in cs],.03,lambda a:f'opacity:{f3(a[0])}')
    pos=o.bake(cp,.5,lambda a:f'transform:translate({f(a[0])}px,{f(a[1])}px)');sq=o.bake([c[4] for c in cs],.012,lambda a:f'transform:scale({f3(2-a[0])},{f3(a[0])})')
    gp=o.bake([P(c[0],c[1],0 if BREAK+1<t<19.3 else c[2]) for c,t in zip(cs,ts)],.8,lambda a:f'transform:translate({f(a[0])}px,{f(a[1])}px)')
    home=P(TX,TY,TH);h0=f'transform="translate({f(home[0])} {f(home[1])})"'
    w=.76;m=''
    sl=o.kf([(0,'transform:none;opacity:1'),(5.0,f'transform:none;opacity:1;{ST}'),(5.05,f'transform:translateY(-150px);opacity:0;{ST}'),(6.2,'transform:translateY(-150px);opacity:0;animation-timing-function:cubic-bezier(.5,0,.9,.6)'),(6.52,f'transform:none;opacity:1;{EO}'),(6.62,f'transform:translateY(-9px);opacity:1;{EI}'),(6.74,'transform:none;opacity:1'),(T,'transform:none;opacity:1')])
    ck=o.kf([(0,'stroke-dashoffset:0'),(5.0,f'stroke-dashoffset:0;{ST}'),(5.05,f'stroke-dashoffset:1;{ST}'),(9.8,f'stroke-dashoffset:1;{EO}'),(10.25,'stroke-dashoffset:0'),(T,'stroke-dashoffset:0')])
    for k in range(3):
        q=box(-w,-w,k*.42,2*w,2*w,.42)
        if k==2: q+=line([(-.34,.12,1.26),(.0,.38,1.26),(.3,-.42,1.26)],GREEN,9,f' pathLength="1" stroke-dasharray="1 2"{an(ck)}')
        m+=f'<g{an(sl,.01+k*.34)}>{q}</g>'
    pips=''
    for k,tt in enumerate((9.9,when(6+6.2),when(13+5),when(20+5.2))):
        zz=.63;a,b=(-.5+k*.3,w,zz),(-.36+k*.3,w,zz);pips+=line([a,b],NAVY,11)
        pn=o.kf([(0,f'opacity:1;{ST}'),(5,f'opacity:0;{ST}'),(tt,f'opacity:1;{ST}'),(T,'opacity:1')]);pips+=line([a,b],GREEN,7,an(pn))
    pv=o.kf([(0,f'opacity:1;{ST}'),(5,f'opacity:0;{ST}'),(7.3,'opacity:0'),(7.5,'opacity:1'),(T,'opacity:1')])
    m+=f'<g{an(pv)}>{pips}</g>'
    gv=o.kf([(0,f'opacity:0;{ST}'),(6.2,'opacity:0'),(6.6,'opacity:1'),(19.2,'opacity:1'),(19.5,'opacity:0'),(T,'opacity:0')])
    shadow=f'<g {h0}{an(gp)}><g opacity="0"{an(gv)}><ellipse rx="96" ry="55" fill="url(#gs)"/>'+poly([(-.9,-.9),(.95,-.9),(.95,1.0),(-.9,1.0)],fill=SLATE,opacity='.55')+'</g></g>'
    mod=f'<g {h0}{an(pos)}><g{an(vis)}><g{an(sq)}>{m}</g></g></g>'
    # status flag over the damaged rack
    fx,fy=P(TX,TY,5.3)
    def flag(col,inner,rows): return f'<g transform="translate({f(fx)} {f(fy)})"><g{" opacity=\"0\"" if col==WHITE else ""}{an(o.kf(rows))}><path d="M0 34L-10 20H10Z" fill="{col}"/><circle r="25" fill="{col}"/>{inner}</g></g>'
    on,off='transform:scale(1);opacity:1','transform:scale(0);opacity:0'
    flags=flag(WHITE,f'<path d="M0 -13V3" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/><circle cy="13" r="4" fill="{NAVY}"/>',[(0,off),(BREAK+.3,f'{off};{EB}'),(BREAK+.7,on),(18.9,f'{on};{EI}'),(19.2,off),(T,off)])
    flags+=flag(GREEN,f'<path d="M-11 0L-3 8L11 -8" fill="none" stroke="{NAVY}" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>',[(0,on),(BREAK-.1,f'{on};{EI}'),(BREAK+.2,off),(DOCK+.25,f'{off};{EB}'),(DOCK+.7,on),(T,on)])
    # drifting dust
    dust=''
    for k in range(16):
        x,y=P(-3+k*1.35,-k*1.75+((k*7)%5)-1,1+((k*3)%4)*.7);dust+=f'<circle class="du" cx="{f(x)}" cy="{f(y)}" r="{1.6+k%3*.7:.1f}" fill="{WHITE}" style="animation-delay:-{(k*1.7)%8:.1f}s"/>'
    # distant skyline, slower than the camera
    sky=''
    for k in range(-6,16):
        h=90+((k*53)%7)*26;x=k*92;y=150+((k*31)%5)*14;sky+=f'M{x} {y}V{y-h}L{x+30} {y-h-17}L{x+60} {y-h}V{y}Z'
    skyy=-60 if not M else 60
    # ---------- titles ----------
    g=o.words(BOLD,name,100)[1];big=(min(W-120,640) if not M else W-72)/g*100;big=min(big,84)
    tx,ty_=(60,116) if not M else (36,98)
    letters='';gl,_=BOLD.shape(name);kk=big/1000
    li=o.kf([(0,'transform:none;opacity:1'),(T,'transform:none;opacity:1')])
    for i_,(gn,x,c) in enumerate(gl):
        i=o.glyph(BOLD,gn)
        if i: letters+=f'<use href="#{i}" transform="translate({f(x*kk)} 0) scale({f3(kk)} -{f3(kk)})"/>'
    sm=.36 if not M else .42;tg=(tx,60 if not M else 56)
    nm=o.kf([(0,'transform:none;animation-timing-function:linear'),(2.65,'transform:none;animation-timing-function:cubic-bezier(.65,0,.2,1)'),(3.45,f'transform:translate({tg[0]-tx}px,{tg[1]-ty_}px) scale({sm});animation-timing-function:linear'),(21.0,f'transform:translate({tg[0]-tx}px,{tg[1]-ty_}px) scale({sm});animation-timing-function:cubic-bezier(.65,0,.15,1)'),(22.0,'transform:none'),(T,'transform:none')])
    tw_=o.words(BOLD,name,big*sm)[1];tb=o.kf([(0,'opacity:0'),(3.1,'opacity:0'),(3.5,'opacity:.86'),(20.9,'opacity:.86'),(21.2,'opacity:0'),(T,'opacity:0')])
    title=f'<rect x="{tx-16}" y="{f(tg[1]-big*sm*.36-21)}" width="{f(tw_+32)}" height="42" rx="21" fill="{NAVY}" opacity="0"{an(tb)}/><g transform="translate({tx} {ty_})"><g fill="{WHITE}"{an(nm)}>{letters}</g></g>'
    dn=o.kf([(0,'transform:none;opacity:1'),(2.5,f'transform:none;opacity:1;{EI}'),(2.8,f'transform:translateX(-24px);opacity:0;{ST}'),(2.85,f'transform:translateY(26px);opacity:0;{ST}'),(21.7,f'transform:translateY(26px);opacity:0;{EO}'),(22.4,'transform:none;opacity:1'),(T,'transform:none;opacity:1')])
    rs=min(33 if not M else 30,33*(W-2*tx)/max(o.words(BOLD,role,33)[1],1));y=ty_+(48 if not M else 46)
    title+=f'<g{an(dn,.01)}>'+o.text(BOLD,role,rs,tx+1,y,GREEN)+'</g>'
    fs=22 if not M else min(23,23*(W-2*tx)/o.words(MED,focus,23)[1]);y+=36
    title+=f'<g{an(dn,.1)}>'+o.text(MED,focus,fs,tx+1,y)+'</g>';y+=24
    sw=o.words(BOLD,status,19)[1];title+=f'<g{an(dn,.2)}><rect x="{tx}" y="{y}" width="{f(sw+62)}" height="42" rx="21" fill="{GREEN}"/><circle class="pg" cx="{tx+24}" cy="{y+21}" r="6" fill="{NAVY}"/><circle cx="{tx+24}" cy="{y+21}" r="6" fill="{NAVY}"/>'+o.text(BOLD,status,19,tx+42,y+27.5,NAVY)+o.text(BOLD,zone,19,tx+sw+84,y+27.5)+'</g>'
    # captions
    CAP=[('Something breaks.',3.15,5.35),('An agent drafts a fix.',5.85,8.2),('A reviewer checks it.',8.6,10.5),('It gets only the access it needs.',10.85,13.05),('Customer data stays out of reach.',13.4,15.75),('Every step is logged.',16.1,18.3),('Production recovers.',19.3,21.3)]
    cz=54 if not M else 51;caps='';lh=cz*1.16
    for txt,a,b in CAP:
        lines=[txt]
        if M and o.words(BOLD,txt,cz)[1]>W-2*tx:
            ws=txt.split();best=min(range(1,len(ws)),key=lambda k:max(o.words(BOLD,' '.join(ws[:k]),cz)[1],o.words(BOLD,' '.join(ws[k:]),cz)[1]));lines=[' '.join(ws[:best]),' '.join(ws[best:])]
        n=o.kf([(0,f'transform:translateY({f(lh)}px)'),(a,f'transform:translateY({f(lh)}px);{EO}'),(a+.6,'transform:none'),(b-.35,f'transform:none;{EI}'),(b,f'transform:translateY(-{f(lh)}px);{ST}'),(b+.6,f'transform:translateY({f(lh)}px)'),(T,f'transform:translateY({f(lh)}px)')])
        wi=0
        for l,t_ in enumerate(lines):
            by=H-46-(len(lines)-1-l)*lh;caps+=f'<g clip-path="url(#cl{int(by)})"><g transform="translate({tx} {f(by)})" fill="{WHITE}">'
            cid=f'<clipPath id="cl{int(by)}"><rect x="0" y="{f(by-cz*.86)}" width="{W}" height="{f(lh)}"/></clipPath>'
            if cid not in o.defs:o.defs.append(cid)
            for x,mk in o.words(BOLD,t_,cz)[0]: caps+=f'<g transform="translate(0 {f(lh)})"{an(n,.001+wi*.065)}>{mk}</g>';wi+=1
            caps+='</g></g>'
    scr=o.kf([(0,'opacity:0'),(2.8,'opacity:0'),(3.4,'opacity:1'),(21,'opacity:1'),(21.6,'opacity:0'),(T,'opacity:0')])
    dk=o.kf([(0,'opacity:0'),(BREAK+.25,f'opacity:0;{EO}'),(BREAK+.6,'opacity:.45'),(5.2,'opacity:.45'),(5.9,'opacity:0'),(T,'opacity:0')])
    tsc=o.kf([(0,'opacity:1'),(2.6,'opacity:1'),(3.3,'opacity:.12'),(21.2,'opacity:.12'),(21.9,'opacity:1'),(T,'opacity:1')])
    back.sort(key=lambda q:q[0])
    grad=lambda i,a,b,x='x1="0" y1="0" x2="0" y2="1"':f'<linearGradient id="{i}" {x}><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
    defs=grad('gl',STEEL,NAVY)+grad('gr',SLATE,NAVY)+f'<linearGradient id="ft"><stop stop-color="{NAVY}"/><stop offset="1" stop-color="{SLATE}"/></linearGradient><radialGradient id="gg"><stop stop-color="{GREEN}" stop-opacity=".42"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient><radialGradient id="gs"><stop offset=".3" stop-color="{GREEN}" stop-opacity=".6"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient><radialGradient id="bg" cx=".62" cy=".5" r=".75"><stop stop-color="{STEEL}" stop-opacity=".55"/><stop offset="1" stop-color="{NAVY}" stop-opacity="0"/></radialGradient><linearGradient id="sb" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{NAVY}" stop-opacity="0"/><stop offset=".62" stop-color="{NAVY}" stop-opacity=".9"/><stop offset="1" stop-color="{NAVY}"/></linearGradient><linearGradient id="tb" x1="0" y1="0" x2="{0 if M else .5}" y2="{1 if M else .5}"><stop offset=".25" stop-color="{NAVY}" stop-opacity=".95"/><stop offset="{.72 if M else .8}" stop-color="{NAVY}" stop-opacity="0"/></linearGradient><clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>'+''.join(o.defs)
    css='.pu{animation:pu 1.9s linear infinite}.fl{animation:fl 1.6s linear infinite}.tw0,.tw1,.tw2{animation:tw 1.7s steps(1) infinite}.tw1{animation-duration:2.3s}.tw2{animation-duration:2.9s}.du{opacity:.35;animation:du 8s linear infinite}.pg{transform-box:fill-box;transform-origin:center;animation:pg 2.4s ease-out infinite}@keyframes pu{to{stroke-dashoffset:-250}}@keyframes fl{to{stroke-dashoffset:-24px}}@keyframes tw{45%{opacity:.25}60%{opacity:1}}@keyframes du{0%{transform:none;opacity:0}30%{opacity:.5}100%{transform:translate(18px,-90px);opacity:0}}@keyframes pg{0%{transform:scale(1);opacity:.8}80%,100%{transform:scale(2.6);opacity:0}}'+''.join(o.css)+'@media (prefers-reduced-motion:reduce){*{animation:none!important}.du,.pg,.pu{opacity:0}}'
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d"><title id="t">{html.escape(name)}, {html.escape(role)}</title><desc id="d">{html.escape(alt)}</desc><defs>{defs}</defs><style>{css}</style><g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="{NAVY}"/><rect width="{W}" height="{H}" fill="url(#bg)"/>
<g transform="translate({f(cam[0][0]*.45)} {f(cam[0][1]*.45)})"{an(far)}><path transform="translate(0 {skyy})" d="{sky}" fill="{STEEL}" opacity=".16"/></g>
<g transform="{cam0}"{an(cn)}>{''.join(fl)}{''.join(m for _,m in back)}{shadow}{mod}{''.join(front)}{flags}{dust}</g>
<rect width="{W}" height="{H}" fill="{SLATE}" opacity="0"{an(dk)}/><rect width="{W}" height="{H*.62:.0f}" fill="url(#tb)"{an(tsc)}/><rect y="{H*.68:.0f}" width="{W}" height="{H*.32:.0f}" fill="url(#sb)" opacity="0"{an(scr)}/>{title}{caps}</g><rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="19" fill="none" stroke="{STEEL}" stroke-width="3"/></svg>'''
    return svg
