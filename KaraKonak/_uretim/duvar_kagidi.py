# -*- coding: utf-8 -*-
"""Cooper Hewitt (Smithsonian, CC0) arsivindeki 19. yuzyil duvar kagidi taramalarini dikissiz, yillanmis duvar dokusuna cevirir.
Kullanim: python duvar_kagidi.py TARAMA_KLASORU [ad ...]"""
import sys,os
from doku_ortak import *
Image.MAX_IMAGE_PIXELS=None
#  ad: (tarama no, seridin gercek eni cm, koyuluk, doygunluk, yaslanma, renk carpani)
KAGIT={
 'K_Antre':('1979-91-921',50,0.80,0.75,0.8,None),'K_Salon':('1979-91-586-a_b',48,0.62,0.72,0.7,None),'K_Kutuphane':('1979-91-603-a_b',48,0.95,0.8,0.6,None),
 'K_AltKoridor':('1979-91-601-a_b',48,0.85,0.75,0.9,None),'K_UstKoridor':('1974-20-5',50,0.75,0.75,1.0,None),'K_Yemek':('1953-134-3',52,0.62,0.7,0.6,None),
 'K_Ebeveyn':('1979-91-1268',50,0.68,0.6,0.8,None),'K_Giyinme':('1979-91-896',48,0.72,0.75,0.8,None),'K_Cocuk':('1979-91-1235',50,0.60,0.75,1.0,None),
 'K_Bebek':('1969-144-1',50,0.72,0.75,1.0,None),'K_Misafir':('1979-91-919',50,0.62,0.65,0.9,None),'K_Dikis':('1979-91-902',50,0.66,0.7,1.0,None),
 'K_Nine':('1955-84-2',48,0.95,0.85,0.8,None),'K_Hizmetli':('1979-91-1322',50,0.55,0.65,1.0,None)}

def kirp(a):
    """tarama zeminini (beyaz/siyah fon) atar, kagidin duz dikdortgenini birakir"""
    g=a.mean(-1); s=a.max(-1)-a.min(-1); h,w=g.shape; fon=((g>0.90)&(s<0.07))|(g<0.045)
    if fon[2:6].mean()>0.5 or fon[:,2:6].mean()>0.5 or fon[:,-6:-2].mean()>0.5 or fon[-6:-2].mean()>0.5:
        k=nd.binary_opening(nd.binary_closing(~fon,iterations=6),iterations=6); r=np.where(k.mean(1)>0.6*k.mean(1).max())[0]; c=np.where(k.mean(0)>0.6*k.mean(0).max())[0]; a=a[r[0]:r[-1]+1,c[0]:c[-1]+1]
    h,w=a.shape[:2]; p=max(3,int(0.012*w)); return a[p:h-p,p:w-p]

def duzle(a):
    """fotograf isigini esitler"""
    l=a@np.array([0.3,0.59,0.11],np.float32); s=max(l.shape)/7; b=nd.gaussian_filter(l,s,mode='reflect'); t=np.clip(b.mean()/np.maximum(b,0.02),0.5,2.0); return np.clip(a*t[...,None],0,1.2)

def periyot(l,eksen,alt,ust):
    """oz-ilinti ile desen tekrarini bulur (piksel)"""
    x=l-nd.gaussian_filter(l,max(l.shape)/12); n=x.shape[eksen]; F=np.fft.rfft(x,n=2*n,axis=eksen); ac=np.fft.irfft(np.abs(F)**2,axis=eksen).sum(1-eksen)[:n]; ac/=np.arange(n,0,-1)
    ac/=ac[0]; a,b=int(alt),int(min(ust,n*0.80)); t=ac[a:b]
    if len(t)<5: return None,0
    tepe=[i for i in range(2,len(t)-2) if t[i]==t[i-2:i+3].max()]
    if not tepe: return None,0
    en=max(t[i] for i in tepe); ilk=[i for i in tepe if t[i]>=0.93*en][0]; return a+ilk,float(t[ilk])

def dikis(a,P,eksen,pay):
    """P boyunda dikissiz kesit: son 'pay' kadari bastakiyle en az hatali yoldan birlestirilir"""
    if eksen==0: return np.swapaxes(dikis(np.swapaxes(a,0,1),P,1,pay),0,1)
    n=a.shape[1]; pay=min(pay,n-P)
    if pay<4: return a[:,:P]
    o=a[:,:P].copy(); A=a[:,P:P+pay]; B=a[:,:pay]; e=((A-B)**2).sum(-1); C=e.copy()
    for i in range(1,len(C)): m=np.minimum(C[i-1],np.minimum(np.r_[1e9,C[i-1][:-1]],np.r_[C[i-1][1:],1e9])); C[i]+=m
    j=int(C[-1].argmin()); yol=np.zeros(len(C),int); yol[-1]=j
    for i in range(len(C)-2,-1,-1): lo=max(0,j-1); j=lo+int(C[i][lo:j+2].argmin()); yol[i]=j
    x=np.arange(pay)[None,:]; t=np.clip((x-yol[:,None])/6+0.5,0,1)[...,None]; o[:,:pay]=A*(1-t)+B*t; return o

