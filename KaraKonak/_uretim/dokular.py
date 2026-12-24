# -*- coding: utf-8 -*-
"""Evin yuzey dokulari: ahsap, mermer, karo, tugla, tas, siva, kumas, metal ... Hepsi dikissiz ve 2048 piksel.
Kullanim: python dokular.py [ad ad ...]  (bos birakilirsa hepsi)"""
import sys
from doku_ortak import *
N=2048
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)

def cizik(n,adet,seed,uz=(40,300),yon=None,sac=0.3,kal=1):
    """periyodik ince cizikler (0-1)"""
    from PIL import ImageDraw
    r=tohum(seed); im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im)
    for _ in range(adet):
        x,y=r.random(2)*n; a=(r.random()*np.pi if yon is None else yon+r.normal()*sac); L=r.uniform(*uz); c=int(r.uniform(70,255)); k=r.normal()*0.15
        p=[(x+np.cos(a+k*t)*L*t,y+np.sin(a+k*t)*L*t) for t in np.linspace(0,1,7)]
        for ox in(-n,0,n):
            for oy in(-n,0,n): d.line([(u+ox,v+oy) for u,v in p],fill=c,width=kal)
    return bulanik(np.asarray(im,np.float32)/255,0.6)

def ahsap(n,seed,halka=26,dalga=5.0,uzun=9,lif=60):
    """lifleri x boyunca uzanan ahsap alani: (halka 0-1 [koyu=1], lif, gozenek)"""
    y=np.mgrid[0:n,0:n][0].astype(np.float32)
    g=gurultu(n,n/3,2.6,sx=uzun,seed=seed)*dalga+gurultu(n,n/14,2.2,sx=uzun*1.6,seed=seed+1)*0.55+gurultu(n,n/60,1.8,sx=uzun*3,seed=seed+2)*0.10
    u=y*halka/n+g; t=u-np.floor(u); gec=np.power(t,2.2)*(1-yumusak(t,0.93,1.0))
    gec*=0.55+0.45*norm(gurultu(n,n/10,2,sx=uzun,seed=seed+3))
    l=gurultu(n,7,1.5,sx=lif,seed=seed+4)*0.6+gurultu(n,22,1.7,sx=lif*0.7,seed=seed+5)*0.4
    p=yumusak(bant(n,3.2,sx=26,seed=seed+6),1.15,2.3)*(0.35+0.65*(1-gec))
    return bulanik(gec,0.7),l,p

def seritler(n,sira,uz,seed,enk=0.35):
    """tahta dizilimi: tahtalar x boyunca. (kimlik, kenar uzakligi px, yerel x, yerel y, satir eni, uc uzakligi)"""
    r=tohum(seed); w=n/sira; s=np.floor(yy/w).astype(int); ly=yy-s*w
    kim=np.zeros((n,n),int); lx=np.zeros((n,n),np.float32); L=np.zeros((n,n),np.float32); k=0
    for i in range(sira):
        adet=max(1,int(round(n/uz))); b=np.sort((np.arange(adet)+r.uniform(-enk,enk,adet))*n/adet+r.random()*n)%n; b=np.sort(b)
        a=int(i*w); z=int((i+1)*w) if i<sira-1 else n; x=np.arange(n); j=np.searchsorted(b,x,side='right')-1
        bas=np.where(j<0,b[-1]-n,b[j]); son=np.where(j<0,b[0],np.where(j+1<adet,b[np.minimum(j+1,adet-1)],b[0]+n))
        kim[a:z]=k+(j%adet); lx[a:z]=x-bas; L[a:z]=son-bas; k+=adet
    uc=np.minimum(lx,L-lx); return kim,np.minimum(np.minimum(ly,w-ly),uc),lx,ly,w,uc

def dose(kim,alan,seed,dondur=False):
    """her parcaya ahsap alanindan farkli bir bolge verir"""
    r=tohum(seed); k=kim.max()+1; oy=r.integers(0,N,k)[kim]; ox=r.integers(0,N,k)[kim]; f=r.random(k)[kim]>0.5
    y=(np.where(f,-1,1)*yy.astype(int)+oy)%N; x=(np.where(r.random(k)[kim]>0.5,-1,1)*xx.astype(int)+ox)%N
    return [a[y,x] for a in alan]

def tahta_zemin(ad,sira,uz,pal,seed,asinma=0.5,bosluk=5,parlak=(0.42,0.75),civi=True,toz=0.35,kaba=1.0,halka=26):
    kim,ke,lx,ly,w,uc=seritler(N,sira,uz,seed); r=tohum(seed+50); k=kim.max()+1
    g,l,p=dose(kim,ahsap(N,seed,halka=halka),seed+1); ton=r.normal(0,1,k)[kim]
    t=np.clip(0.42*g+0.16*p+0.10*l+0.34+ton*0.085+0.05*gurultu(N,300,2.2,seed=seed+9),0,1)
    c=rampa(t,pal)
    W=yumusak(gurultu(N,420,2.3,seed=seed+11)+0.35*l+0.25*gurultu(N,60,2,sx=3,seed=seed+12),0.9-asinma*1.6,1.9-asinma*1.2)   # cilasi kalkmis yerler
    solgun=c.mean(-1,keepdims=True)*np.array([1.12,1.0,0.86],np.float32)*1.35+0.012; c=kar(c,0.45*c*1.25+0.55*solgun,W*0.75)
    cz=cizik(N,260,seed+13,uz=(30,260)); c=kar(c,c*1.5+0.01,cz*0.35)
    kir=np.clip(1-ke/(bosluk*2.4),0,1); aralik=yumusak(1-ke/bosluk,0.15,0.8)
    c=c*(1-0.55*kir[...,None]); c=kar(c,renk('#0b0806'),aralik)
    leke=yumusak(gurultu(N,260,2.6,seed=seed+15),1.35,2.1); c*=(1-0.45*leke)[...,None]
    tz=toz*yumusak(gurultu(N,330,2.0,seed=seed+16)+0.8*kir,-0.2,1.8); c=kar(c,renk('#6e6353')*0.55,tz*0.38)
    h=(-aralik*7-kir*1.6+(l*0.20-g*0.5-p*0.7)*kaba+r.normal(0,1,k)[kim]*0.9+np.square((ly/w-0.5)*2)*1.6*kaba+bulanik(gurultu(N,240,2.4,seed=seed+17),2)*0.8-cz*0.8)
    if civi:
        cv=np.zeros((N,N),np.float32)
        for o in(0.22,0.78): cv=np.maximum(cv,np.clip(4.2-np.hypot(uc-15,ly-o*w),0,1))
        c=kar(c,renk('#1a1613'),cv*0.9); h-=cv*1.4
    pr=parlak[0]+(parlak[1]-parlak[0])*W+0.10*p+0.22*tz+0.12*cz+0.03*l+0.25*aralik-0.10*leke
    yaz(ad,c,h,np.clip(pr,0.12,0.97),guc=0.55)

