# -*- coding: utf-8 -*-
"""Dikissiz (tekrar eden) doku uretimi icin ortak araclar. Butun gurultuler FFT ile uretilir => kendiliginden periyodik."""
import numpy as np, os
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image

def tohum(s): return np.random.default_rng(s)

def norm(a,lo=0.0,hi=1.0,p=0.5):
    """yuzdelikle 0-1 araligina ceker (uc degerler kirpilir)"""
    x,y=np.percentile(a[::4,::4],[p,100-p]); return np.clip((a-x)/max(y-x,1e-9),0,1)*(hi-lo)+lo

def gurultu(n,olcek,beta=2.2,sx=1.0,sy=1.0,seed=0,m=None):
    """n x m periyodik fraktal gurultu. olcek: en buyuk ozellik (piksel); sx,sy: gerdirme (buyuk = o yonde uzun)"""
    m=m or n; r=tohum(seed)
    fy=np.fft.fftfreq(n)[:,None]*sy; fx=np.fft.rfftfreq(m)[None,:]*sx
    f=np.sqrt(fx*fx+fy*fy); f0=1.0/olcek
    a=np.where(f>0,1.0/(f0*f0+f*f)**(beta/2),0); a[0,0]=0
    w=np.fft.rfft2(r.standard_normal((n,m)).astype(np.float32))
    g=np.fft.irfft2(w*a,s=(n,m)).astype(np.float32); g-=g.mean(); return g/(g.std()+1e-9)

def bant(n,olcek,sx=1,sy=1,seed=0,m=None):
    """tek olcekli (bant gecirgen) gurultu"""
    m=m or n; fy=np.fft.fftfreq(n)[:,None]*sy; fx=np.fft.rfftfreq(m)[None,:]*sx
    f=np.sqrt(fx*fx+fy*fy)*olcek; a=f*np.exp(-f*f*1.2)
    g=np.fft.irfft2(np.fft.rfft2(tohum(seed).standard_normal((n,m)).astype(np.float32))*a,s=(n,m)).astype(np.float32); return g/(g.std()+1e-9)

def bulanik(a,s): return nd.gaussian_filter(a,s,mode='wrap')
def yumusak(a,lo,hi):
    t=np.clip((a-lo)/(hi-lo),0,1); return t*t*(3-2*t)
def kaydir(a,dy,dx,order=1):
    """a dokusunu dy,dx alaniyla buker (periyodik)"""
    n,m=a.shape[:2]; y,x=np.mgrid[0:n,0:m].astype(np.float32)
    if a.ndim==2: return nd.map_coordinates(a,[y+dy,x+dx],order=order,mode='grid-wrap')
    return np.stack([nd.map_coordinates(a[...,k],[y+dy,x+dx],order=order,mode='grid-wrap') for k in range(a.shape[2])],-1)
def ornekle(a,y,x,order=1):
    if a.ndim==2: return nd.map_coordinates(a,[y,x],order=order,mode='grid-wrap')
    return np.stack([nd.map_coordinates(a[...,k],[y,x],order=order,mode='grid-wrap') for k in range(a.shape[2])],-1)

def voronoi(n,k,seed=0,m=None,jit=None,gy=1.0,k_en=3):
    """periyodik voronoi: (d1,d2,kimlik). k nokta. gy: dikey sikistirma"""
    m=m or n; r=tohum(seed); p=r.random((k,2))*[n*gy,m]
    t=cKDTree(p,boxsize=[n*gy+1e-6,m+1e-6]); y,x=np.mgrid[0:n,0:m].astype(np.float32)
    if jit is not None: y=y+jit[0]; x=x+jit[1]
    q=np.stack([(y*gy)%(n*gy),x%m],-1).reshape(-1,2); d,i=t.query(q,k=k_en,workers=1)
    return d[:,0].reshape(n,m).astype(np.float32),d[:,1].reshape(n,m).astype(np.float32),i[:,0].reshape(n,m)

def catlak(n,k,seed,kalin=1.6,kirik=0.55,buk=14):
    """ince catlak maskesi (0-1): voronoi kenarlari bukulur, rastgele parcalari silinir"""
    j=(gurultu(n,n/24,1.8,seed=seed+1)*buk,gurultu(n,n/24,1.8,seed=seed+2)*buk)
    d1,d2,_=voronoi(n,k,seed,jit=j); e=d2-d1
    sil=yumusak(gurultu(n,n/7,2.4,seed=seed+3),kirik-0.25,kirik+0.25)
    return np.clip(1-e/kalin,0,1)*sil

