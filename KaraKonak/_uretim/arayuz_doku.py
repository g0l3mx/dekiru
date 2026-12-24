# -*- coding: utf-8 -*-
"""Arayuz dokulari: bos kagitlar, vinyet, fener cerezi, nisan noktasi, buhar/leke. python arayuz_doku.py"""
import os,numpy as np; from PIL import Image,ImageFilter; from scipy import ndimage as nd
U=os.path.dirname(os.path.abspath(__file__)); D=os.path.dirname(U)+'/Assets/'; O=D+'Resources/Arayuz/'; os.makedirs(O,exist_ok=True); r=np.random.default_rng(7)
def g(h,w,s,t=0): x=nd.gaussian_filter(np.random.default_rng(t).normal(0,1,(h,w)),s,mode='wrap'); return x/x.std()
def yaz(ad,a): Image.fromarray(np.clip(a*255,0,255).astype(np.uint8)).save(O+ad,optimize=True)
def kagit(ad,w,h,renk,yirtik,t,cizgi=0,kat=True):
    k=np.asarray(Image.open(D+'Dokular/Esya/Kagit_R.jpg').convert('L').resize((w,h)),float)/255; k=(k-k.mean())/k.std()*0.030; y,x=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y)); kn=np.exp(-e/70)*0.28*(1+0.5*g(h,w,40,t)); L=g(h,w,120,t+1)*0.03+g(h,w,3,t+2)*0.012
    c=np.array(renk)[None,None]*(1+k[...,None]+L[...,None])-kn[...,None]*np.array([0.55,0.75,1.0]); 
    for i in range(5): cx,cy,rr=r.uniform(0,w),r.uniform(0,h),r.uniform(30,150); d=np.hypot(x-cx,y-cy)+g(h,w,12,t+9+i)*5; c-=((np.exp(-((d-rr)/5)**2)*0.10+(d<rr)*0.035))[...,None]*np.array([0.6,0.8,1.0])
    if kat:
        for p in(0.335,0.665): d=np.abs(y-h*p+g(h,w,25,t+30)*1.5); c-=(np.exp(-d/2.0)*0.10)[...,None]; c+=(np.exp(-((y-h*p-5)/4)**2)*0.035)[...,None]
    if cizgi:
        for yy in range(130,h-60,cizgi): c[yy:yy+2,60:w-40]*=np.array([0.80,0.86,0.93])
    a=np.clip((e-yirtik*(6+5*g(h,w,9,t+40)+4*g(h,w,2.5,t+41)).clip(0))/1.5,0,1); yaz(ad,np.dstack([c,a]))
kagit('Kagit_Mektup.png',860,1180,(0.86,0.79,0.64),0.9,1); kagit('Kagit_El.png',820,1100,(0.80,0.74,0.60),1.6,2,46); kagit('Kagit_Daktilo.png',840,1160,(0.84,0.80,0.70),0.6,3); kagit('Kagit_Gazete.png',900,1160,(0.74,0.69,0.57),1.8,4); kagit('Kagit_Gunluk.png',880,1160,(0.83,0.75,0.58),0.5,5,44,False)
h,w=540,960; y,x=np.mgrid[0:h,0:w]; d=np.hypot((x/w-0.5)*1.15,(y/h-0.5)*1.25)*1.41; v=np.clip((d-0.45)/0.62,0,1)**1.7*(1+0.10*g(h,w,30,8)); yaz('Vinyet.png',np.dstack([np.ones((h,w,3)),np.clip(v,0,1)]))
q=np.clip((np.abs(x/w-0.5)-0.055+0.012*g(h,w,60,9))/0.02,0,1); yaz('Dolap_Araligi.png',np.dstack([np.zeros((h,w,3))+0.012,np.clip(q*0.985+v*0.5,0,1)]))
n=64; y,x=np.mgrid[0:n,0:n]; d=np.hypot(x-31.5,y-31.5); yaz('Nokta.png',np.dstack([np.ones((n,n,3)),np.clip((22-d)/4,0,1)*0.95])); yaz('Halka.png',np.dstack([np.ones((n,n,3)),np.clip(3.2-np.abs(d-24),0,1)]))
n=512; y,x=np.mgrid[0:n,0:n]; x=(x-255.5)/256; y=(y-255.5)/256; d=np.hypot(x,y)+0.012*g(n,n,14,10); th=np.arctan2(y,x); c=0.62*np.exp(-(d/0.20)**2)+0.30*np.exp(-(d/0.46)**2)+0.20*np.clip((0.93-d)/0.10,0,1)*(1-0.35*d); 
for rr,s,a in((0.34,0.018,0.045),(0.52,0.012,-0.035),(0.63,0.02,0.05),(0.80,0.016,-0.03),(0.86,0.012,0.05)): c+=a*np.exp(-((d-rr)/s)**2)*(1+0.4*np.sin(3*th+rr*9))
c*=1-0.05*g(n,n,22,11).clip(-1,2)*0.5; c=np.clip(c,0,1)*np.clip((0.97-d)/0.05,0,1); Image.fromarray((np.clip(c/c.max(),0,1)**0.95*255).astype(np.uint8)).convert('RGB').save(D+'Dokular/Fener_Cerezi.png')
h,w=256,1024; y,x=np.mgrid[0:h,0:w]; s=np.exp(-((y/h-0.5)/0.17)**2)*np.clip(np.minimum(x,w-x)/220,0,1); yaz('Serit.png',np.dstack([np.ones((h,w,3)),np.clip(s*0.85,0,1)]))
h,w=300,1100; y,x=np.mgrid[0:h,0:w]; f=g(h,w,5,12)+0.9*g(h,w,22,13)+0.5*g(h,w,1.6,14); m=np.exp(-((y/h-0.5)/0.24)**2-((x/w-0.5)/0.40)**6); a=np.clip((f*0.42+m*2.3-1.45)*1.6,0,1); yaz('Baslik_Leke.png',np.dstack([np.zeros((h,w,1))+0.33,np.zeros((h,w,1))+0.015,np.zeros((h,w,1))+0.012,a*0.92]))
