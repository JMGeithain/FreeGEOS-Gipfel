"""Malt Karten, Blumen, Ziffern und die vier Wanderer fuer Gipfelglueck.
Alles in einfachen Einheiten; cv(w, h, sz) stellt den Massstab ein.
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
import numpy as np, cairocffi as cairo, math
SS = 4; pi = math.pi

class cv:
    """Zeichenflaeche w x h einfache Einheiten, Massstab sz/2"""
    def __init__(s,w,h,sz):
        s.w,s.h = int(w*sz/2),int(h*sz/2); s.S = cairo.ImageSurface(cairo.FORMAT_ARGB32,s.w*SS,s.h*SS)
        s.k = cairo.Context(s.S); s.k.scale(s.w*SS/w,s.h*SS/h)
    def out(s):
        """RGBA, verkleinert; RGB nicht mit Alpha malgenommen"""
        a = np.frombuffer(s.S.get_data(),np.uint8).reshape(s.h*SS,s.w*SS,4).astype(float)
        a = a.reshape(s.h,SS,s.w,SS,4).mean((1,3)); al = a[...,3:]
        return np.concatenate([np.clip(a[...,2::-1]*255/np.maximum(al,1),0,255),al],-1)
def hx(c): return tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
def ell(k,x,y,rx,ry,c,rot=0,al=1):
    k.save(); k.translate(x,y); k.rotate(rot); k.scale(rx,ry); k.arc(0,0,1,0,2*pi); k.restore()
    if c: k.set_source_rgba(*(hx(c) if isinstance(c,str) else c),al); k.fill()
def poly(k,pts,c,al=1):
    k.move_to(*pts[0]); [k.line_to(*p) for p in pts[1:]]; k.close_path(); k.set_source_rgba(*hx(c),al); k.fill()
def rr(k,x,y,w,h,r):
    k.new_sub_path(); k.arc(x+w-r,y+r,r,-pi/2,0); k.arc(x+w-r,y+h-r,r,0,pi/2); k.arc(x+r,y+h-r,r,pi/2,pi); k.arc(x+r,y+r,r,pi,1.5*pi); k.close_path()
def grad(k,x0,y0,x1,y1,*cs):
    g = cairo.LinearGradient(x0,y0,x1,y1)
    for i,c in enumerate(cs): g.add_color_stop_rgb(i/(len(cs)-1),*hx(c))
    k.set_source(g)
def rad(k,x,y,r,*cs):
    g = cairo.RadialGradient(x,y,0,x,y,r)
    for i,c in enumerate(cs): g.add_color_stop_rgb(i/(len(cs)-1),*hx(c))
    k.set_source(g)

# ------------------------------------------------------------- Blumen
# 0 Enzian blau, 1 Alpenrose rot, 2 Arnika gelb, 3 Klee gruen
SUIT = [('16307e','2f62d0','8fbcff'),('8c0f34','dc2a55','ffa9b8'),('b06400','f7a800','ffe58a'),('0e5a28','2a9e44','a6e68c')]
def leaf(k,x,y,l,w,rot,c1='2f8a3c',c2='1b5e2a'):
    k.save(); k.translate(x,y); k.rotate(rot); k.move_to(0,0); k.curve_to(l*.3,-w,l*.7,-w,l,0); k.curve_to(l*.7,w,l*.3,w,0,0)
    k.set_source_rgb(*hx(c1)); k.fill(); k.move_to(0,0); k.line_to(l,0); k.curve_to(l*.7,w,l*.3,w,0,0); k.set_source_rgb(*hx(c2)); k.fill(); k.restore()
def flower(k,s,x,y,r):
    """Bluete der Farbe s, Mitte x, y, Halbmesser r"""
    k.save(); k.translate(x,y); k.scale(r,r)
    if s == 0:
        for i in range(5):
            k.save(); k.rotate(i*2*pi/5-pi/2)
            k.move_to(0,-.10); k.curve_to(.35,-.52,.72,-.40,1.0,0); k.curve_to(.72,.40,.35,.52,0,.10); k.close_path()
            grad(k,0,0,1,0,'122a86','2756d6','4f86f4'); k.fill_preserve(); k.set_source_rgb(*hx('0f2168')); k.set_line_width(.05); k.stroke()
            k.set_line_width(.045); k.set_source_rgba(1,1,1,.45); k.move_to(.32,0); k.line_to(.78,0); k.stroke()
            k.restore()
        for i in range(5):
            k.save(); k.rotate(i*2*pi/5-pi/2+pi/5); poly(k,[(.1,-.10),(.52,0),(.1,.10)],'86b0ff'); k.restore()
        rad(k,0,0,.26,'ffffff','d8f0c0','5a90e0'); k.arc(0,0,.24,0,7); k.fill()
    elif s == 1:
        for cx,cy,q in ((-.42,.30,.56),(.44,.30,.56),(0,-.40,.60),(0,.08,.62)):
            k.save(); k.translate(cx,cy); k.scale(q,q)
            for i in range(5):
                k.save(); k.rotate(i*2*pi/5-pi/2+cx); k.save(); k.translate(.55,0); k.scale(.46,.40); k.arc(0,0,1,0,7); k.restore()
                rad(k,.2,0,.9,'ff8aa2','ea3c64','c81c48'); k.fill_preserve(); k.set_source_rgb(*hx('8a0e30')); k.set_line_width(.07); k.stroke(); k.restore()
            for i in range(5): a = i*2*pi/5; ell(k,.34*math.cos(a),.34*math.sin(a),.08,.08,'ffe27a')
            ell(k,0,0,.13,.13,'fff2c0'); k.restore()
    elif s == 2:
        for ring,(n,l,c1,c2) in enumerate(((12,1.0,'f59a00','ffd23c'),(12,.80,'ffb914','ffe87a'))):
            for i in range(n):
                k.save(); k.rotate((i+ring*.5)*2*pi/n); k.move_to(.15,0); k.curve_to(.4,-.20,l*.95,-.18,l,-.02); k.curve_to(l*.95,.18,.4,.20,.15,0)
                grad(k,.2,0,l,0,c1,c2); k.fill_preserve(); k.set_source_rgb(*hx('b46a00')); k.set_line_width(.028); k.stroke(); k.restore()
        rad(k,-.06,-.08,.36,'c97a1c','8a4708','5e2c04'); k.arc(0,0,.31,0,7); k.fill()
        for i in range(14): a = i*2.4; q = .27*math.sqrt(i/14); ell(k,q*math.cos(a),q*math.sin(a),.035,.035,'f0b040')
    else:
        k.set_line_width(.13); k.set_source_rgb(*hx('1c6e2e')); k.move_to(0,.1); k.curve_to(.1,.5,.05,.8,.35,1.02); k.stroke()
        for i in range(4):
            k.save(); k.rotate(i*pi/2+pi/4); k.move_to(0,0); k.curve_to(.18,-.62,.62,-.62,.70,-.30); k.curve_to(.94,-.34,.94,.34,.70,.30); k.curve_to(.62,.62,.18,.62,0,0)
            rad(k,.35,0,.62,'7fd860','36a84a','1a7c34'); k.fill_preserve(); k.set_source_rgb(*hx('0c5020')); k.set_line_width(.055); k.stroke()
            k.set_source_rgba(.85,1,.75,.75); k.set_line_width(.06); k.move_to(.42,-.34); k.curve_to(.60,-.16,.60,.16,.42,.34); k.stroke(); k.restore()
    k.restore()

# ------------------------------------------------------------- Karten
BW,BH,SW,SH = 46,66,28,40           # grosse und kleine Karte
def paper(k,W,H,r):
    rr(k,.35,.35,W-.7,H-.7,r); k.set_source_rgb(*hx('8d8272')); k.fill()
    rr(k,.9,.9,W-1.8,H-1.8,r-.5); grad(k,0,0,0,H,'fffdf4','f2ead6'); k.fill()
PANEL = [('a9d2ff','4d86e4','2350b4'),('ffc9d0','f0607e','b81e48'),('fff3b0','fcc93e','e08a10'),('d2f5b4','66c25c','237c38')]
def face(sz,s,big):
    W,H = (BW,BH) if big else (SW,SH); c = cv(W,H,sz); k = c.k; paper(k,W,H,4.2 if big else 2.8)
    b = 2.6 if big else 1.8; rr(k,b,b,W-2*b,H-2*b,2.6 if big else 1.6); k.clip()
    grad(k,0,0,W*.25,H,*PANEL[s]); k.paint()
    if big:
        for i in range(12):                             # Lichtstrahlen
            a = i*pi/6+.13; k.move_to(23,25); k.line_to(23+80*math.cos(a),25+80*math.sin(a)); k.line_to(23+80*math.cos(a+.26),25+80*math.sin(a+.26)); k.close_path()
        k.set_source_rgba(1,1,1,.17); k.fill()
        k.move_to(0,54); k.curve_to(12,46,22,56,34,51); k.curve_to(40,48.5,44,50,46,51); k.line_to(46,66); k.line_to(0,66); k.close_path()
        k.set_source_rgba(*hx(SUIT[s][0]),.42); k.fill()
        leaf(k,30,58,13,3.6,-2.75); leaf(k,34,58,11,3.4,-.35); leaf(k,32,60,9,3,-1.9)
        flower(k,s,33.5,52.5,8.6); flower(k,s,10.5,56.5,4.6)
    else: flower(k,s,8.8,29.5,5.4); flower(k,s,20.5,31.5,4.2)
    return c.out()
def sun(k,x,y,r):
    for i in range(12):
        a = i*pi/6; k.save(); k.translate(x,y); k.rotate(a); poly(k,[(r*.95,-r*.24),(r*(1.62 if i%2 else 1.42),0),(r*.95,r*.24)],'ffc21a' if i%2 else 'ff9d1e'); k.restore()
    rad(k,x-r*.25,y-r*.3,r*1.4,'fff7b0','ffdc3c','ffae14'); k.arc(x,y,r,0,7); k.fill_preserve(); k.set_source_rgb(*hx('d47a00')); k.set_line_width(r*.07); k.stroke()
    for o in (-1,1):
        ell(k,x+o*r*.34,y-r*.10,r*.11,r*.16,'5a2c00'); ell(k,x+o*r*.31,y-r*.15,r*.04,r*.05,'ffffff'); ell(k,x+o*r*.58,y+r*.22,r*.17,r*.11,'ff8a4a',al=.7)
    k.set_source_rgb(*hx('5a2c00')); k.set_line_width(r*.10); k.set_line_cap(1); k.arc(x,y+r*.12,r*.36,.35,pi-.35); k.stroke()
def cloudy(k,x,y,r,c1='f4f8ff',c2='9fb2cc'):
    for dy,c in ((r*.18,c2),(0,c1)):
        for dx,ey,q in ((-1.05,.1,.55),(-.35,-.35,.72),(.45,-.2,.68),(1.05,.15,.5)): ell(k,x+dx*r,y+ey*r+dy,q*r,q*r,c)
        k.rectangle(x-1.1*r,y+dy,2.2*r,r*.64); k.set_source_rgb(*hx(c)); k.fill()
def drops(k,x,y,r,off=0):
    for i,dx in enumerate((-.9,-.3,.3,.9)):
        yy = y+((i*.37+off)%1)*r*1.1
        k.move_to(x+dx*r,yy-r*.30); k.curve_to(x+dx*r+r*.18,yy,x+dx*r+r*.12,yy+r*.2,x+dx*r,yy+r*.2); k.curve_to(x+dx*r-r*.12,yy+r*.2,x+dx*r-r*.18,yy,x+dx*r,yy-r*.3)
        k.set_source_rgb(*hx('3f8ae8')); k.fill()
def special(sz,kind,big):
    """kind: 'joker', 'skip', 'back'"""
    W,H = (BW,BH) if big else (SW,SH); c = cv(W,H,sz); k = c.k; paper(k,W,H,4.2 if big else 2.8)
    b = 2.6 if big else 1.8; rr(k,b,b,W-2*b,H-2*b,2.6 if big else 1.6); k.clip(); q = W/46
    if kind == 'joker':
        grad(k,0,0,0,H,'5a3fc0','c85ac0','ff9a6a','ffe08a'); k.paint(); cx,cy = (23,30) if big else (9.6,14)
        for i in range(12): a = i*pi/6; k.move_to(cx,cy); k.line_to(cx+90*math.cos(a),cy+90*math.sin(a)); k.line_to(cx+90*math.cos(a+.26),cy+90*math.sin(a+.26)); k.close_path()
        k.set_source_rgba(1,1,1,.20); k.fill()
        if big:
            sun(k,23,29,10.5)
            for i,(x,y) in enumerate(((8,57),(18,59),(28.5,59),(38.5,57))): flower(k,i,x,y,4.6)
        else:
            sun(k,9.4,13,5.0)
            for i,(x,y) in enumerate(((6.4,26.5),(6.4,34),(14.6,34),(22.4,33.6))): flower(k,i,x,y,3.1)
    elif kind == 'skip':
        grad(k,0,0,0,H,'39486a','6d82a8','a9b9d2'); k.paint()
        if big:
            cloudy(k,23,24,11,'e6edf8','8796b4'); drops(k,23,42,11); drops(k,20,52,9,.4)
            for o in (-1,1): ell(k,23+o*4,24,1.2,1.7,'2c3a58')
            k.set_source_rgb(*hx('2c3a58')); k.set_line_width(1.1); k.set_line_cap(1); k.arc(23,31,3.2,pi+.5,2*pi-.5); k.stroke()
        else: cloudy(k,10.2,11,5.2,'e6edf8','8796b4'); drops(k,10,20,5); drops(k,18,28,6,.5)
    else:
        k.scale(q,H/66); grad(k,0,0,0,66,'1d5f74','134a5e','0c3546'); k.paint()
        k.set_line_width(.9); k.set_source_rgba(1,1,1,.10)
        for i in range(-8,16): k.move_to(i*7,0); k.line_to(i*7+66,66); k.move_to(i*7,66); k.line_to(i*7+66,0)
        k.stroke()
        ell(k,23,33,15.5,15.5,'e9d9a8'); ell(k,23,33,14.2,14.2,'2c86a0'); k.save(); k.arc(23,33,14.2,0,7); k.clip()
        grad(k,0,18,0,48,'5cb4dc','cfeef6'); k.paint()
        poly(k,[(4,48),(16,30),(22,38),(24,48)],'5d7f98'); poly(k,[(10,49),(26,23),(42,49)],'48647e'); poly(k,[(26,23),(42,49),(29,49),(27,38)],'34495f')
        poly(k,[(26,23),(20.2,32.4),(23.4,31),(25.6,34),(28,31.2),(31.8,32.4)],'ffffff'); poly(k,[(0,50),(0,44),(16,41),(32,44.5),(46,42),(46,50)],'3f9a48'); k.restore()
        for x,y in ((23,9.5),(23,56.5)):
            for i in range(8): a = i*pi/4; ell(k,x+2.7*math.cos(a),y+2.7*math.sin(a),2.2,.95,'f4f2e4',rot=a)
            ell(k,x,y,1.5,1.5,'f0c040')
    return c.out()
def digit(sz,t,size,w,h):
    """Zahl als Stufen: 0 frei, 1 Schatten, 2..9 dunkel (Rand) .. weiss"""
    c = cv(w,h,sz); k = c.k; k.select_font_face('Montserrat',0,1); k.set_font_size(size); q = size*.085
    k.set_line_join(1)
    x = 0; ex = [k.text_extents(d) for d in t]; tr = -size*.06
    adv = [e[4]+tr for e in ex]; tw = sum(adv)-tr; k.translate((w-tw)/2-(0 if len(t)<2 else size*.02),h/2+size*.35)
    def path():
        x = 0
        for d,a in zip(t,adv): k.move_to(x,0); k.text_path(d); x += a
    path(); k.set_source_rgb(1,0,0); k.set_line_width(q*2.6); k.stroke_preserve(); k.fill()
    path(); k.set_source_rgb(1,1,1); k.set_line_width(q*.55); k.stroke_preserve(); k.fill()
    a = c.out(); al = a[...,3]/255; v = a[...,1]/255
    lv = np.where(al>.55,2+np.round(v*7),np.where(al>.2,1,0))
    return lv.astype(int)

# ----------------------------------------------------------- Wanderer
# 0 Murmeltier, 1 Fuchs, 2 Steinbock, 3 Dachs
FUR = [('a8713a','7d4e22','e8c79a'),('ee7a1e','b84f0c','fff4e2'),('b39a7c','7f6a52','e6d8c0'),('8d929e','565a66','f8f8f6')]
HAT = [('2f8f4a','1d6431','d8b24a'),('2c62c0','1b3f85','ffffff'),('c8323a','8c1c24','ffe07a'),('e8b020','a87408','b02a2a')]
def head(k,a,mood):
    """Kopf um 0,0, Halbmesser etwa 10; mood: 0 normal, 1 blinzelt, 2 froh, 3 traurig"""
    f,d,l = FUR[a]
    def ear(x,y,rx,ry,rot=0,inn=l):
        for o in (-1,1): ell(k,o*x,y,rx,ry,d,rot*o); ell(k,o*x,y+.5,rx*.62,ry*.62,inn,rot*o)
    if a == 0: ear(7.4,-6.6,2.7,2.7)
    if a == 1:
        for o in (-1,1): poly(k,[(o*3.2,-7),(o*9.6,-14.4),(o*10.0,-3)],d); poly(k,[(o*5.0,-7),(o*8.9,-11.8),(o*8.8,-4.4)],'4a2410')
    if a == 2:
        for o in (-1,1):                                # Hoerner
            for i in range(9):
                t = i/8; ell(k,o*(3.6+5.2*math.sin(t*1.9)),-7-9.0*t+1.2*t*t,2.3-1.35*t,1.7-.8*t,'6e5238' if i%2 else '94714e')
            ell(k,o*10.4,-2.2,3.6,1.8,d,o*.35); ell(k,o*10.4,-2.0,2.2,1.0,l,o*.35)
    if a == 3: ear(7.6,-6.8,2.6,2.6,inn='f6f6f4')
    rad(k,-3,-4,15,f,f,d); k.save(); k.scale(1.06,1); k.arc(0,0,9.6,0,7); k.restore(); k.fill()
    if a == 0:
        ell(k,0,4.2,6.2,4.8,l); ell(k,-5.6,1.6,2.6,2.8,'c48d54'); ell(k,5.6,1.6,2.6,2.8,'c48d54')
    if a == 1:
        for o in (-1,1): k.move_to(0,8.4); k.curve_to(o*4,9.6,o*9.4,6,o*10,-.4); k.curve_to(o*6.4,1,o*2.6,1.2,0,3.4); k.close_path(); k.set_source_rgb(*hx(l)); k.fill()
    if a == 2: ell(k,0,4.4,5.2,5.0,l); poly(k,[(-2.6,8.6),(2.6,8.6),(0,14)],d)
    if a == 3:
        ell(k,0,3.2,8.6,6.6,l); k.move_to(-1.5,-9.4); k.line_to(1.5,-9.4); k.line_to(3,2); k.line_to(-3,2); k.close_path(); k.set_source_rgb(*hx(l)); k.fill()
        for o in (-1,1): k.move_to(o*1.7,-9.3); k.curve_to(o*6,-9,o*7.4,-4,o*6.4,2.2); k.curve_to(o*5.6,5,o*2.6,4.6,o*2.2,2); k.curve_to(o*1.9,-2,o*1.6,-6,o*1.7,-9.3); k.set_source_rgb(*hx('23252c')); k.fill()
    ey = -.8; ex = 4.0
    for o in (-1,1):
        if mood == 1: k.set_source_rgb(*hx('20160e' if a != 3 else 'ffffff')); k.set_line_width(1.0); k.set_line_cap(1); k.arc(o*ex,ey-.4,1.8,.3,pi-.3); k.stroke()
        elif mood == 2: k.set_source_rgb(*hx('20160e' if a != 3 else 'ffffff')); k.set_line_width(1.15); k.set_line_cap(1); k.arc(o*ex,ey+1.0,1.9,pi+.25,2*pi-.25); k.stroke()
        else:
            ell(k,o*ex,ey,2.2,2.6,'ffffff'); ell(k,o*(ex-.35),ey+(.7 if mood == 3 else .2),1.4,1.75,'20160e'); ell(k,o*(ex-.35)-.5,ey-.55,.55,.55,'ffffff')
            if mood == 3: k.set_source_rgb(*hx(d if a != 3 else '9a9aa4')); k.set_line_width(1.0); k.move_to(o*(ex-2),ey-4.4); k.line_to(o*(ex+2),ey-3.0); k.stroke()
    ny = 3.0
    if a == 2: ell(k,-1.3,ny+1,.6,.8,'4a3626'); ell(k,1.3,ny+1,.6,.8,'4a3626')
    else: ell(k,0,ny,1.9,1.35,'2a1a14'); ell(k,-.5,ny-.45,.55,.35,'ffffff',al=.8)
    k.set_source_rgb(*hx('3c2214')); k.set_line_width(.8); k.set_line_cap(1)
    if mood == 2:
        k.arc(0,ny+2.0,2.7,.05,pi-.05); k.close_path(); k.set_source_rgb(*hx('7a1c1c')); k.fill(); ell(k,0,ny+3.9,1.5,.8,'ff8a8a')
    elif mood == 3: k.arc(0,ny+4.7,1.9,pi+.4,2*pi-.4); k.stroke()
    else: k.arc(-1.2,ny+1.9,1.25,.2,pi-.4); k.stroke(); k.arc(1.2,ny+1.9,1.25,.4,pi-.2); k.stroke()
    if a == 0 and mood != 3: k.rectangle(-1.15,ny+(3.2 if mood != 2 else 2.0),2.3,1.9); k.set_source_rgb(1,1,.96); k.fill()
def hat(k,a):
    c,d,b = HAT[a]; k.save(); k.translate(0,-7.6); k.rotate(-.10)
    ell(k,0,.6,10.0,2.5,d); k.move_to(-6.2,.3); k.curve_to(-5.6,-7,-2.6,-8,0,-6.2); k.curve_to(2.6,-8,5.6,-7,6.2,.3); k.curve_to(3,1.8,-3,1.8,-6.2,.3); k.set_source_rgb(*hx(c)); k.fill()
    k.move_to(-6.2,.3); k.curve_to(-3,1.8,3,1.8,6.2,.3); k.line_to(6.0,-1.7); k.curve_to(3,-.2,-3,-.2,-6.0,-1.7); k.close_path(); k.set_source_rgb(*hx(b)); k.fill()
    k.move_to(5,-1); k.curve_to(6,-6,9,-9,11,-9.5); k.curve_to(10.6,-6,8.4,-2,5.6,-.6); k.set_source_rgb(*hx('fffdf0')); k.fill(); k.restore()
PW,PH = 36,40
def portrait(sz,a,mood):
    c = cv(PW,PH,sz); k = c.k; k.translate(18,24); s = 1.32 if a != 2 else 1.22; k.scale(s,s)
    b,d,l = FUR[a]
    k.save(); k.translate(0,14); ell(k,0,1,9.4,7.5,b); ell(k,0,2.6,5.6,6,l)          # Schultern
    c1,c2,_ = HAT[a]
    k.move_to(-7,-5); k.curve_to(-3,-1.8,3,-1.8,7,-5); k.line_to(7.6,-2.6); k.curve_to(3,1.2,-3,1.2,-7.6,-2.6); k.close_path(); k.set_source_rgb(*hx(c1)); k.fill()
    poly(k,[(-1.5,-1.4),(3.6,3.4),(-.2,4.4)],c2); k.restore()
    head(k,a,mood)
    if a != 2: hat(k,a)
    else: k.save(); k.scale(.62,.8); k.translate(0,-1.2); hat(k,a); k.restore()
    return c.out()
MW,MH = 17,23
def hiker(sz,a,fr):
    """fr 0, 1 = Schritte, 2 = jubelt"""
    c = cv(MW,MH,sz); k = c.k; k.translate(8.5,9.2); b,d,l = FUR[a]; q = .60 if a != 2 else .56
    lift = ((0,1.2),(1.2,0),(0,0))[fr]
    for i,o in enumerate((-1,1)): ell(k,o*2.3,12.3-lift[i],2.0,1.25,'4c2c16'); k.rectangle(o*2.3-1,9-lift[i],2,3); k.set_source_rgb(*hx(d)); k.fill()
    rr(k,-5.4,2.6,10.8,7.6,2); k.set_source_rgb(*hx(HAT[(a+1)%4][1])); k.fill()     # Rucksack
    ell(k,0,7,4.1,4.5,b); ell(k,0,7.8,2.5,3.2,l)
    k.set_source_rgb(*hx(d)); k.set_line_width(1.7); k.set_line_cap(1)
    for o in (-1,1):
        if fr == 2: k.move_to(o*3.4,5.6); k.line_to(o*6.6,1.0)
        else: k.move_to(o*3.4,5.6); k.line_to(o*(5.0+(.5 if (o>0)==(fr==0) else -.4)),8.6)
        k.stroke()
    k.save(); k.scale(q,q); head(k,a,2 if fr == 2 else 0)
    if a != 2: hat(k,a)
    else: k.save(); k.scale(.62,.8); k.translate(0,-1.2); hat(k,a); k.restore()
    k.restore(); return c.out()
def cloud(sz,fr):
    c = cv(34,26,sz); cloudy(c.k,17,9,8,'dfe7f3','8393b0'); drops(c.k,17,18,7.4,fr*.25); return c.out()
def slot(sz,kind):
    """Platzhalter einer Karte, in den Tisch gepraegt; Rot = dunkler, Gruen = heller"""
    c = cv(SW,SH,sz); k = c.k
    rr(k,1,1,SW-2,SH-2,2.8); k.set_source_rgb(.4,0,0); k.fill()
    rr(k,1,1,SW-2,SH-2,2.8); k.set_source_rgb(0,1,0); k.set_line_width(1); k.stroke()
    k.set_source_rgb(1,0,0); k.set_line_width(1.9); k.set_line_cap(1); x,y = 8.5,12
    if kind == 0:
        for o in (-2.3,2.3): k.move_to(x-3.6,y+o); k.line_to(x+3.6,y+o); k.stroke()
    elif kind == 1:
        for i in range(3): k.rectangle(x-4.6+i*3.4,y+4-i*3,2.5,2+i*3); k.fill()
    else:
        for i in range(5): a = i*2*pi/5-pi/2; ell(k,x+3.1*math.cos(a),y+3.1*math.sin(a),2.0,2.0,'ff0000')
        ell(k,x,y,1.3,1.3,'660000')
    return c.out()
def star(sz,r):
    c = cv(2*r,2*r,sz); k = c.k; k.translate(r,r); pts = []
    for i in range(8): a = i*pi/4; q = r if i%2 == 0 else r*.26; pts.append((q*math.cos(a),q*math.sin(a)))
    poly(k,pts,'fffbd0'); ell(k,0,0,r*.3,r*.3,'ffffff'); return c.out()

if __name__ == '__main__':
    from PIL import Image
    sz = 4; S = np.zeros((900,1240,4))+[110,70,35,255]
    def put(a,x,y):
        al = a[...,3:]/255; h,w = a.shape[:2]; S[y:y+h,x:x+w] = S[y:y+h,x:x+w]*(1-al)+np.concatenate([a[...,:3],np.full((h,w,1),255)],-1)*al
    def num(a,s,lv,x,y):
        r = np.linspace(0,1,8)[:,None]; ram = np.array(hx(SUIT[s][0]))*255*.55*(1-r)+255*r; h,w = lv.shape; p = a[y:y+h,x:x+w]
        p[lv==1,:3] *= .6; m = lv>=2; p[m,:3] = ram[lv[m]-2]
    for s in range(4):
        a = face(sz,s,1); num(a,s,digit(sz,str(s*3+3),26,36,30),int(5*sz/2),int(12*sz/2)); num(a,s,digit(sz,str(s*3+3),11,14,12),int(3*sz/2),int(3*sz/2)); put(a,10+s*100,10)
        a = face(sz,s,0); num(a,s,digit(sz,str(s*3+3),14,16,16),int(1*sz/2),int(3*sz/2)); put(a,10+s*60,150)
        for m in range(4): put(portrait(sz,s,m),10+m*76,240+s*84)
        for m in range(3): put(hiker(sz,s,m),330+m*38,240+s*50)
    for i,kd in enumerate(('joker','skip','back')): put(special(sz,kd,1),420+i*100,10); put(special(sz,kd,0),260+i*60,150)
    put(cloud(sz,0),330,460); put(star(sz,6),330,530)
    im = Image.fromarray(S[:580,:730,:3].astype(np.uint8)); im.resize((1460,1160),0).save('/tmp/fig.png')