def isle(D,ad):
    no,en,koy,doy,yas,carp=KAGIT[ad]; im=Image.open(f'{D}/chndm_{no}.jpg').convert('RGB'); k=1100/im.width
    if k<1: im=im.resize((1100,int(im.height*k)),Image.LANCZOS)
    a=duzle(kirp(np.asarray(im,np.float32)/255)); h,w=a.shape[:2]; l=a.mean(-1)
    py,gy=periyot(l,0,h*0.12,h*0.8); px,gx=periyot(l,1,w*0.2,w*0.8)
    if py is None or gy<0.18: py=int(h*0.86)
    # yatayda serit eni zaten desenin tekraridir; olcum guvenliyse onu kullan
    kx=1
    if px and gx>0.35: kx=max(1,int((w-6)//px)); Px=int(round(px*kx))
    else: Px=int(w*0.955)
    ky=max(1,int((h-6)//py)); Py=int(py*ky) if py*ky<h-4 else int(py); a=np.clip(a,0,1); t=dikis(a[:, :],Px,1,int(w*0.06)); t=dikis(t,Py,0,int(h*0.07)); en_m=en/100*Px/w; boy_m=en/100*Py/w
    # --- 2 m civarinda duvar yuzeyi: seritler yan yana, her serit biraz farkli yaslanmis
    N=2048; nx=max(1,int(round(2.0/en_m))); ny=max(1,int(round(2.0/boy_m))); W,H=en_m*nx,boy_m*ny; s=sum(map(ord,ad))*7
    sx=N//nx; T=np.asarray(Image.fromarray((np.clip(t,0,1)*255).astype(np.uint8)).resize((N//nx+(1 if N%nx else 0),N//ny+(1 if N%ny else 0)),Image.LANCZOS),np.float32)/255
    y,x=np.mgrid[0:N,0:N].astype(np.float32); X=(x*nx/N)%1*T.shape[1]; Y=(y*ny/N)%1*T.shape[0]; bz=gurultu(N,500,2.4,seed=s)*1.6
    c=dog(ornekle(T,(Y+bz)%T.shape[0],(X+bz*0.6)%T.shape[1])); desen=c.mean(-1)
    g=c.mean(-1,keepdims=True); c=np.clip(g+(c-g)*doy,0,1)*koy; r=tohum(s); serit=np.floor(x*nx/N).astype(int); c*=(1+r.normal(0,0.05,nx)[serit])[...,None]
    dk=np.abs(((x*nx/N+0.5)%1)-0.5)*N/nx                                            # serit ek yeri (px)
    sar=yumusak(gurultu(N,520,2.4,seed=s+1)+0.3*gurultu(N,60,2,seed=s+2),-0.6,2.2); c=kar(c,c*renk('#94805a')/0.27,sar*0.62*yas)      # sararma
    nem=yumusak(gurultu(N,430,2.3,sy=1.5,seed=s+3)+0.35*gurultu(N,46,1.9,seed=s+4),0.85,1.9); hal=nem*(1-nem)*4; c*=(1-(0.32*nem+0.25*hal)*yas)[...,None]
    ak=yumusak(gurultu(N,190,2,sy=8,seed=s+5)+0.4*gurultu(N,26,1.8,sy=12,seed=s+6),0.9,2.4); c=kar(c,renk('#2a1c0e')*0.7,ak*0.42*yas); kf=yumusak(gurultu(N,120,1.8,seed=s+7)+0.9*nem-0.3,1.6,2.6); c=kar(c,renk('#14160f'),kf*0.62*yas)
    sol=yumusak(gurultu(N,34,1.6,seed=s+8)+0.5*gurultu(N,200,2,seed=s+9),1.55,1.75); c=kar(c,renk('#8f836a')*(0.75+0.1*gurultu(N,10,1.4,seed=s+10))[...,None],sol*0.75)                                          # siyrik/yirtik
    ek=np.clip(1-dk/1.5,0,1)*yumusak(gurultu(N,240,2,sy=3,seed=s+11),-0.8,0.8); kal=np.clip(1-dk/26,0,1)**2*yumusak(gurultu(N,170,2,sy=2.5,seed=s+12),0.7,1.5)
    c=kar(c,renk('#17110b'),ek*0.7); c*=(1-0.22*kal)[...,None]; kab=yumusak(bant(N,90,sx=0.8,sy=1.6,seed=s+13),1.5,2.6); lif=gurultu(N,5,1.2,seed=s+14); kr=np.clip(1-np.abs(bant(N,150,sx=1,sy=2.2,seed=s+15))/0.035,0,1)*yumusak(gurultu(N,300,2,seed=s+16),0.9,1.7)
    c*=(1+0.03*lif)[...,None]; dd=norm(desen); h=lif*0.16+bulanik(dd,0.8)*1.5-sol*1.6-ek*2.0+kal*3.4+kab*6+kr*1.3+gurultu(N,46,2,seed=s+17)*0.25
    yaz(ad,c,h,np.clip(0.80-0.10*dd+0.06*sol-0.16*nem*yas+0.02*lif,0.3,0.97),guc=0.5,klasor='Yuzey'); return f'{ad} tekrar {Px}x{Py}px (guven {gx:.2f}/{gy:.2f}) -> {W:.3f} x {H:.3f} m',(ad,round(W,4),round(H,4))
def _is(a):
    import traceback
    try: return isle(*a)
    except Exception: return f'HATA {a[1]} '+traceback.format_exc()[-500:],None
if __name__=='__main__':
    import multiprocessing as mp,json
    D=sys.argv[1]; L=sys.argv[2:] or list(KAGIT)
    with mp.get_context('fork').Pool(4,maxtasksperchild=3) as p: R=list(p.imap(_is,[(D,a) for a in L]))
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'kagit_olcu.json'); o=json.load(open(f)) if os.path.exists(f) else {}
    for m,q in R:
        print(m)
        if q: o[q[0]]=[q[1],q[2]]
    json.dump(o,open(f,'w'),indent=1)
