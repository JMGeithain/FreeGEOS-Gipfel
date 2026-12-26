#!/usr/bin/env python3
"""Programmsymbol von Gipfelglueck: Berg mit Kreuz und zwei Karten.

Erzeugt Gipfelglueck/gpicon.goh (64x40, 48x30, 32x20, 15x15 - 4 Bit mit
Maske), icon/gipfel-64x40.pcx zum Nachbearbeiten im Icon-Editor und
icon/vorschau.png.   Aufruf: python3 tools/make_icon.py
Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
EGA = [(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),(170,170,170),
       (85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),(255,85,255),(255,255,85),(255,255,255)]
S = 8
def small(p,w,h):
    """auf Zielgroesse: haeufigste Farbe je Punkt, 255 = durchsichtig"""
    a = np.array(p).reshape(h,S,w,S).transpose(0,2,1,3).reshape(h,w,S*S); out = np.zeros((h,w),int)
    for y in range(h):
        for x in range(w): v,c = np.unique(a[y,x],return_counts=True); out[y,x] = v[np.argmax(c)]
    return np.where(out == 255,-1,out)
def card(p,cx,cy,w,h,ang,col,digit):
    a,b = np.cos(np.radians(ang)),np.sin(np.radians(ang)); d = ImageDraw.Draw(p)
    def q(pts): return [((cx+x*a-y*b)*S,(cy+x*b+y*a)*S) for x,y in pts]
    def r(g): return q([(-w/2-g,-h/2-g),(w/2+g,-h/2-g),(w/2+g,h/2+g),(-w/2-g,h/2+g)])
    d.polygon(r(1),fill=0); d.polygon(r(0),fill=15); d.polygon(r(-1.4),fill=col)
    for pts in digit: d.polygon(q([(x*w,y*h) for x,y in pts]),fill=15)
ONE = [[(-.10,-.28),(.10,-.28),(.10,.28),(-.10,.28)],[(-.28,-.10),(-.10,-.28),(-.10,-.06)]]
def mountain(d,x0,x1,top,base):
    m = x0+(x1-x0)*.55; k = S; H = base-top
    d.polygon([((x0-1.5)*k,(base+1)*k),(m*k,(top-1.6)*k),((x1+1.5)*k,(base+1)*k)],fill=0)
    d.polygon([(x0*k,base*k),(m*k,top*k),(x1*k,base*k)],fill=7)
    d.polygon([(m*k,top*k),(x1*k,base*k),((m+.12*(x1-x0))*k,base*k)],fill=8)
    f = .36; L = m-(m-x0)*f; R = m+(x1-m)*f; y = top+H*f
    d.polygon([(m*k,top*k),(R*k,y*k),((m+(R-m)*.45)*k,(y-H*.07)*k),(m*k,(y+H*.08)*k),((m-(m-L)*.5)*k,(y-H*.07)*k),(L*k,y*k)],fill=15)
    return m
def icon(w,h):
    p = Image.new('L',(w*S,h*S),255); d = ImageDraw.Draw(p); f = h/40
    if w == 15: mountain(d,.5,14,2.4,13); return small(p,w,h)
    m = mountain(d,4*f,46*f,8*f,38*f)
    d.rectangle([(m-1.6*f)*S,0,(m+1.6*f)*S,8*f*S],fill=0); d.rectangle([(m-4.6*f)*S,1.6*f*S,(m+4.6*f)*S,5.4*f*S],fill=0)
    d.rectangle([(m-.7*f)*S,.9*f*S,(m+.7*f)*S,8*f*S],fill=6); d.rectangle([(m-3.6*f)*S,2.6*f*S,(m+3.6*f)*S,4.3*f*S],fill=6)
    d.polygon([(4*f*S,38*f*S),(10*f*S,30.5*f*S),(20*f*S,33*f*S),(30*f*S,30*f*S),(41.5*f*S,31*f*S),(46*f*S,38*f*S)],fill=2)
    card(p,41*f,25*f,15*f,22*f,-13,12,[]); card(p,51.5*f,26*f,15*f,22*f,10,9,ONE)
    return small(p,w,h)
def raw(p):
    """unkomprimiertes 4-Bit-Bitmap mit Maske, je Zeile Maske und Punkte"""
    out = []; h,w = p.shape
    for r in p:
        out += [int(''.join('1' if v >= 0 else '0' for v in r[x:x+8]).ljust(8,'0'),2) for x in range(0,w,8)]
        v = [max(int(q),0) for q in r]+[0]*(w&1); out += [v[i]<<4|v[i+1] for i in range(0,len(v),2)]
    return out
root = Path(__file__).resolve().parent.parent
out = ['/* Erzeugt von tools/make_icon.py - Gipfelglueck-Symbol */\n\n']; pics = []
for name,size,style,w,h in (('GPLargeIconMoniker','large','icon',64,40),('GPSmallIconMoniker','standard','icon',48,30),
                            ('GPTinyIconMoniker','tiny','icon',32,20),('GPMiniIconMoniker','tiny','tool',15,15)):
    p = icon(w,h); pics.append(p); d = raw(p)
    out.append('@visMoniker %s = {\n    size = %s;\n    style = %s;\n    aspectRatio = normal;\n    color = color4;\n'
               '    cachedSize = %d, %d;\n    gstring {\n\tGSDrawBitmapAtCP(%d),\n\tBitmap(%d, %d, BMC_UNCOMPACTED, (BMF_4BIT | BMT_MASK)),\n'
               '%s,\n\tGSEndString()\n    }\n}\n\n'%(name,size,style,w,h,len(d)+6,w,h,
               ',\n'.join('\t\t'+', '.join('0x%02x'%v for v in d[i:i+16]) for i in range(0,len(d),16))))
(root/'Gipfelglueck/gpicon.goh').write_text(''.join(out),newline='\n')
im = Image.fromarray(np.where(pics[0] < 0,15,pics[0]).astype(np.uint8),'P'); im.putpalette(sum(map(list,EGA),[])+[0]*720)
im.save(root/'icon/gipfel-64x40.pcx')
sheet = Image.new('RGB',(840,176),(170,170,170)); x = 8
for p in pics:
    a = np.array(EGA,np.uint8)[np.maximum(p,0)]; a[p < 0] = 170
    i = Image.fromarray(a).resize((p.shape[1]*4,p.shape[0]*4),0); sheet.paste(i,(x,8)); x += i.width+20
sheet.crop((0,0,x,176)).save(root/'icon/vorschau.png')