KOYU=[(0,'#7a4a28'),(0.35,'#5a331b'),(0.65,'#3d2112'),(1,'#1d0f08')]
MESE=[(0,'#a5794a'),(0.35,'#835a33'),(0.65,'#5f3e22'),(1,'#2f1c0f')]
ESKI=[(0,'#8d7a62'),(0.35,'#6b5a46'),(0.65,'#4a3c2d'),(1,'#231b14')]

def balik():
    """balik sirti mese parke: 9x45 cm, doku 1.8 m"""
    s=1025; n=5; W=N/20; i=np.floor(xx/W).astype(int); j=np.floor(yy/W).astype(int); k=(i-j)%(2*n); yat=k<n
    bi=np.where(yat,i-k,i)%20; bj=np.where(yat,j,j-(2*n-1-k))%20
    kim0=bi*20+bj+np.where(yat,0,400); _,kim=np.unique(kim0,return_inverse=True); kim=kim.reshape(N,N)
    ex=np.where(yat,xx-(i-k)*W,xx-i*W); ey=np.where(yat,yy-j*W,yy-(j-(2*n-1-k))*W); Lx=np.where(yat,n*W,W); Ly=np.where(yat,W,n*W)
    ke=np.minimum(np.minimum(ex,Lx-ex),np.minimum(ey,Ly-ey)); r=tohum(s); K=kim.max()+1
    A=ahsap(N,s,halka=30,dalga=4,uzun=9); y0=yy.astype(int); x0=xx.astype(int); oy=r.integers(0,N,K)[kim]; ox=r.integers(0,N,K)[kim]
    a,b=np.where(yat,y0,x0),np.where(yat,x0,y0); g,l,p=[q[(a+oy)%N,(b+ox)%N] for q in A]; ton=r.normal(0,1,K)[kim]
    t=np.clip(0.40*g+0.16*p+0.09*l+0.36+ton*0.10+0.05*gurultu(N,400,2.2,seed=s+9),0,1); c=rampa(t,[(0,'#8a5a31'),(0.35,'#67401f'),(0.65,'#462911'),(1,'#1f1108')])
    Wm=yumusak(gurultu(N,460,2.3,seed=s+11)+0.3*l,0.3,1.7); solgun=c.mean(-1,keepdims=True)*np.array([1.15,1.0,0.82],np.float32)*1.35+0.01; c=kar(c,0.5*c*1.2+0.5*solgun,Wm*0.7)
    cz=cizik(N,320,s+13,uz=(30,240)); c=kar(c,c*1.5+0.01,cz*0.3); kir=np.clip(1-ke/9,0,1); ar=yumusak(1-ke/3.4,0.1,0.8)
    c=c*(1-0.5*kir[...,None]); c=kar(c,renk('#0b0705'),ar*0.95); lk=yumusak(gurultu(N,300,2.6,seed=s+15),1.3,2.1); c*=(1-0.4*lk)[...,None]
    tz=0.4*yumusak(gurultu(N,380,2,seed=s+16)+0.8*kir,-0.2,1.8); c=kar(c,renk('#6e6353')*0.55,tz*0.3)
    h=-ar*4.5-kir*1.2+l*0.15-g*0.35-p*0.5+r.normal(0,1,K)[kim]*0.8+(ex/N*10*r.normal(0,1,K)[kim]+ey/N*10*r.normal(0,1,K)[kim])-cz*0.6
    yaz('Z_Balik',c,h,np.clip(0.26+0.34*Wm+0.08*p+0.25*tz+0.1*cz+0.3*ar-0.06*lk,0.1,0.95),guc=0.5)

def damar(n,s,ol,kes,buk=60,ince=1.0):
    d=(gurultu(n,ol*1.3,2.4,seed=s)*buk,gurultu(n,ol*1.3,2.4,seed=s+1)*buk); a=kaydir(gurultu(n,ol,2.0,seed=s+2),*d)
    v=np.exp(-np.abs(a)*kes)*ince; return v*norm(gurultu(n,ol*1.6,2.2,seed=s+3))**1.3

def mermer_dama():
    """60 cm siyah-beyaz mermer dama, doku 2.4 m"""
    s=2210; K=4; w=N/K; i=np.floor(xx/w).astype(int); j=np.floor(yy/w).astype(int); kim=(j*K+i); r=tohum(s); koyu=((i+j)%2)==1
    lx=xx-i*w; ly=yy-j*w; ke=np.minimum(np.minimum(lx,w-lx),np.minimum(ly,w-ly))
    vb=np.clip(damar(N,s,620,9)+0.7*damar(N,s+20,260,14)+0.35*damar(N,s+40,110,18),0,1.2); bul=norm(gurultu(N,420,2.3,seed=s+60)); ince=gurultu(N,10,1.2,seed=s+61)
    vs=np.clip(0.9*damar(N,s+80,520,20)+0.6*damar(N,s+90,170,30),0,1.2)
    oy=r.integers(0,N,K*K)[kim]; ox=r.integers(0,N,K*K)[kim]; al=lambda a:a[(yy.astype(int)+oy)%N,(xx.astype(int)+ox)%N]; vb,bul,vs=al(vb),al(bul),al(vs)
    B=kar(renk('#c9c4b8')*np.ones((N,N,1),np.float32),renk('#6d6e70'),np.clip(vb*0.75+bul*0.28,0,1)); S=kar(renk('#17161a')*np.ones((N,N,1),np.float32),renk('#a9a39a'),np.clip(vs*0.8,0,1)); S*=(0.8+0.5*bul)[...,None]
    c=np.where(koyu[...,None],S,B); c*=(1+0.025*ince+r.normal(0,0.05,K*K)[kim])[...,None]
    sar=yumusak(gurultu(N,500,2.3,seed=s+70),0.2,1.9); c=kar(c,c*renk('#cdb27e')/0.55,sar*0.45)                        # yillanmis sarilik
    ct=catlak(N,26,s+100,1.7,0.9,18)*(r.random(K*K)[kim]>0.55); cz=cizik(N,420,s+13,uz=(20,170)); fz=yumusak(1-ke/2.6,0.1,0.9); kir=np.clip(1-ke/16,0,1)**2
    pah=np.clip(bant(N,22,seed=s+15)-1.1,0,1)*np.clip(1-ke/11,0,1)                                                    # kenar kirigi
    c=kar(c,renk('#1b1713'),np.clip(fz+ct*0.9,0,1)); c*=(1-0.35*kir)[...,None]; iz=yumusak(gurultu(N,300,2.1,seed=s+17)+0.4*kir,-0.1,1.7); c=kar(c,renk('#4b4032')*0.6,iz*0.28); c=kar(c,c*0.45,np.clip(pah*2,0,1))
    h=-fz*3-ct*2.2-pah*5+r.normal(0,0.7,K*K)[kim]+(lx*r.normal(0,1,K*K)[kim]+ly*r.normal(0,1,K*K)[kim])/w*1.5+bulanik(gurultu(N,90,2,seed=s+18),2)*0.12-cz*0.25
    yaz('Z_Mermer',c,h,np.clip(0.10+0.30*iz+0.12*cz+0.5*fz+0.4*ct+0.5*pah+0.05*norm(ince),0.05,0.95),guc=0.6)

