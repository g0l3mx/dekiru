# -*- coding: utf-8 -*-
"""Firtinali gece gokyuzu (HDR, 2048x1024): bulutlar, bulut arkasinda ay, ufukta agac silueti. python gokyuzu.py"""
import os,numpy as np; from scipy import ndimage as nd; from hdr import yaz
U=os.path.dirname(os.path.abspath(__file__)); O=os.path.dirname(U)+'/Assets/Dokular/Gokyuzu/'; os.makedirs(O,exist_ok=True); H,W=1024,2048; r=np.random.default_rng(5)
y,x=np.mgrid[0:H,0:W]; el=(0.5-(y+0.5)/H)*np.pi; az=(0.5-(x+0.5)/W)*2*np.pi; D=np.stack([np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)],-1).astype(np.float32); N=r.normal(0,1,(48,48,48)).astype(np.float32)
def gr(p,f): c=[(p[...,i]*f+7.3*i+f)%48 for i in range(3)]; return nd.map_coordinates(N,c,order=1,mode='grid-wrap')
def fbm(p,f,n=6,g=0.55): return sum(gr(p,f*2.03**i)*g**i for i in range(n))
# bulut duzlemi: ufka dogru sikisan perspektif
t=1/np.maximum(D[...,1],0.045); P=np.stack([D[...,0]*t*0.55,np.zeros_like(t),D[...,2]*t*0.55],-1); w=np.stack([fbm(P+3,1.1,4),0*t,fbm(P+9,1.1,4)],-1); c=fbm(P+0.55*w,1.3,7); c2=fbm(P*1.0+0.8*w+20,2.6,5); s=np.clip((c*0.55+c2*0.25+0.55),0,1.6); up=np.clip(D[...,1]/0.30,0,1)**0.7; s=s*up+0.62*(1-up)
ay=np.array([-0.38,0.52,0.76]); ay/=np.linalg.norm(ay); m=(D*ay).sum(-1); hal=np.exp((m-1)/0.006)*2.2+np.exp((m-1)/0.05)*0.8+np.exp((m-1)/0.4)*0.30; ince=np.clip(1.25-s,0,1)**1.6; L=0.10+0.26*np.clip(1.15-s,0,1)**1.3+hal*(0.10+ince*1.0)+0.10*np.exp(-np.abs(el)/0.12); L*=0.55+0.60*np.clip(c2*0.6+0.45,0,1.5); ren=np.stack([L*0.70,L*0.86,L*1.10],-1)
# ufuk: agac silueti
h=0.045+0.018*nd.gaussian_filter1d(r.normal(0,1,W),40,mode='wrap')*9; tp=np.zeros(W)
for i in range(420):
    cx,ww,hh=r.uniform(0,W),r.uniform(7,20),r.uniform(0.02,0.085); d=np.abs((np.arange(W)-cx+W/2)%W-W/2); sv=r.random()<0.6; k=np.clip(1-d/ww,0,1); tp=np.maximum(tp,(h*0.6+hh*(k**1.0 if sv else np.sqrt(np.clip(1-(d/ww)**2,0,1))))*(k>0))
tp+=0.006*nd.gaussian_filter1d(r.normal(0,1,W),1.2,mode='wrap'); a=np.clip((el-tp[None])/0.004+0.5,0,1)[...,None]; yer=np.stack([0.010+0*el,0.012+0*el,0.014+0*el],-1); ren=ren*a+yer*(1-a); ren[el<-0.03]*=0.6
yaz(O+'Firtina_Gecesi.hdr',ren.astype(np.float32)); from PIL import Image; Image.fromarray((np.clip(ren/1.2,0,1)**(1/2.2)*255).astype(np.uint8)).resize((1200,600)).save('/tmp/claude-0/s/221425641608/scratchpad/oniz/gok.jpg',quality=88); print(ren.shape,'ust ort',ren[:H//2].mean((0,1)),'max',ren.max(),os.path.getsize(O+'Firtina_Gecesi.hdr')//1024,'KB')
