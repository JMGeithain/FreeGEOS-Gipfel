"""Malt den Berg fuer Gipfelglueck: ein gerechnetes Hoehenfeld mit
Serpentinenweg, Wald, Fels, Schnee und Gipfelkreuz.
berg(sz) liefert (Bild RGB uint8, Wegpunkte in Bildpunkten, 61 Stueck).
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
import numpy as np, cairocffi as cairo
from scipy.ndimage import gaussian_filter, map_coordinates

W1, H1 = 176, 188                   # einfache Groesse
SS = 4                              # Ueberabtastung
rng = np.random.default_rng(16506)

def noise(n, octs, seed, pers=.5, base=3):
    r = np.random.default_rng(seed); out = np.zeros((n,n)); a = 1.; f = base
    for _ in range(octs):
        g = r.normal(size=(f+3,f+3)); u = np.linspace(0,f,n)
        yy,xx = np.meshgrid(u,u,indexing='ij')
        out += a*map_coordinates(g,[yy+1,xx+1],order=3); a *= pers; f *= 2
    return out

# --- Hoehenfeld: x -1.1 .. 1.1, d = Tiefe 0 .. 1.5 (vorn .. hinten)
N = 1100
X = np.linspace(-1.1,1.1,N)[None,:]; D = np.linspace(0,1.5,N)[:,None]
PX, PD = .08, 1.12                  # Gipfel
def terrain():
    r = np.hypot((X-PX)*1.12,(D-PD)*1.0)
    cone = np.clip(1-r/1.13,0,None)
    h = 1.17*cone**1.30
    ridge = 1-np.abs(noise(N,5,5,.5,3)); ridge2 = 1-np.abs(noise(N,5,9,.55,5))
    h += (ridge*.085+ridge2*.045)*np.clip(cone*1.9,0,1)*np.clip(1.25-cone,0.12,1)
    # Schulter rechts, kleiner Nebengipfel links
    h += .30*np.exp(-(((X-.80)/.26)**2+((D-1.18)/.26)**2))+.24*np.exp(-(((X+.70)/.24)**2+((D-1.12)/.24)**2))
    h += noise(N,3,3,.5,2)*.012
    return h
HF = terrain()
E = np.radians(27); CE,SE = np.cos(E),np.sin(E)

def path3():
    """Weg in Karte: 10 Etappen in Kehren; Mitte zieht sich zum Gipfel zu"""
    # Kehrpunkte (x, d) - von Hand gesetzt
    P = [(-.62,.055),(.10,.075),(.66,.17),(.05,.27),(-.52,.35),(-.02,.45),(.50,.53),(.08,.63),(-.28,.71),(.10,.80),(.33,.885),(.12,.965),(-.06,1.02),(PX,1.115)]
    P = np.array(P); t = np.arange(len(P))
    def cr(q):
        i = min(int(q),len(P)-2); f = q-i
        g = lambda k: P[min(max(k,0),len(P)-1)]
        a,b,c,d = g(i-1),g(i),g(i+1),g(i+2)
        return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3)
    pts = np.array([cr(q) for q in np.linspace(0,len(P)-1,1500)])
    return pts
def hat(x,d):
    return map_coordinates(HF,[np.atleast_1d(d/1.5*(N-1)),np.atleast_1d((x+1.1)/2.2*(N-1))],order=1)

def colors():
    """Farbe der Landschaft je Kartenpunkt, dazu Beleuchtung"""
    sx = 2.2/(N-1); sd = 1.5/(N-1)
    gd,gx = np.gradient(gaussian_filter(HF,1.2),sd,sx)
    n = np.stack([-gx,-gd,np.ones_like(HF)],-1); n /= np.linalg.norm(n,axis=-1)[...,None]
    L = np.array([-.62,-.42,.66]); L /= np.linalg.norm(L)
    lam = np.clip((n*L).sum(-1),0,1); slope = np.hypot(gx,gd)
    v = noise(N,6,21,.6,6); v /= v.std(); fine = noise(N,4,33,.7,60); fine /= fine.std()
    h = HF
    c = np.zeros((N,N,3))
    mead = np.array([128,178,66.]); mead2 = np.array([90,148,56.]); rock = np.array([164,150,138.]); rock2 = np.array([118,106,104.]); snow = np.array([252,253,255.])
    m = np.clip(.5+v*.28,0,1)[...,None]; c[:] = mead*m+mead2*(1-m)
    a = np.clip((h+v*.035+slope*.05-.47)/.09,0,1)[...,None]        # Fels
    rk = rock*m+rock2*(1-m); rk = rk+fine[...,None]*7
    c = c*(1-a)+rk*a
    s = np.clip((h+v*.03-slope*.07-.72)/.035,0,1)[...,None]        # Schnee
    c = c*(1-s)+snow*s
    amb = np.array([.50,.56,.70]); sun = np.array([.86,.80,.66])
    light = amb+sun*lam[...,None]**1.05
    return c, light

def berg(sz):
    f = sz/2; w,h = int(W1*f), int(H1*f); W,H = w*SS,h*SS
    c,light = colors()
    path = path3(); hp = hat(path[:,0],path[:,1])
    # Weg in die Karte malen
    pw = .0195
    dist = np.full((N,N),9.); ix = (path[:,0]+1.1)/2.2*(N-1); iy = path[:,1]/1.5*(N-1); R = 26
    for x,y in zip(ix,iy):
        x0,y0 = int(x)-R,int(y)-R; ys = slice(max(y0,0),min(y0+2*R,N)); xs = slice(max(x0,0),min(x0+2*R,N))
        yy,xx = np.mgrid[ys,xs]; d = np.hypot((xx-x)*2.2/(N-1),(yy-y)*1.5/(N-1)*1.25)*(1+.75*y/(N-1)*1.5); dist[ys,xs] = np.minimum(dist[ys,xs],d)
    a = np.clip((pw-dist)/.006,0,1)[...,None]; e = np.clip((pw*1.45-dist)/.006,0,1)[...,None]
    c = c*(1-e)+np.array([112,78,44.])*e; c = c*(1-a)+np.array([240,214,160.])*a
    img = np.clip(c*light,0,255)
    # Bild: x -> Spalte, Tiefe und Hoehe -> Zeile
    ux = (np.arange(W)+.5)/W*1.78-.89
    out = np.zeros((H,W,3)); yb = 0
    scale = H/1.86; off = H*1.0
    # Himmel
    t = np.linspace(0,1,H)[:,None,None]
    sky = np.array([66,142,220.])*(1-np.clip(t/.62,0,1))+np.array([214,236,250.])*np.clip(t/.62,0,1)
    out[:] = sky
    yy,xx = np.mgrid[0:H,0:W]; q = np.hypot(xx-W*.84,yy-H*.13)/H
    g = np.clip(1-q/.30,0,1)[...,None]**2; out += g*(np.array([255,244,190.])-out)*.8
    disc = np.clip((.052-q)*H*.5,0,1)[...,None]; out = out*(1-disc)+np.array([255,236,120.])*disc
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); k = cairo.Context(s); k.scale(W/176,H/188)
    def cloud(x,y,r,al):
        for col,dy in (((.80,.87,.95,al),1.4),((1,1,1,al),0)):
            k.set_source_rgba(*col)
            for dx,ey,q in ((-1.5,.1,.62),(-.6,-.35,.85),(.45,-.25,1.),(1.45,.12,.6)):
                k.arc(x+dx*r,y+ey*r+dy,q*r,0,7); k.fill()
            k.rectangle(x-1.6*r,y+dy,3.2*r,r*.72); k.fill()
    cloud(26,30,7,1); cloud(140,52,5.5,.95); cloud(58,14,4,.9)
    for y0,amp,col,seed in ((104,15,(.62,.74,.88),4),(116,12,(.50,.66,.80),7)):   # ferne Kaemme
        r = np.random.default_rng(seed); k.move_to(0,188); x = 0
        while x <= 180: k.line_to(x,y0-abs(r.normal())*amp); x += 5+r.random()*7
        k.line_to(180,188); k.close_path(); k.set_source_rgb(*col); k.fill()
    def lay(out):
        a = np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4).astype(float); al = a[...,3:]/255
        return out*(1-al)+a[...,2::-1]
    out = lay(out)
    # Hoehenfeld von hinten nach vorn
    cols = (ux+1.1)/2.2*(N-1); xi = cols.astype(int)
    for j in range(N-1,-1,-1):
        d = j/(N-1)*1.5; ys = off-(d*SE*1.0+HF[j,xi]*CE)*scale
        yi = ys.astype(int)
        rgb = img[j,xi]
        fog = np.clip((d-1.15)/.35,0,1)*.45
        rgb = rgb*(1-fog)+np.array([190,212,236.])*fog
        for o in range(4):
            y = np.clip(yi+o,0,H-1); out[y,np.arange(W)] = rgb
    # vor dem Hoehenfeld bis zum unteren Rand Wiese
    def proj(x,d): return ((x+.89)/1.78*176, (off-(d*SE+hat(x,d)*CE)*scale)/H*188)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); k = cairo.Context(s); k.scale(W/176,H/188)
    # Baeume, hinten zuerst
    r = np.random.default_rng(77); trees = []
    for _ in range(2600):
        x = r.uniform(-.92,.92); d = r.uniform(.02,1.0); hh = float(hat(np.array([x]),np.array([d]))[0])
        if hh > .50+r.normal()*.04 or hh < .04 and abs(x)<.5: continue
        near = np.hypot(path[:,0]-x,(path[:,1]-d)*1.2)
        up = np.where(path[:,1]>d,near,9)       # Baum darf den Weg dahinter nicht verdecken
        if near.min() < .05 or np.hypot(path[:,0]-x,(path[:,1]-d-.05)*1.1).min() < .055: continue
        dens = np.sin(x*7+2)*np.cos(d*9+x*3)
        if dens < -.05+r.normal()*.12: continue
        trees.append((d,x))
    trees.sort(reverse=True)
    for d,x in trees:
        X0,Y0 = proj(np.array([x]),np.array([d])); X0,Y0 = float(X0[0]),float(Y0[0])
        th = (8.2-4.0*d)*r.uniform(.8,1.2); tw = th*.40
        k.set_source_rgba(.02,.10,.06,.35); k.save(); k.translate(X0+tw*.35,Y0); k.scale(tw*.9,tw*.28); k.arc(0,0,1,0,7); k.restore(); k.fill()
        g = r.uniform(-.04,.05)
        for i in range(3):
            y1 = Y0-th*(.02+.27*i); ww = tw*(1-.24*i)*.95
            for side,col in ((-1,(.20+g,.50+g,.22)),(1,(.07+g,.30+g,.17))):
                k.move_to(X0,y1-th*.46); k.line_to(X0+side*ww,y1); k.line_to(X0,y1-(-.05)*th); k.close_path(); k.set_source_rgb(*col); k.fill()
    # Wegpunkte: 10 Etappen gleich lang im Bild
    sx,sy = proj(path[:,0],path[:,1]); L = np.r_[0,np.cumsum(np.hypot(np.diff(sx),np.diff(sy)*1.5))]
    q = np.linspace(0,L[-1],61); wx,wy = np.interp(q,L,sx),np.interp(q,L,sy)
    # Huette am Start
    hx,hy = wx[0]-7.5,wy[0]-2.5
    k.set_source_rgba(0,.1,0,.3); k.rectangle(hx-7,hy-1,16,3.4); k.fill()
    k.rectangle(hx-6,hy-8,12,9); k.set_source_rgb(.56,.34,.18); k.fill()
    k.set_line_width(.35); k.set_source_rgb(.40,.23,.11)
    for i in range(1,5): k.move_to(hx-6,hy-8+i*1.8); k.line_to(hx+6,hy-8+i*1.8); k.stroke()
    k.rectangle(hx-1.6,hy-4.8,3.2,5.8); k.set_source_rgb(.28,.15,.07); k.fill()
    for o in (-4.6,2.4):
        k.rectangle(hx+o,hy-5.4,2.3,2.4); k.set_source_rgb(1,.90,.50); k.fill()
        k.rectangle(hx+o-.3,hy-2.9,2.9,.9); k.set_source_rgb(.85,.16,.22); k.fill()
    k.move_to(hx-8.4,hy-6.8); k.line_to(hx,hy-14); k.line_to(hx+8.4,hy-6.8); k.close_path(); k.set_source_rgb(.72,.20,.14); k.fill()
    k.move_to(hx,hy-14); k.line_to(hx+8.4,hy-6.8); k.line_to(hx+5.2,hy-6.8); k.close_path(); k.set_source_rgb(.52,.12,.10); k.fill()
    # Etappenfaehnchen 1 .. 9 (neben dem Weg), Gipfelkreuz bei 10
    for i in range(1,10):
        x,y = wx[i*6]+3.2,wy[i*6]-1.0
        k.set_source_rgba(0,0,0,.28); k.save(); k.translate(x+.6,y+.2); k.scale(1.9,.7); k.arc(0,0,1,0,7); k.restore(); k.fill()
        k.set_source_rgb(.36,.20,.09); k.rectangle(x-.45,y-8,.9,8); k.fill()
        k.move_to(x+.45,y-8.2); k.line_to(x+6.2,y-6.3); k.line_to(x+.45,y-4.3); k.close_path(); k.set_source_rgb(.88,.13,.15); k.fill()
        k.move_to(x+.45,y-8.2); k.line_to(x+6.2,y-6.3); k.line_to(x+.45,y-7.0); k.close_path(); k.set_source_rgb(1,.42,.36); k.fill()
    x,y = wx[60]+5.5,wy[60]+.5
    k.set_source_rgb(.34,.18,.07); k.rectangle(x-.9,y-17,1.8,17); k.fill(); k.rectangle(x-4.6,y-13.6,9.2,1.7); k.fill()
    k.set_source_rgb(.66,.42,.20); k.rectangle(x-.9,y-17,.7,17); k.fill(); k.rectangle(x-4.6,y-13.6,9.2,.6); k.fill()
    out = lay(out)
    out = out.reshape(h,SS,w,SS,3).mean((1,3))
    return np.clip(out,0,255).astype(np.uint8), np.stack([wx*f,wy*f],1)

if __name__ == '__main__':
    from PIL import Image
    a,p = berg(4); Image.fromarray(a).resize((704,752),0).save('/tmp/berg.png'); print(p[::6])