def srgb(c):  # dogrusal -> sRGB
    c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*np.power(c,1/2.4)-0.055)
def dog(c):   # sRGB -> dogrusal
    c=np.clip(c,0,1); return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def renk(h):  # '#rrggbb' -> dogrusal
    h=h.lstrip('#'); return dog(np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32)).astype(np.float32)
def rampa(t,duraklar):
    """t (0-1) -> renk; duraklar: [(konum,'#hex')]"""
    x=[d[0] for d in duraklar]; c=np.array([renk(d[1]) for d in duraklar]); t=np.clip(t,0,1)
    return np.stack([np.interp(t,x,c[:,k]) for k in range(3)],-1).astype(np.float32)
def kar(a,b,t):
    if a.ndim==3 or (hasattr(b,'ndim') and b.ndim in(1,3)): t=t[...,None] if t.ndim==2 else t
    return a*(1-t)+b*t

def normal(h,guc):
    """yukseklik (piksel biriminde) -> OpenGL normal haritasi"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*0.5*guc; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*0.5*guc
    v=np.stack([-gx,gy,np.ones_like(h)],-1); v/=np.linalg.norm(v,axis=-1,keepdims=True); return v
def ao(h,s=(3,9,24),g=0.35):
    a=np.ones_like(h)
    for k in s: a*=np.clip(1-g*np.clip((bulanik(h,k)-h)/(k*0.35),0,1),0,1)
    return a

DOY={'Z_Tahta':0.74,'Z_Balik':0.74,'D_Tugla':0.72,'A_Koyu':0.80,'A_Maun':0.85,'A_Orta':0.80,'Z_Karo':0.80,'D_Siva':0.85,'T_Siva':0.85}   # doygunluk: gercek ev solgundur
KOK=os.environ.get('DOKU','/home/user/dekiru/KaraKonak/Assets/Dokular')
def yaz(ad,renk_dog,h,puruz,metal=None,guc=1.0,oc=None,boyut=None,alfa=None,klasor='Yuzey',kalite=90,nk=85):
    """HDRP dokulari: _R (sRGB renk), _N (OpenGL normal), _M (R metal, G AO, B detay, A puruzsuzluk)"""
    d=os.path.join(KOK,klasor); os.makedirs(d,exist_ok=True); n=h.shape
    if ad in DOY: renk_dog=np.clip(renk_dog,0,1); g_=(renk_dog@np.array([0.2126,0.7152,0.0722],np.float32))[...,None]; renk_dog=g_+(renk_dog-g_)*DOY[ad]
    def boy(im,sz): return im.resize((sz*n[1]//n[0] if n[1]!=n[0] else sz,sz),Image.LANCZOS) if sz and sz!=n[0] else im
    R=Image.fromarray((srgb(renk_dog)*255+0.5).astype(np.uint8))
    if alfa is not None:
        R=np.dstack([np.asarray(R),(np.clip(alfa,0,1)*255+0.5).astype(np.uint8)]); boy(Image.fromarray(R,'RGBA'),boyut).save(f'{d}/{ad}_R.png',optimize=True)
    else: boy(R,boyut).save(f'{d}/{ad}_R.jpg',quality=kalite,subsampling=0)
    N=(normal(h,guc)*0.5+0.5); boy(Image.fromarray((N*255+0.5).astype(np.uint8)),boyut).save(f'{d}/{ad}_N.jpg',quality=nk,subsampling=0)
    oc=ao(h*guc) if oc is None else oc; metal=np.zeros_like(h) if metal is None else metal
    M=np.round(np.dstack([np.clip(metal,0,1),np.clip(oc,0,1),np.full_like(h,0.5),np.clip(1-puruz,0,1)])*42)/42
    b=(boyut or n[0])//2; im=Image.fromarray((M*255+0.5).astype(np.uint8),'RGBA')
    im.resize((b*n[1]//n[0] if n[1]!=n[0] else b,b),Image.BOX).save(f'{d}/{ad}_M.png',optimize=True)
