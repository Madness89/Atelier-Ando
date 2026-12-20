"""Génère le logo et les icônes de l'app (logo retenu par Mad le 20/12/2026 : A « Fente »). Prérequis : pip install numpy opencv-python-headless.
Usage : python3 _dev/logo.py  (écrit src/brand/*.png et _dev/captures/logos.jpg)"""
import numpy as np, cv2
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
N=1024
rng=np.random.default_rng(7)
def grain(img, amt=6):
    g=rng.normal(0,amt,(N,N,1)); return np.clip(img+g,0,255)
def concrete(top,bot):
    y=np.linspace(0,1,N)[:,None,None]; base=np.array(top)*(1-y)+np.array(bot)*y
    img=np.repeat(base,N,axis=1).astype(np.float32)
    n=cv2.GaussianBlur(rng.normal(0,1,(N,N)).astype(np.float32),(0,0),18); n=n/np.abs(n).max()
    img+= (n[...,None]*7)
    return img
def soft_mask(poly, blur):
    m=np.zeros((N,N),np.float32); cv2.fillPoly(m,[np.array(poly,np.int32)],1.0,lineType=cv2.LINE_AA)
    return cv2.GaussianBlur(m,(0,0),blur) if blur else m
def add_light(img, m, col, k=1.0):
    col=np.array(col,np.float32)[None,None,:]
    return img*(1-m[...,None]*k)+col*m[...,None]*k
def screen(img, m, col, k):
    col=np.array(col,np.float32)/255
    a=img/255; out=1-(1-a)*(1-col*m[...,None]*k); return out*255
# BGR colors
INK=(221,229,233); WARM=(110,170,236); WARM2=(150,200,245)
# A — Fente
def fente():
    img=concrete((52,38,30),(30,22,18))
    w,h=50,600; x0=N//2-w//2; y0=(N-h)//2-60
    beam=soft_mask([(x0-10,y0+h),(x0+w+10,y0+h),(x0+w+120,N),(x0-120,N)],60); img=screen(img,beam,(60,110,200),0.22)
    slit=[(x0,y0),(x0+w,y0),(x0+w,y0+h),(x0,y0+h)]
    halo=soft_mask(slit,90); img=screen(img,halo,(60,120,225),0.7)
    halo2=soft_mask(slit,22); img=screen(img,halo2,WARM2,0.6)
    core=soft_mask(slit,3); img=add_light(img,core,(196,226,248),1.0)
    line=soft_mask([(N//2-6,y0+8),(N//2+6,y0+8),(N//2+6,y0+h-8),(N//2-6,y0+h-8)],4); img=add_light(img,line,(236,244,250),0.8)
    # reflet au sol, très doux
    refl=soft_mask([(x0,y0+h+60),(x0+w,y0+h+60),(x0+w+30,y0+h+200),(x0-30,y0+h+200)],26); img=screen(img,refl,WARM,0.3)
    return grain(img,5)
# B — Calques
def calques():
    img=concrete((40,30,24),(28,20,16))
    blue=(112,66,38); ochre=(66,128,196)
    m1=soft_mask([(170,190),(690,190),(690,640),(170,640)],14); img=add_light(img,m1,blue,0.9)
    m2=soft_mask([(340,400),(860,400),(860,840),(340,840)],14)
    img=screen(img,m2,ochre,0.85)
    return grain(img,5)
# C — Pli de lumière
def pli():
    img=concrete((54,40,32),(40,30,24)); hz=640
    floor=np.zeros((N,N),np.float32); floor[hz:]=1; floor=cv2.GaussianBlur(floor,(0,0),2)
    img=img*(1-floor[...,None]*0.45)
    wall=[(488,170),(536,170),(520,hz),(472,hz)]
    flo=[(472,hz),(520,hz),(800,900),(560,900)]
    img=screen(img,soft_mask(wall,70),(60,120,225),0.55); img=screen(img,soft_mask(wall,6),WARM2,0.9)
    img=screen(img,soft_mask(flo,50),(60,120,225),0.35); img=screen(img,soft_mask(flo,18),WARM,0.6)
    return grain(img,5)
icons={'A_fente':fente(),'B_calques':calques(),'C_pli':pli()}
# planche : grands, petits, écran d'accueil (masque arrondi)
def rounded(img,s,r):
    im=cv2.resize(img.astype(np.uint8),(s,s),interpolation=cv2.INTER_AREA)
    m=np.zeros((s,s),np.uint8); cv2.rectangle(m,(r,0),(s-r,s),255,-1); cv2.rectangle(m,(0,r),(s,s-r),255,-1)
    for c in [(r,r),(s-r,r),(r,s-r),(s-r,s-r)]: cv2.circle(m,c,r,255,-1,cv2.LINE_AA)
    bg=np.full((s,s,3),(40,38,36),np.uint8); a=m[...,None]/255
    return (im*a+bg*(1-a)).astype(np.uint8)
W=1200; H=760; sheet=np.full((H,W,3),(28,27,26),np.uint8)
names=['A · Fente','B · Calques','C · Pli de lumiere']
for i,(k,v) in enumerate(icons.items()):
    x=60+i*380; sheet[60:400,x:x+340]=rounded(v,340,70)
    sheet[440:536,x+20:x+116]=rounded(v,96,22)
    sheet[440:488,x+140:x+188]=rounded(v,48,11)
    sheet[440:472,x+210:x+242]=rounded(v,32,7)
    cv2.putText(sheet,names[i],(x,600),cv2.FONT_HERSHEY_SIMPLEX,1.0,(220,225,230),2,cv2.LINE_AA)
(ROOT/'_dev'/'captures').mkdir(exist_ok=True); cv2.imwrite(str(ROOT/'_dev'/'captures'/'logos.jpg'),sheet,[cv2.IMWRITE_JPEG_QUALITY,90])

# ---- export des icônes de l'app : logo retenu = A « Fente » ----
CHOSEN = fente
import os
out=str(ROOT/'src'/'brand'); os.makedirs(out,exist_ok=True)
def chosen_scaled(sc):
    global soft_mask
    base=soft_mask
    def sm(poly,blur): return base([(N/2+(x-N/2)*sc, N/2+(y-N/2)*sc) for x,y in poly], blur*sc if blur else blur)
    soft_mask=sm
    try: return CHOSEN()
    finally: soft_mask=base
full=CHOSEN().astype(np.uint8); mask=chosen_scaled(0.78).astype(np.uint8)
for name,img,s in [('icon-512.png',full,512),('icon-192.png',full,192),('icon-maskable-512.png',mask,512),('apple-touch-icon.png',full,180),('favicon-48.png',full,48)]:
    cv2.imwrite(os.path.join(out,name), cv2.resize(img,(s,s),interpolation=cv2.INTER_AREA), [cv2.IMWRITE_PNG_COMPRESSION, 9])
print(sorted(os.listdir(out)))