def karo_siman():
    """eski Istanbul evlerindeki 20 cm desenli karo siman, doku 1.6 m"""
    s=3300; K=8; w=N/K; i=np.floor(xx/w).astype(int); j=np.floor(yy/w).astype(int); kim=j*K+i; r=tohum(s); u=(xx-i*w)/w*2-1; v=(yy-j*w)/w*2-1
    u=u+0.012*gurultu(N,60,2,seed=s); v=v+0.012*gurultu(N,60,2,seed=s+1); a=np.abs(u); b=np.abs(v); ro=np.hypot(u,v); th=np.arctan2(v,u); kos=np.hypot(1-a,1-b)
    kr=renk('#b9aa8a'); ks=renk('#5d1f1a'); ky=renk('#2f3b36'); kh=renk('#a5762f'); c=np.ones((N,N,3),np.float32)*kr
    def koy(m,k): 
        nonlocal c; c=kar(c,k,yumusak(m,-0.018,0.018))
    koy(0.62-ro+0.10*np.cos(8*th),ky); koy(0.50-ro+0.12*np.cos(8*th),kr); koy(0.40-ro+0.13*np.cos(4*th+np.pi),ks); koy(0.13-ro,kh); koy(0.62-kos,ks); koy(0.50-kos,kr); koy(0.38-kos,ky); koy(0.17-kos,kh); koy(0.035-np.abs(np.maximum(a,b)-0.955),ky)
    ke=np.minimum(np.minimum(xx-i*w,w-(xx-i*w)),np.minimum(yy-j*w,w-(yy-j*w))); fz=yumusak(1-ke/2.8,0.1,0.9)
    c*=(1+r.normal(0,0.07,K*K)[kim]+0.06*gurultu(N,24,1.6,seed=s+3)+0.07*gurultu(N,220,2.2,seed=s+4))[...,None]
    As=yumusak(gurultu(N,300,2.2,seed=s+5)+0.4*gurultu(N,30,1.8,seed=s+6),0.4,1.9); c=kar(c,renk('#8d8270')*0.8,As*0.55)
    ct=catlak(N,60,s+30,1.6,0.75,12); kir=yumusak(gurultu(N,260,2.1,seed=s+7)+np.clip(1-ke/14,0,1),0,2); c=kar(c,renk('#2b241b')*0.8,kir*0.42); c=kar(c,renk('#17130f'),np.clip(fz+ct*0.85,0,1))
    kp=yumusak(bant(N,34,seed=s+8),1.7,2.2)*(r.random(K*K)[kim]>0.5); c=kar(c,renk('#7c7466')*0.7,kp*0.9)
    h=-fz*3.4-ct*2-kp*3+r.normal(0,0.8,K*K)[kim]+0.25*gurultu(N,12,1.6,seed=s+9)-As*0.6; yaz('Z_Karo',c,h,np.clip(0.34+0.25*As+0.22*kir+0.3*fz+0.3*kp+0.03*gurultu(N,9,1.4,seed=s+10),0.1,0.96),guc=0.6)

