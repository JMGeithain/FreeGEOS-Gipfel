#!/usr/bin/env python3
"""Erzeugt Gipfelglueck/gpdaten.goh (Farben, Bilder in drei Groessen, Weg,
Mischtabellen) und traegt die Ressourcen in gipfel.gp ein.
Aufruf: python3 tools/make_daten.py      (braucht cairocffi, scipy, Pillow
und die Schrift Montserrat)
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree
import figuren as F, berg as B
root = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(16506)

# --------------------------------------------------- feste Farben
def ramp(cols,n):
    c = np.array(cols,float); x = np.linspace(0,len(c)-1,n); i = np.minimum(x.astype(int),len(c)-2); f = (x-i)[:,None]
    return list(c[i]*(1-f)+c[i+1]*f)
WOOD_LV = 12
pal = [(0,0,0)]*8+[(0,0,0),(255,255,255),(204,204,204),(255,255,204)]           # 0..7 Kennungen, dann Tafel
C_DIGIT = len(pal)
for s in range(4):
    d = np.array(F.hx(F.SUIT[s][0]))*255*.55; pal += ramp([d,(255,255,255)],8)
C_GOLD = len(pal); pal += ramp([(150,84,0),(255,196,40),(255,255,214)],8)
C_WOOD = len(pal); pal += ramp([(44,20,8),(128,76,40),(186,126,74)],WOOD_LV)
C_ART = len(pal)

# --------------------------------------------------- Bilder malen
names = []; imgs = {2:[],3:[],4:[]}                                      # (Name, RGBA oder Stufen)
def crop(a,al):
    r = np.nonzero(al.any(1))[0]; c = np.nonzero(al.any(0))[0]; return a[r[0]:r[-1]+1,c[0]:c[-1]+1]
for sz in (2,3,4):
    L = imgs[sz]; names = []
    def add(n,a,lv=False):
        names.append(n)
        if lv is True: a = crop(a,a>0)
        L.append((a,lv))
    for big in (1,0):
        for s in range(4): add('BIG' if big else 'SMALL',F.face(sz,s,big))
        for k in ('joker','skip','back'): add('BIG' if big else 'SMALL',F.special(sz,k,big))
    for n in range(1,13): add('DBIG',F.digit(sz,str(n),25,38,32),True)
    for n in range(1,13): add('DCOR',F.digit(sz,str(n),10.5,20,14),True)
    for n in range(1,13): add('DSMALL',F.digit(sz,str(n),12.5 if n > 9 else 14.5,24,18),True)
    for a in range(4):
        for m in range(4): add('PORT',F.portrait(sz,a,m))
    for a in range(4):
        for m in range(3): add('HIKE',F.hiker(sz,a,m))
    for i in range(4): add('CLOUD',F.cloud(sz,i))
    for r in (6,3.5): add('STAR',F.star(sz,r))
    for k in range(3): add('SLOT',F.slot(sz,k),2)
berge = {}; weg = None
for sz in (2,3,4):
    a,p = B.berg(sz); berge[sz] = a
    if sz == 4: weg = p*8                      # 1/16 einfache Punkte

# --------------------------------------------------- Palette
def solid(L): return np.concatenate([a[a[...,3]>127][:,:3] for a,lv in L if lv is False])
pic = np.concatenate([solid(imgs[4]),solid(imgs[3])]); mnt = np.concatenate([berge[4].reshape(-1,3),berge[3].reshape(-1,3)]).astype(float)
wt = np.array([.55,.77,.40])**.5
def km(x,n):
    x = x[rng.choice(len(x),60000)]*wt; c,_ = kmeans2(x,n,iter=30,minit='++',seed=5); return list(np.clip(c/wt,0,255))
pal += km(pic,104); pal += km(mnt,252-len(pal))
pal = np.clip(np.round(np.array(pal)),0,255).astype(int); N = len(pal); print('Farben',N)
tree = cKDTree(pal[8:]*wt)
def index(rgb): return tree.query(np.asarray(rgb,float).reshape(-1,3)*wt)[1].reshape(np.shape(rgb)[:-1])+8
bay = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
def sprite(a,lv):
    if lv is True: return a
    al = a[...,3]
    if lv == 2:                                         # Praegung: nur Kennungen
        r,g = a[...,0]/255,a[...,1]/255; v = np.where(r>.85,7,np.where(r>.3,1,0)); v = np.where(g>.45,6,v); return np.where(al<100,0,v)
    v = index(a[...,:3]); return np.where(al>127,v,np.where(al>50,2,0))      # Rand: Untergrund dunkler

# --------------------------------------------- Abdunkeln, Aufhellen, Mischen
fak = [.86,.72,.56,.42,.28]; shade = np.zeros((8,256),int)
for g in range(8):
    c = pal*fak[g] if g < 5 else pal+(255-pal)*[.18,.36,.6][g-5]; shade[g,:N] = index(c); shade[g,:8] = 8
    w = np.arange(WOOD_LV); d = ((c[C_WOOD:C_WOOD+WOOD_LV,None]-pal[None,C_WOOD:C_WOOD+WOOD_LV])**2).sum(-1).argmin(1)
    if g in (0,1,5,6): shade[g,C_WOOD:C_WOOD+WOOD_LV] = C_WOOD+d                # Holz bleibt Holz
lut8 = np.zeros((16,256),int); lut4 = np.zeros((16,256),int)
ega = np.array([(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),(170,170,170),(85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),(255,85,255),(255,255,85),(255,255,255)],float)
def lin(c): return (np.asarray(c,float)/255)**2.0
gw = np.array([.30,.59,.11]); pairs = [(a,b,k) for a in range(16) for b in range(a,16) for k in ((0,) if a==b else (4,8,12))]
pm = np.array([lin(ega[a])*(16-k)/16+lin(ega[b])*k/16 for a,b,k in pairs]); pc = np.array([abs(((ega[a]-ega[b])/255*gw).sum())+.25*np.abs((ega[a]-ega[b])/255).sum()/3 for a,b,k in pairs])
def lab(l):                                             # aus linearem RGB
    m = np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]); q = (np.asarray(l)@m.T)/[.9505,1,1.089]; q = np.where(q>.008856,np.cbrt(q),7.787*q+16/116)
    return np.stack([116*q[...,1]-16,500*(q[...,0]-q[...,1]),200*(q[...,1]-q[...,2])],-1)
plab = lab(pm); pu = np.array([a in (5,13) or b in (5,13) for a,b,k in pairs])      # Violett nur fuer Violettes
bf = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]).ravel()
for i in range(N):
    for t in range(16):
        th = (bf[t]+.5)/16; r,g,b = [int(min(5,v/51+1-th if v/51 % 1 else v/51)) for v in pal[i]]; lut8[t][i] = 40+36*r+6*g+b
    t0 = lab(lin(pal[i])); c0 = np.hypot(*t0[1:]); t0[1:] *= 1.45; ch = np.hypot(*t0[1:])
    pcx = np.hypot(plab[:,1],plab[:,2]); cs = (plab[:,1:]@t0[1:])/(ch*pcx+1e-6)      # gleicher Farbton?
    d = np.sqrt(((plab[:,0]-t0[0])*1.0)**2+((pcx-ch)**2)*.12+(np.minimum(pcx,60)*min(1,c0/16)*(1-cs))**2*1.6+(pcx*max(0,1-c0/16))**2*.6)+15*pc+np.where(pu & ~((t0[1]>25)&(t0[2]<-8)),60,0)
    if C_WOOD <= i < C_ART: d += np.array([0 if a in (0,6) and b in (0,6) else 99 for a,b,k in pairs])
    a,b,k = pairs[int(np.argmin(d))]
    for t in range(16): lut4[t][i] = b if bf[t] < k else a
for i,c in enumerate((0,15,7,15)): lut4[:,8+i] = c
for s in range(4):                                      # Ziffern ohne Raster
    for q in range(8): lut4[:,C_DIGIT+s*8+q] = 0 if q < 4 else 15

# --------------------------------------------------- Holz 256 x 64
W,H = 256,64; y,x = np.mgrid[0:H,0:W]
def noise(fx,fy,seed):
    r = np.random.default_rng(seed); out = np.zeros((H,W))
    for _ in range(14): out += np.cos(2*np.pi*(r.integers(-fx,fx+1)*x/W+r.integers(-fy,fy+1)*y/H)+r.uniform(0,6.3))
    return out/14**.5
warp = noise(3,2,1)*2.2+noise(6,3,2)*.8; rings = np.sin(2*np.pi*(y/H*5)+warp*1.6)
fine = rng.normal(size=(H,W)); k = np.ones(23)/23**.5; fine = np.real(np.fft.ifft(np.fft.fft(fine,axis=1)*np.fft.fft(k,W)[None,:],axis=1))
wood = np.clip(np.round(6.4+rings*.8+fine*.55+noise(2,1,3)*.5+rng.uniform(-.3,.3,(H,W))),3,10); wood[0] = 1; wood[1] = 9
wood = wood.astype(int)

# --------------------------------------------------- Ausgabe
def hexes(v,per=24): v = list(map(int,v)); return ',\n'.join('    '+','.join('0x%02x'%q for q in v[i:i+per]) for i in range(0,len(v),per))
o = ['''/***********************************************************************
 *
 *  PROJEKT:   Gipfelglueck 1.0 fuer FreeGEOS
 *  DATEI:     gpdaten.goh  -  Farben, Bilder, Weg auf den Berg
 *
 *  Erzeugt von tools/make_daten.py - nicht von Hand aendern.
 *
 ***********************************************************************/

/* Eigene Palette. Die Nummern 0 .. 7 sind keine Farben: Sie bedeuten in den
 * Bildern "durchsichtig" (0) und "Untergrund dunkler" (1 .. 5) oder "heller". */
#define PAL_NUM     %d
#define C_INK       8           /* Schwarz, Weiss, Grau der Tafel, Papier */
#define C_SNOW      9
#define C_GREY      10
#define C_PAPER     11
#define C_DIGIT     %d          /* Ziffern: je Farbe 8 Stufen, dunkel .. weiss */
#define C_GOLD      %d          /* Markierungen, 8 Stufen */
#define C_WOOD      %d          /* Tisch, %d Stufen */

/* Nummern der Bilder; es gibt jedes in drei Groessen */
''' % (N,C_DIGIT,C_GOLD,C_WOOD,WOOD_LV)]
note = dict(BIG='grosse Karte: Farbe 0 .. 3, Sonne, Wolke, Rueckseite',SMALL='... kleine',DBIG='Ziffern 1 .. 12: gross (Stufen, siehe DrawDigit)',DCOR='... Ecke der grossen Karte',DSMALL='... kleine Karte',PORT='Gesichter: je Tier normal, blinzelt, froh, traurig',HIKE='Wanderer: je Tier zwei Schritte und Jubel',CLOUD='Regenwolke, 4 Bilder',STAR='Funkeln, gross und klein',SLOT='leerer Platz: gleiche, Folge, Farbe')
seen = set()
for i,n in enumerate(names):
    if n not in seen: seen.add(n); o.append('#define SP_%-9s%-4d        /* %s */\n'%(n,i,note[n]))
o.append('#define NUM_SPRITES %d\n\n#define BERG_W      %d         /* der Berg, einfache Groesse */\n#define BERG_H      %d\n#define WAY_NUM     61          /* Wegpunkte: 6 je Etappe */\n\n'%(len(names),B.W1,B.H1))
res = []; cur = None; LIM = 15000
def start(n):
    global cur; end(); cur = [n,0]; res.append(n); o.append('@start %s, data;\n'%n)
def end():
    global cur
    if cur: o.append('@end %s;\n\n'%cur[0])
    cur = None
start('DataArt')
for n,k,v in (('ArtPal','Rot, Gruen, Blau je Farbe',pal.ravel()),('ArtWood','Holz 256 x 64, 4 Bit: Helligkeit',(wood.ravel()[0::2]<<4|wood.ravel()[1::2])),('ArtShade','je 256 Farben: fuenfmal dunkler, dreimal heller',shade.ravel())): o.append('/* %s */\n@chunk byte %s[] = {\n%s\n};\n'%(k,n,hexes(v)))
start('DataMix')
for n,k,v in (('ArtMix8','Farbe je Rasterpunkt (4 x 4) bei 256 Farben',lut8.ravel()),('ArtMix4','... und bei 16 Farben',lut4.ravel())): o.append('/* %s */\n@chunk byte %s[] = {\n%s\n};\n'%(k,n,hexes(v)))
tab = []; total = 0
for sz in (2,3,4):
    q = 0; start('Spr%d%02d'%(sz,q)); row = []
    for i,(a,lv) in enumerate(imgs[sz]):
        v = sprite(a,lv); h,w = v.shape
        if cur[1] and cur[1]+h*w > LIM: q += 1; start('Spr%d%02d'%(sz,q))
        o.append('@chunk byte S%d_%d[] = {\n%s\n};\n'%(sz,i,hexes(v.ravel()))); cur[1] += h*w; total += h*w; row.append((w,h))
    tab.append(row)
strips = []
for sz in (2,3,4):
    a = berge[sz].astype(float); h,w = a.shape[:2]; yy,xx = np.mgrid[0:h,0:w]
    v = index(np.clip(a+bay[yy&3,xx&3][...,None]*7,0,255)); step = LIM//w; strips.append((step,(h+step-1)//step)); berge[sz] = v
    for j in range(0,h,step): start('Berg%d%d'%(sz,j//step)); o.append('@chunk byte B%d_%d[] = {\n%s\n};\n'%(sz,j//step,hexes(v[j:j+step].ravel()))); total += w*min(step,h-j)
end()
o.append('/* Zu jedem Bild: Daten, Breite, Hoehe */\ntypedef struct {\n    optr    data;\n    word    w, h;\n} Sprite;\n')
o.append('static const Sprite sprTab[3][NUM_SPRITES] = {\n'+',\n'.join('  {\n'+',\n'.join('    { @S%d_%d, %d, %d }'%(j+2,i,w,h) for i,(w,h) in enumerate(r))+'\n  }' for j,r in enumerate(tab))+'\n};\n\n')
mx = max(n for _,n in strips)
o.append('/* Der Berg in Streifen von bergRows Zeilen */\n#define BERG_PARTS  %d\nstatic const word bergRows[3] = { %s };\nstatic const optr bergTab[3][BERG_PARTS] = {\n'%(mx,', '.join(str(s) for s,_ in strips))+',\n'.join('    { '+', '.join('@B%d_%d'%(j+2,i) if i < n else 'NullOptr' for i in range(mx))+' }' for j,(s,n) in enumerate(strips))+'\n};\n\n')
o.append('/* Der Weg vom Tal zum Gipfel, 1/16 einfache Punkte */\nstatic const sword wayX[WAY_NUM] = {\n    '+', '.join(str(int(round(v))) for v in weg[:,0])+'\n};\nstatic const sword wayY[WAY_NUM] = {\n    '+', '.join(str(int(round(v))) for v in weg[:,1])+'\n};\n')
(root/'Gipfelglueck/gpdaten.goh').write_text(''.join(o),newline='\n')
gp = root/'Gipfelglueck/gipfel.gp'
if gp.exists():
    t = gp.read_text(); a,b = t.index('# >>> Bilder\n')+13,t.index('# <<< Bilder'); gp.write_text(t[:a]+''.join('resource %-12s lmem read-only shared\n'%n for n in res)+t[b:],newline='\n')
print('Bilder',len(names),'Bytes',total,'Ressourcen',len(res))

# --------------------------------------------------- Bild zum Ansehen
S = np.full((700,1100),C_WOOD); S[:,:] = C_WOOD+np.tile(wood,(11,5))[:700,:1100]
def put(i,x,y,s=None,j=2):
    a,lv = imgs[j+2][i]; v = sprite(a,lv); h,w = v.shape; p = S[y:y+h,x:x+w]
    if lv is True: x -= w//2; y -= h//2; p = S[y:y+h,x:x+w]; p[v>1] = (C_DIGIT+s*8+v-2)[v>1]; p[v==1] = shade[2][p[v==1]]; return
    m = (v>0)&(v<8); p[m] = shade[v[m]-1,p[m]]; m = v>=8; p[m] = v[m]
ix = {n:names.index(n) for n in names}
for s in range(4):
    x = 380+s*100; put(ix['BIG']+s,x,10); put(ix['DBIG']+s*3+2,x+46,60,s); put(ix['DCOR']+s*3+2,x+18,20,s)
    put(ix['SMALL']+s,x,160); put(ix['DSMALL']+s*3+2,x+20,180,s)
    for m in range(4): put(ix['PORT']+s*4+m,380+m*80,260+s*84)
    for m in range(3): put(ix['HIKE']+s*3+m,710+m*40,260+s*50)
for i in range(3): put(ix['BIG']+4+i,790+i*100,10); put(ix['SMALL']+4+i,790+i*70,160); put(ix['SLOT']+i,870+i*64,260)
for i in range(4): put(ix['CLOUD']+i,800+i*72,360)
put(ix['STAR'],860,440); put(ix['STAR']+1,890,440)
h,w = berge[4].shape; S[10:10+h,10:10+w] = berge[4]; h,w = berge[3].shape; S[400:400+h,10:10+w] = berge[3]
out = pal[S].astype(np.uint8); Image.fromarray(out).save(root/'bilder/figuren.png')
yy,xx = np.mgrid[0:700,0:1100]; e = ega[lut4[(yy&3)*4+(xx&3),S]].astype(np.uint8); Image.fromarray(e).save('/tmp/ega.png')
