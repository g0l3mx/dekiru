# -*- coding: utf-8 -*-
"""Kumas/cam abajurlarin yaninca isildayan dokusu (_E): ampulden abajura gelen isigin dagilimi, modelin kendi UV'sine islenir."""
from ortak import *
import bpy
from PIL import Image, ImageFilter
# ad: (ampulun yuksekligi, abajurun alt ve ust siniri, yaricap siniri) metre
L={'Lamba_2':(0.485,0.365,0.612,0.0),'Lamba_3':(0.555,0.425,0.690,0.0),'Lamba_4':(0.560,0.400,0.722,0.0),'Lamba_Ayakli':(1.735,1.630,1.800,0.0)}
N=1024
def yap(ad,z0,alt,ust,ra):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{MODEL}/Mobilya/{ad}.fbx'); R=np.asarray(Image.open(f'{DOKU}/Mobilya/{ad}_R.jpg').convert('RGB').resize((N,N),Image.LANCZOS),float)/255; E=np.zeros((N,N)); D=np.zeros((N,N),bool)
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        me=o.data; me.calc_loop_triangles(); V=np.array([list(o.matrix_world@v.co) for v in me.vertices]); uv=np.array([list(u.uv) for u in me.uv_layers[0].data])
        for t in me.loop_triangles:
            P=V[list(t.vertices)]; 
            if P[:,2].max()<alt or P[:,2].min()>ust: continue
            q=uv[list(t.loops)]; q=np.stack([q[:,0]*N,(1-q[:,1])*N],1); a,b=np.floor(q.min(0)-1).astype(int),np.ceil(q.max(0)+1).astype(int); a=np.maximum(a,0); b=np.minimum(b,N)
            if (b<=a).any(): continue
            X,Y=np.meshgrid(np.arange(a[0],b[0])+0.5,np.arange(a[1],b[1])+0.5); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
            if abs(d)<1e-9: continue
            w0=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; w1=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; w2=1-w0-w1; ic=(w0>=-0.02)&(w1>=-0.02)&(w2>=-0.02)
            if not ic.any(): continue
            p=w0[...,None]*P[0]+w1[...,None]*P[1]+w2[...,None]*P[2]; n=np.cross(P[1]-P[0],P[2]-P[0]); n/=np.linalg.norm(n)+1e-12; v=p-np.array([0,0,z0]); r=np.linalg.norm(v,axis=-1)+1e-6
            e=np.abs((v@n)/r)/r**2; e[(p[...,2]<alt)|(p[...,2]>ust)|(np.hypot(p[...,0],p[...,1])<ra)]=0
            S=E[a[1]:b[1],a[0]:b[0]]; S[ic]=np.maximum(S[ic],e[ic]); D[a[1]:b[1],a[0]:b[0]]|=ic
    par=R.max(-1); E*=np.clip((par-0.30)/0.25,0,1)          # koyu metal parcalar isildamaz
    s=np.percentile(E[E>0],97); E=np.clip(E/s,0,1)**0.75; E=np.clip(E*0.55/E[E>0.05].mean(),0,1)   # her abajurun ortalama parlakligi esit
    for _ in range(6):                                      # doku kenarlarini tasir (dikis izi olmasin)
        G=np.asarray(Image.fromarray((E*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)),float)/255; E=np.where(D,E,G)
    c=E[...,None]*(0.35+0.65*R)*np.array([1.0,0.93,0.86]); im=Image.fromarray((np.clip(c,0,1)**(1/1.6)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)).resize((512,512),Image.LANCZOS); im.save(f'{DOKU}/Mobilya/{ad}_E.jpg',quality=90); print(ad,'isildayan alan %.3f'%(E>0.05).mean(),'orta %.2f'%E[E>0.05].mean())
if __name__=='__main__':
    for ad,a in L.items(): yap(ad,*a)