def altigen():
    """banyo: 5 cm beyaz altigen mozaik, arada siyah cicek; doku 1.0 m"""
    s=4100; nx=20; ny=24; w=N/nx; hh=N/ny*1.0; r=tohum(s); P=[];K_=[]
    for j in range(ny):
        for i in range(nx): P.append(((j+0.5)*hh,((i+0.5*(j%2)+0.25)%nx)*w)); K_.append((i,j))
    P=np.array(P); t=cKDTree(P,boxsize=[N+1e-6,N+1e-6]); d,q=t.query(np.stack([yy+0.0,xx],-1).reshape(-1,2)%N,k=2); d1=d[:,0].reshape(N,N).astype(np.float32); d2=d[:,1].reshape(N,N).astype(np.float32); kim=q[:,0].reshape(N,N)
    K_=np.array(K_); koyu=(((K_[:,0]-(K_[:,1]//2))%5==0)&(K_[:,1]%4==0)); e=(d2-d1)/2; kk=koyu[kim]; fz=yumusak(1-e/4.4,0.05,0.8); eg=np.clip(1-e/12,0,1)**2
    c=np.where(kk[...,None],renk('#1c1c20'),renk('#cfcabb'))*np.ones((N,N,3),np.float32); c*=(1+r.normal(0,0.05,len(P))[kim]+0.03*gurultu(N,200,2,seed=s+1))[...,None]
    ct=catlak(N,34,s+2,1.7,0.8,10); eksik=(r.random(len(P))<0.018)[kim]; c=np.where(eksik[...,None],renk('#4a4135'),c); kir=yumusak(gurultu(N,340,2.3,seed=s+3),-0.3,1.9)
    c=kar(c,renk('#6f5a34')*0.7,kir*0.35); c=kar(c,kar(renk('#574c3a')*np.ones((N,N,1),np.float32),renk('#14100c'),kir),np.clip(fz+ct*0.8,0,1)); pas=yumusak(gurultu(N,200,2.4,sy=1,seed=s+4),1.5,2.3); c=kar(c,renk('#5b2c12')*0.7,pas*0.6)
    h=-fz*4.2-eg*1.8-ct*1.6-eksik*5.0+r.normal(0,0.5,len(P))[kim]; yaz('Z_Altigen',c,h,np.clip(0.13+0.30*kir+0.55*fz+0.4*ct+0.6*eksik+0.2*pas,0.06,0.96),guc=0.6)

def fayans(ad='D_Fayans',taban='#d3cfbf',derz='#5a5142',s=5200,K=8):
    """15 cm beyaz sirli duvar fayansi, doku 1.2 m; kilcal catlak ve kir akintisi"""
    w=N/K; i=np.floor(xx/w).astype(int); j=np.floor(yy/w).astype(int); kim=j*K+i; r=tohum(s); lx=xx-i*w; ly=yy-j*w; ke=np.minimum(np.minimum(lx,w-lx),np.minimum(ly,w-ly)); fz=yumusak(1-ke/3.6,0.1,0.85); eg=np.clip(1-ke/15,0,1)**2
    d1,d2,_=voronoi(N,2600,s+1,jit=(gurultu(N,50,1.8,seed=s)*3,gurultu(N,50,1.8,seed=s+9)*3)); kl=np.clip(1-(d2-d1)/1.5,0,1)*yumusak(gurultu(N,300,2,seed=s+2)+r.normal(0,0.6,K*K)[kim],-0.4,1.0)
    c=renk(taban)*np.ones((N,N,3),np.float32)*(1+r.normal(0,0.055,K*K)[kim]+0.02*gurultu(N,160,2,seed=s+3))[...,None]
    ak=yumusak(gurultu(N,240,2.1,sy=6,seed=s+4)+0.3*gurultu(N,40,1.8,sy=9,seed=s+5),0.25,2.0); kf=yumusak(gurultu(N,330,2.3,seed=s+6),0.9,2.1)
    c=kar(c,renk('#7a5a2c')*0.75,ak*0.42); c=kar(c,renk('#3a2c1a'),kl*0.45); ct=catlak(N,22,s+7,1.9,1.0,14); c=kar(c,renk(derz)*0.6,np.clip(fz,0,1)*0.95); c=kar(c,renk('#1c211a'),kf*np.clip(0.35+fz,0,1)*0.55); c=kar(c,renk('#120e0a'),ct*0.9)
    dus=(r.random(K*K)<0.03)[kim]&(ke>2); c=np.where(dus[...,None],renk('#6d6353')*(0.8+0.12*gurultu(N,14,1.6,seed=s+8))[...,None],c)
    h=-fz*4-eg*2.2-ct*2-kl*0.22-dus*6+r.normal(0,0.6,K*K)[kim]+(lx*r.normal(0,1,K*K)[kim]+ly*r.normal(0,1,K*K)[kim])/w*1.6; yaz(ad,c,h,np.clip(0.09+0.34*ak+0.5*fz+0.4*ct+0.25*kf+0.7*dus+0.1*kl,0.04,0.96),guc=0.6)

def tugla(ad='D_Tugla',s=6100,pal=('#7d3c26','#5b2718','#8f5535','#3f1e15'),sira=28,bol=8,harc='#7b7263'):
    """el yapimi tugla orgu, doku 2.0 m"""
    hh=N/sira; w=N/bol; jx=gurultu(N,70,2,seed=s)*2.2+gurultu(N,16,1.8,seed=s+1)*0.9; jy=gurultu(N,70,2,seed=s+2)*2.0+gurultu(N,16,1.8,seed=s+3)*0.9; Y=(yy+jy)%N; j=np.floor(Y/hh).astype(int)%sira; X=(xx+jx+(j%2)*w/2)%N; i=np.floor(X/w).astype(int)%bol
    kim=j*bol+i; r=tohum(s); k=sira*bol; ly=Y-np.floor(Y/hh)*hh; lx=X-np.floor(X/w)*w; ke=np.minimum(np.minimum(lx,w-lx),np.minimum(ly,hh-ly))+r.normal(0,1.1,k)[kim]; der=5.4; m=yumusak(ke,der-2.2,der+2.6)
    t=r.random(k)[kim]; P=np.array([renk(p) for p in pal]); c=P[r.integers(0,len(pal),k)[kim]]*(0.72+0.5*t)[...,None]; ku=gurultu(N,11,1.3,seed=s+4); c*=(1+0.13*ku+0.10*gurultu(N,46,1.8,seed=s+5))[...,None]
    c=kar(c,renk('#14100e'),yumusak(gurultu(N,26,1.7,seed=s+6)+r.normal(0,0.7,k)[kim],1.4,2.4)*0.6); hc=renk(harc)*(0.72+0.10*gurultu(N,7,1.1,seed=s+7)+0.10*gurultu(N,120,2,seed=s+8))[...,None]; c=kar(hc,c,m)
    tuz=yumusak(gurultu(N,280,2.0,seed=s+9)+0.35*gurultu(N,20,1.7,seed=s+10),0.95,2.0); c=kar(c,renk('#a39c8e'),tuz*0.42); nem=yumusak(gurultu(N,420,2.3,seed=s+11),0.2,1.7); c*=(1-0.48*nem)[...,None]; yos=yumusak(gurultu(N,240,2.1,seed=s+12)+0.6*(1-m),1.25,2.4); c=kar(c,renk('#2c3320')*0.7,yos*0.55)
    kop=yumusak(gurultu(N,40,1.9,seed=s+13)+r.normal(0,0.5,k)[kim],1.7,2.2)*m; h=m*7.5+r.normal(0,1.6,k)[kim]*m+ku*0.55+gurultu(N,30,1.7,seed=s+14)*0.8-kop*5+(1-m)*gurultu(N,9,1.3,seed=s+15)*0.8; c=kar(c,c*0.8+renk('#6b3a28')*0.15,kop)
    yaz(ad,c,h,np.clip(0.88-0.34*nem+0.03*ku-0.12*yos,0.3,0.98),guc=0.42)

def tas(ad='D_Tas',s=7100,adet=120,gy=1.45,pal=('#6e675a','#5a5449','#7b705d','#4b473f'),harc='#5e5648',boy_=1.0):
    """moloz tas duvar, doku 2.4 m"""
    r=tohum(s); jt=(gurultu(N,90,2,seed=s)*9+gurultu(N,22,1.8,seed=s+1)*2.6,gurultu(N,90,2,seed=s+2)*9+gurultu(N,22,1.8,seed=s+3)*2.6); d1,d2,kim=voronoi(N,adet,s+4,jit=jt,gy=gy); e=(d2-d1); m=yumusak(e,5,17); yu=1-np.exp(-np.clip(e-5,0,None)/34)
    P=np.array([renk(p) for p in pal]); c=P[r.integers(0,len(pal),adet)[kim]]*(0.72+0.55*r.random(adet)[kim])[...,None]; ku=gurultu(N,14,1.4,seed=s+5); kb=gurultu(N,70,1.9,seed=s+6); c*=(1+0.12*ku+0.13*kb)[...,None]; hc=renk(harc)*(0.6+0.11*gurultu(N,8,1.2,seed=s+7)+0.09*kb)[...,None]; c=kar(hc,c,m)
    nem=yumusak(gurultu(N,440,2.3,seed=s+8),-0.1,1.5); c*=(1-0.5*nem)[...,None]; yos=yumusak(gurultu(N,200,2.0,seed=s+9)+0.5*(1-m)+0.3*ku,0.9,2.3); c=kar(c,renk('#28301d')*0.75,yos*0.6); tuz=yumusak(gurultu(N,300,2,seed=s+10)+0.3*ku,1.2,2.2); c=kar(c,renk('#908a7c'),tuz*0.35)
    yz=(xx*r.normal(0,1,adet)[kim]+yy*r.normal(0,1,adet)[kim])*0; h=m*6+yu*13+r.normal(0,2.4,adet)[kim]*m+kb*1.9+ku*0.8+(1-m)*gurultu(N,10,1.3,seed=s+11)*0.8+yz; yaz(ad,c,h,np.clip(0.86-0.42*nem+0.04*ku-0.1*yos,0.22,0.97),guc=0.36,boyut=None)

def tas_doseme():
    """bodrum tas/toprak doseme, doku 2.4 m"""
    s=7700; r=tohum(s); K=6; w=N/K; j0=(yy+gurultu(N,200,2,seed=s)*7)%N; j=np.floor(j0/w).astype(int); x0=(xx+gurultu(N,200,2,seed=s+1)*7+(j%2)*w*0.5)%N; en=w*1.0; i=np.floor(x0/en).astype(int); kim=j*K+i; ly=j0-j*w; lx=x0-i*en
    ke=np.minimum(np.minimum(lx,en-lx),np.minimum(ly,w-ly))+gurultu(N,34,1.8,seed=s+2)*2.4; m=yumusak(ke,4,12); P=np.array([renk(p) for p in('#5f594d','#504b41','#6b6250','#46423b')]); c=P[r.integers(0,4,K*K)[kim]]*(0.75+0.5*r.random(K*K)[kim])[...,None]; ku=gurultu(N,12,1.4,seed=s+3); kb=gurultu(N,90,2,seed=s+4)
    c*=(1+0.10*ku+0.13*kb)[...,None]; top=renk('#2e2519')*(0.8+0.12*gurultu(N,9,1.3,seed=s+5))[...,None]; tk=np.clip((1-m)+yumusak(gurultu(N,340,2.1,seed=s+6),0.55,1.9)*0.75,0,1); ct=catlak(N,30,s+7,2.6,1.1,20); c=kar(c,top,tk); c=kar(c,renk('#0e0b08'),ct*0.85*(1-tk)); su=yumusak(gurultu(N,380,2.4,seed=s+8),0.75,1.35); c*=(1-0.55*su)[...,None]
    h=m*4.5+r.normal(0,1.3,K*K)[kim]*m+kb*1.2+ku*0.5-ct*3+tk*0.8*gurultu(N,14,1.5,seed=s+9); h=h*(1-su*0.75); yaz('Z_Tas',c,h,np.clip(0.86-0.70*su+0.03*ku,0.07,0.97),guc=0.4)

def siva(ad,taban,alt='#8c8271',s=8000,soyuk=0.35,leke=0.5,catl=(14,1.9,0.55),iki=None,parlak=0.72,pul=False):
    """boyali eski siva; soyulan yerlerde alt kat gorunur. iki: alt bolum rengi (yarim boya)"""
    b=renk(taban)*np.ones((N,N,3),np.float32); k1=gurultu(N,500,2.4,seed=s); k2=gurultu(N,60,2.0,seed=s+1); ince=gurultu(N,8,1.3,seed=s+2); b*=(1+0.06*k1+0.035*k2+0.012*ince)[...,None]
    sg=gurultu(N,300,1.75,seed=s+3)+0.45*gurultu(N,40,1.7,seed=s+4); esik=2.35-soyuk*2.2; sm=yumusak(sg,esik,esik+0.035); kenar=yumusak(sg,esik-0.35,esik)*(1-sm); a=renk(alt)*(0.85+0.10*gurultu(N,18,1.5,seed=s+5)+0.10*k2)[...,None]; dip=yumusak(sg,esik+0.8,esik+0.86); a=kar(a,renk('#5e4c3b')*(0.8+0.15*ince)[...,None],dip)
    nem=yumusak(gurultu(N,420,2.4,seed=s+6)+0.3*k2,1.1-leke*1.1,2.3-leke*0.7); hal=nem*(1-nem)*4; b=kar(b,b*renk('#8a6a3c')/0.33,np.clip(nem*0.5+hal*0.25,0,1)*leke); ak=yumusak(gurultu(N,200,2,sy=7,seed=s+7)+0.35*gurultu(N,30,1.7,sy=10,seed=s+8),0.7,2.2); b=kar(b,renk('#3d3122')*0.8,ak*0.45*leke)
    ct=np.clip(catlak(N,catl[0],s+9,catl[1],catl[2],34)+0.6*catlak(N,catl[0]*5,s+19,1.4,catl[2]+0.6,14),0,1); c=kar(b,a,sm); c=kar(c,renk('#191410'),ct*0.8); c*=(1-0.18*kenar)[...,None]
    kf=yumusak(gurultu(N,150,1.9,seed=s+12)+0.7*nem,1.7,2.7); c=kar(c,renk('#1f2218')*0.8,kf*0.6*leke)
    h=-sm*3.2-dip*2.2+kenar*1.0+k2*0.9+ince*0.18*(1+2.2*sm)+gurultu(N,26,1.8,seed=s+13)*0.45-ct*2.6; yaz(ad,c,h,np.clip(parlak+0.18*sm+0.05*ince*0.5-0.12*nem*leke,0.25,0.97),guc=0.5)

def kumas(ad,taban,s,iplik=128,tip='bez',parlak=0.82,kir=0.3,desen=None,bn=1024):
    """dokuma kumas, doku ~0.4 m"""
    global yy,xx
    n=bn; y,x=np.mgrid[0:n,0:n].astype(np.float32); a=2*np.pi*iplik/n; jx=gurultu(n,40,2,seed=s)*0.8; X=x+jx; Y=y+gurultu(n,40,2,seed=s+1)*0.8
    if tip=='bez': u=np.sin(X*a/2); v=np.sin(Y*a/2); ust=(np.sin(X*a/2)*np.sin(Y*a/2))>0; h=np.where(ust,np.abs(np.sin(X*a/2)),np.abs(np.sin(Y*a/2)))
    elif tip=='kadife': h=0.5+0.22*gurultu(n,3.5,1.0,seed=s+2)+0.25*gurultu(n,30,1.8,sy=2,seed=s+3)
    elif tip=='sayak': h=0.5+0.5*np.sin((X+Y)*a/2)*np.abs(np.sin(X*a/4))
    else: h=0.5+0.5*np.sin(X*a/2)
    ip=gurultu(n,4,1.2,seed=s+4); g=gurultu(n,300,2.2,seed=s+5); c=renk(taban)*np.ones((n,n,3),np.float32)*(0.62+0.5*h+0.07*ip+0.07*g)[...,None]
    if desen is not None: c=c*desen(x/n,y/n)[...,None]
    k=yumusak(g+0.4*gurultu(n,50,2,seed=s+6),0.3,2); c=kar(c,c*renk('#6b5a3c')/0.3,k*kir); yaz(ad,c,bulanik(h,0.5)*2.6+ip*0.2,np.clip(parlak+0.05*ip*0.4,0.3,0.98),guc=0.8,klasor='Kumas',boyut=None)

def deri(ad,taban,s):
    n=1024; d1,d2,_=voronoi(n,2600,s,jit=(gurultu(n,40,2,seed=s+1)*3,gurultu(n,40,2,seed=s+2)*3)); 
    m=yumusak(d2-d1,0.4,5); g=gurultu(n,260,2.2,seed=s+3); kr=catlak(n,60,s+5,1.8,0.7,14); a=yumusak(g+0.4*gurultu(n,40,2,seed=s+4),0.4,1.8); c=renk(taban)*np.ones((n,n,3),np.float32)*(0.55+0.45*m+0.07*g)[...,None]; c=kar(c,c*1.9+0.02,a*0.45); c=kar(c,renk('#140c07'),kr*0.7); yaz(ad,c,m*1.8-kr*2.4+gurultu(n,20,1.8,seed=s+6)*0.4,np.clip(0.42+0.25*a+0.2*(1-m)+0.2*kr,0.2,0.95),guc=0.7,klasor='Kumas')

def esya_ahsap(ad,pal,s,parlak=(0.24,0.6),asin=0.35,kaba=0.6,halka=20,siyah=False):
    """mobilya/kapi ahsabi, lifler x boyunca; doku 1.0 m"""
    n=2048; g,l,p=ahsap(n,s,halka=halka,dalga=3.4,uzun=8); t=np.clip(0.40*g+0.17*p+0.10*l+0.36+0.06*gurultu(n,500,2.2,seed=s+9),0,1); c=rampa(t,pal); W=yumusak(gurultu(n,360,2.2,seed=s+11)+0.4*l,1.3-asin*1.5,2.4-asin); cz=cizik(n,160,s+13,uz=(20,240),yon=0,sac=0.5)
    c=kar(c,c*1.55+0.012,W*0.55); c=kar(c,c*1.7+0.012,cz*0.4); kr=yumusak(gurultu(n,420,2.4,seed=s+14),0.3,2); c*=(1-0.35*kr)[...,None]; h=l*0.18*kaba-g*0.45*kaba-p*0.8*kaba-cz*0.7; yaz(ad,c,h,np.clip(parlak[0]+(parlak[1]-parlak[0])*W+0.10*p+0.10*kr+0.10*cz,0.08,0.95),guc=0.5,boyut=1024)

def boyali_ahsap(ad,taban,alt,s,soyuk=0.45,parlak=0.45):
    """catlamis yagliboya ahsap; lifler x boyunca, doku 1.0 m"""
    n=2048; g,l,p=ahsap(n,s,halka=18,dalga=3,uzun=8); A=rampa(np.clip(0.45*g+0.2*p+0.1*l+0.35,0,1),alt); sg=gurultu(n,230,1.7,sx=2.2,seed=s+3)+0.5*gurultu(n,34,1.6,sx=3.5,seed=s+4)+0.25*g; e=2.3-soyuk*2; sm=yumusak(sg,e,e+0.05); kn=yumusak(sg,e-0.3,e)*(1-sm)
    d1,d2,_=voronoi(n,1500,s+5,jit=(gurultu(n,60,2,seed=s+6)*6,gurultu(n,60,2,seed=s+7)*6),gy=0.55); kc=np.clip(1-(d2-d1)/2.0,0,1)*yumusak(gurultu(n,260,2,seed=s+8),-0.6,0.9); b=renk(taban)*np.ones((n,n,3),np.float32)*(1+0.05*gurultu(n,300,2.2,seed=s+9)+0.02*l)[...,None]; kr=yumusak(gurultu(n,330,2.3,seed=s+10),0,1.9); b=kar(b,b*renk('#8c7449')/0.42,kr*0.55); b=kar(b,renk('#2a2118'),kc*0.65)
    c=kar(b,A,sm); c*=(1-0.2*kn)[...,None]; h=-sm*2.6+kn*0.9-kc*1.3*(1-sm)+(l*0.2-p*0.6)*(0.35+sm); yaz(ad,c,h,np.clip(parlak+0.4*sm+0.2*kr+0.1*kc,0.15,0.97),guc=0.6,boyut=1024)

def metal(ad,taban,s,pur=(0.22,0.6),pas=0.0,pasr='#5a2c12',kir=0.4,met=1.0,yonlu=0,boya=None,soyuk=0.3):
    n=1024; g=gurultu(n,260,2.1,seed=s); k=gurultu(n,30,1.8,seed=s+1); i=gurultu(n,5,1.2,sx=1+yonlu*30,seed=s+2); c=renk(taban)*np.ones((n,n,3),np.float32)*(1+0.08*g+0.05*k+0.04*i)[...,None]; ps=yumusak(g+0.6*k+0.25*i,1.9-pas*3,2.6-pas*2.6) if pas>0 else np.zeros((n,n),np.float32); m=np.full((n,n),met,np.float32); h=i*0.12+k*0.15
    if boya: bm=1-yumusak(gurultu(n,150,1.7,seed=s+5)+0.4*k,1.6-soyuk*1.5,1.65-soyuk*1.5); c=kar(c,renk(boya)*(1+0.05*g+0.03*k)[...,None],bm); m*=1-bm; h+=bm*2.0; ps*=1-bm*0.85
    R=renk(pasr)*(0.75+0.25*k+0.2*i)[...,None].clip(0.2,2); c=kar(c,R,ps); m*=1-ps; kr=yumusak(gurultu(n,200,2.2,seed=s+7)+0.3*k,0.1,2)*kir; c=kar(c,renk('#17120c'),kr*0.7); h+=ps*(1.4+k*0.9+i*0.5); cz=cizik(n,150,s+9,uz=(10,120)); yaz(ad,c,h-cz*0.4,np.clip(pur[0]+(pur[1]-pur[0])*norm(g+0.4*k)+0.5*ps+0.3*kr+0.12*cz,0.05,0.97),metal=m*(1-kr*0.5),guc=0.6,klasor='Metal')

def tas_beyaz():
    n=2048; s=9300; v=np.clip(damar(n,s,700,8)+0.6*damar(n,s+20,260,13)+0.3*damar(n,s+40,90,18),0,1.2); b=norm(gurultu(n,420,2.3,seed=s+60)); c=kar(renk('#cdc8bd')*np.ones((n,n,1),np.float32),renk('#66676b'),np.clip(v*0.7+b*0.2,0,1)); y=yumusak(gurultu(n,400,2.3,seed=s+61),0,1.9); c=kar(c,c*renk('#bfa06a')/0.5,y*0.45); ct=catlak(n,8,s+70,1.6,0.9,24); c=kar(c,renk('#2a231a'),ct*0.7); kr=yumusak(gurultu(n,260,2,seed=s+62),0.5,2.1); c=kar(c,renk('#3a3022'),kr*0.3); yaz('E_Mermer',c,-ct*1.5+gurultu(n,60,2,seed=s+63)*0.15,np.clip(0.2+0.25*kr+0.15*y+0.3*ct,0.08,0.9),guc=0.5,klasor='Esya',boyut=1024)

def duz(ad,taban,s,pur=0.3,sac=0.05,kir=0.3,klasor='Esya',n=512,gr=0.2,metal_=0):
    g=gurultu(n,140,2.1,seed=s); i=gurultu(n,6,1.3,seed=s+1); c=renk(taban)*np.ones((n,n,3),np.float32)*(1+sac*g+sac*0.5*i)[...,None]; k=yumusak(gurultu(n,110,2,seed=s+2),0.2,2)*kir; c=kar(c,renk('#2c2216')*0.7,k*0.7); yaz(ad,c,i*gr+g*0.2,np.clip(pur+0.35*k+0.03*i,0.03,0.97),metal=np.full((n,n),metal_,np.float32),guc=0.5,klasor=klasor)

def cim():
    n=1024; s=9800; a=gurultu(n,8,1.1,sx=0.7,sy=2.2,seed=s)+0.7*gurultu(n,8,1.1,sx=2.0,sy=0.8,seed=s+1); g=gurultu(n,260,2,seed=s+2); t=norm(a+0.5*g); c=rampa(t,[(0,'#0f120a'),(0.4,'#27301a'),(0.75,'#4a4a2b'),(1,'#6b6240')]); m=yumusak(g+0.3*a,0.8,1.8); c=kar(c,renk('#2f2417')*(0.8+0.2*a)[...,None].clip(0.2,2),m); yaz('B_Cim',c,a*2.2*(1-m*0.6),np.clip(0.9-0.35*m,0.3,0.97),guc=0.6,klasor='Bahce')
def kabuk():
    n=1024; s=9900; a=gurultu(n,40,1.8,sy=5,seed=s); r_=1-np.abs(a)/2.2; c=rampa(norm(r_+0.2*gurultu(n,8,1.3,sy=3,seed=s+1)),[(0,'#0e0b09'),(0.5,'#2c241d'),(1,'#57493b')]); yaz('B_Kabuk',c,r_*7+gurultu(n,10,1.4,sy=3,seed=s+2)*0.8,np.full((n,n),0.93,np.float32),guc=0.5,klasor='Bahce')
def kiremit():
    n=1024; s=9950; K=8; w=n/K; y,x=np.mgrid[0:n,0:n].astype(np.float32); j=np.floor(y/w).astype(int); X=(x+(j%2)*w/2)%n; i=np.floor(X/w).astype(int); u=(X-i*w)/w; v=(y-j*w)/w; r=tohum(s); h=np.abs(np.sin(u*np.pi))*14+v*9; c=renk('#5a2f20')*(0.55+0.7*r.random(K*K)[(j*K+i)]+0.08*gurultu(n,12,1.5,seed=s+1))[...,None]; yo=yumusak(gurultu(n,160,2,seed=s+2),0.4,1.8); c=kar(c,renk('#23271a'),yo*0.6); c*=(0.35+0.65*yumusak(v,0,0.2))[...,None]; yaz('B_Kiremit',c,h,np.full((n,n),0.75,np.float32),guc=0.5,klasor='Bahce')

IS={
 'Z_Balik':balik,'Z_Mermer':mermer_dama,'Z_Karo':karo_siman,'Z_Altigen':altigen,'Z_Tas':tas_doseme,
 'Z_Tahta':lambda:tahta_zemin('Z_Tahta',14,1150,[(0,'#7d5231'),(0.35,'#5c3a20'),(0.65,'#402613'),(1,'#1e120a')],1310,asinma=0.62),
 'Z_TahtaKaba':lambda:tahta_zemin('Z_TahtaKaba',11,1500,ESKI,1420,asinma=0.8,bosluk=8,parlak=(0.78,0.93),toz=0.8,kaba=2.2,halka=22),
 'D_Fayans':fayans,'D_Tugla':tugla,'D_Tas':tas,
 'D_Siva':lambda:siva('D_Siva','#a99c82',s=8000,soyuk=0.32,leke=0.7),
 'D_SivaYesil':lambda:siva('D_SivaYesil','#5f6b57',alt='#a59a84',s=8100,soyuk=0.42,leke=0.6,parlak=0.55),
 'D_SivaMavi':lambda:siva('D_SivaMavi','#5d6f74',alt='#a59a84',s=8150,soyuk=0.45,leke=0.6,parlak=0.55),
 'T_Siva':lambda:siva('T_Siva','#a8a08d',s=8200,soyuk=0.18,leke=0.95,catl=(10,2.0,0.75)),
 'D_Beton':lambda:siva('D_Beton','#6c675d',alt='#57503f',s=8300,soyuk=0.40,leke=0.9,catl=(9,2.4,0.7),parlak=0.86),
 'A_Koyu':lambda:esya_ahsap('A_Koyu',[(0,'#5a3018'),(0.35,'#3f2010'),(0.65,'#29140a'),(1,'#120805')],2500,parlak=(0.24,0.55),asin=0.4),
 'A_Orta':lambda:esya_ahsap('A_Orta',MESE,2600,parlak=(0.32,0.65),asin=0.5),
 'A_Maun':lambda:esya_ahsap('A_Maun',[(0,'#6e2c18'),(0.35,'#4c1c0f'),(0.65,'#321008'),(1,'#170704')],2650,parlak=(0.18,0.5),asin=0.35),
 'A_Kaba':lambda:esya_ahsap('A_Kaba',ESKI,2700,parlak=(0.8,0.95),asin=0.7,kaba=2.4),
 'A_Beyaz':lambda:boyali_ahsap('A_Beyaz','#b7ae98',ESKI,2800,soyuk=0.42),
 'A_Yesil':lambda:boyali_ahsap('A_Yesil','#3f4a3c',ESKI,2850,soyuk=0.40),
 'A_Siyah':lambda:esya_ahsap('A_Siyah',[(0,'#1d1815'),(0.5,'#120e0c'),(1,'#070505')],2900,parlak=(0.10,0.42),asin=0.3,kaba=0.35),
 'Kadife_Kirmizi':lambda:kumas('Kadife_Kirmizi','#4d0b0d',3000,tip='kadife',parlak=0.86,kir=0.25),
 'Kadife_Yesil':lambda:kumas('Kadife_Yesil','#1c2c1f',3050,tip='kadife',parlak=0.86,kir=0.25),
 'Keten':lambda:kumas('Keten','#b3a68b',3100,tip='bez',parlak=0.9,kir=0.7),
 'Cuval':lambda:kumas('Cuval','#7a6545',3150,iplik=64,tip='bez',parlak=0.93,kir=0.6),
 'Dosek':lambda:kumas('Dosek','#a79b83',3200,tip='sayak',parlak=0.9,kir=0.8,desen=lambda u,v:np.where((u*12%1)<0.16,0.38,1.0)*np.where((u*12%1-0.25)%1<0.05,0.55,1.0)),
 'Yun_Siyah':lambda:kumas('Yun_Siyah','#17151a',3250,tip='sayak',parlak=0.93,kir=0.2),
 'Deri_Kahve':lambda:deri('Deri_Kahve','#4a2615',3300),'Deri_Siyah':lambda:deri('Deri_Siyah','#17120f',3350),
 'Pirinc':lambda:metal('Pirinc','#a98242',4000,pur=(0.2,0.5),kir=0.6),'Demir':lambda:metal('Demir','#2a2927',4100,pur=(0.45,0.75),pas=0.35,kir=0.3),
 'DemirPasli':lambda:metal('DemirPasli','#4a443c',4200,pur=(0.5,0.8),pas=0.72,kir=0.3),'Bakir':lambda:metal('Bakir','#8f4a2c',4300,pur=(0.22,0.5),kir=0.6,pas=0.2,pasr='#2f4a3e'),
 'Gumus':lambda:metal('Gumus','#a29d93',4400,pur=(0.18,0.45),kir=0.6),'Celik':lambda:metal('Celik','#7e7c78',4500,pur=(0.3,0.55),pas=0.2,yonlu=1),
 'Emaye':lambda:metal('Emaye','#4a443c',4600,boya='#b9b4a2',soyuk=0.2,pas=0.6,pur=(0.15,0.4)),'EmayeYesil':lambda:metal('EmayeYesil','#4a443c',4650,boya='#4c5c4b',soyuk=0.42,pas=0.6,pur=(0.3,0.55)),
 'E_Mermer':tas_beyaz,'Porselen':lambda:duz('Porselen','#cbc6b6',5000,pur=0.08,sac=0.03,kir=0.5),'Kagit':lambda:duz('Kagit','#b7a67f',5100,pur=0.92,sac=0.07,kir=0.5),
 'Balmumu':lambda:duz('Balmumu','#b9a680',5150,pur=0.42,sac=0.05,kir=0.2),'Altin':lambda:duz('Altin','#8d6a2d',5180,pur=0.36,sac=0.12,kir=0.8,metal_=1,gr=0.5),
 'Kil':lambda:duz('Kil','#7b4d33',5190,pur=0.8,sac=0.1,kir=0.5,gr=0.5),'Lastik':lambda:duz('Lastik','#1a1918',5195,pur=0.7,sac=0.1,kir=0.3),
 'B_Cim':cim,'B_Kabuk':kabuk,'B_Kiremit':kiremit,
}
def _is(a):
    import time,traceback; t=time.time()
    try: IS[a](); return f'{a} {time.time()-t:.0f}s'
    except Exception as e: return f'HATA {a}: '+traceback.format_exc()[-400:]
if __name__=='__main__':
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4,maxtasksperchild=4) as p:
        for s in p.imap_unordered(_is,sys.argv[1:] or list(IS)): print(s,flush=True)
