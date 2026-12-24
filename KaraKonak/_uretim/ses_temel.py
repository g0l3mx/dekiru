# -*- coding: utf-8 -*-
"""Ses araclari: kayit okuma (CC0 freesound kayitlari), suzgec, yanki, perde, dongu, yazma"""
import os,json,math,numpy as np,soundfile as sf
from scipy import signal as sg, ndimage as nd
SR=44100; K_='/home/user/karolpiczak/esc-50/audio/'; U=os.path.dirname(os.path.abspath(__file__)); C_=os.path.dirname(U)+'/Assets/Resources/Sesler'; KUL=set()
def R(t): return np.random.default_rng(t)
def E(ad,bas=0,son=None,kirp=0.004):
    KUL.add(ad); x,sr=sf.read(K_+ad+'.wav'); x=x if x.ndim==1 else x.mean(1); x=x[int(bas*sr):int(son*sr) if son else None]
    if kirp: n=np.nonzero(np.abs(x)>kirp)[0]; x=x[n[0]:n[-1]+1] if len(n) else x
    return x/(np.abs(x).max()+1e-9)
def alt(x,f,n=2): return sg.sosfilt(sg.butter(n,min(f,SR*0.45),'low',fs=SR,output='sos'),x,axis=0)
def ustu(x,f,n=2): return sg.sosfilt(sg.butter(n,f,'high',fs=SR,output='sos'),x,axis=0)
def bant(x,a,b,n=2): return sg.sosfilt(sg.butter(n,[a,min(b,SR*0.45)],'band',fs=SR,output='sos'),x,axis=0)
def cin(x,f,q): b,a=sg.iirpeak(f,q,SR); return sg.lfilter(b,a,x)
def perde(x,k):
    """hizla birlikte perde: k<1 kalin ve uzun"""
    n=int(len(x)/k); return np.interp(np.arange(n)*k,np.arange(len(x)),x)
def uzat(x,k,g=0.09,t=0):
    """taneli uzatma (perde degismez)"""
    n=int(g*SR); h=n//4; w=np.hanning(n); L=int(len(x)*k); y=np.zeros(L+n); r=R(t)
    for i in range(0,L,h): p=int(np.clip(i/k+r.normal(0,n*0.12),0,max(0,len(x)-n-1))); s=x[p:p+n]; y[i:i+len(s)]+=s*w[:len(s)]
    return y[:L]
def zarf(n,a=0.005,s=0.05,g=1.0): e=np.ones(n); a,s=min(n//2,int(a*SR)),min(n//2,int(s*SR)); e[:a]*=np.linspace(0,1,a)**g if a else 1; e[n-s:]*=np.linspace(1,0,s)**1.5 if s else 1; return e
def son(t,tau): return np.exp(-t/tau)
def zmn(s): return np.arange(int(s*SR))/SR
def gur(s,t=0): return R(t).normal(0,1,int(s*SR))
def pembe(s,t=0): X=np.fft.rfft(gur(s,t)); f=np.arange(len(X))+1.0; x=np.fft.irfft(X/np.sqrt(f),int(s*SR)); return x/x.std()
def kahve(s,t=0): X=np.fft.rfft(gur(s,t)); f=np.arange(len(X))+8.0; x=np.fft.irfft(X/f,int(s*SR)); return x/x.std()
def yanki(x,sure=1.6,oran=0.3,koyu=3200,on=0.012,t=1,stereo=False):
    """ustel sonen gurultu tepkisi ile oda yankisi"""
    n=int(sure*1.2*SR); m=1 if not stereo else 2; T=np.arange(n)/SR; Y=[]
    x2=x if x.ndim==2 else np.stack([x]*m,1); 
    for k in range(m):
        ir=R(t+k).normal(0,1,n)*np.exp(-6.9*T/sure); ir=alt(ir,koyu,1)*0.75+alt(ir,koyu*0.35,1)*0.5*np.exp(-T/sure); ir=np.r_[np.zeros(int(on*SR)),ir]; ir/=np.sqrt((ir**2).sum()); y=sg.fftconvolve(np.r_[x2[:,min(k,x2.shape[1]-1)],np.zeros(n)],ir)[:len(x2)+n]; Y.append(y)
    Y=np.stack(Y,1); q=np.vstack([x2,np.zeros((n,x2.shape[1]))]); q=q if q.shape[1]==m else np.repeat(q,m,1); o=q*(1-oran)+Y*oran*1.6; return o if stereo else o[:,0]
def doy(x,g): return np.tanh(x*g)/np.tanh(g)
def kat(*L):
    """[(ses,baslangic sn,guc)] toplar"""
    n=max(int(b*SR)+len(x) for x,b,g in L); st=max((x.ndim for x,_,_ in L)); y=np.zeros((n,2) if st==2 else n)
    for x,b,g in L: i=int(b*SR); q=x*g; q=np.stack([q,q],1) if st==2 and q.ndim==1 else q; y[i:i+len(x)]+=q
    return y
def pan(x,p): a=(p+1)*math.pi/4; return np.stack([x*math.cos(a),x*math.sin(a)],1)*1.25
def dongu(x,f=2.0):
    """bas ile sonu capraz gecirir: kesintisiz dongu"""
    n=int(f*SR); w=np.sqrt(np.linspace(0,1,n)); w=w[:,None] if x.ndim==2 else w; v=np.sqrt(np.linspace(1,0,n)); v=v[:,None] if x.ndim==2 else v; y=x[:-n].copy(); y[:n]=x[:n]*w+x[-n:]*v; return y
def doldur(x,s,f=1.0,t=0):
    """kisa kaydi rastgele parcalarla s saniyeye uzatir"""
    r=R(t); n=int(s*SR); y=np.zeros(n+SR*8); i=0; k=int(f*SR); w=np.linspace(0,1,k)
    while i<n:
        L=min(len(x),int(r.uniform(2.6,4.6)*SR)); a=int(r.integers(0,max(1,len(x)-L))); p=x[a:a+L].copy(); m=min(k,len(p)//2); p[:m]*=np.sqrt(np.linspace(0,1,m)); p[-m:]*=np.sqrt(np.linspace(1,0,m)); y[i:i+len(p)]+=p; i+=len(p)-m
    return y[:n]
def rms(x): return np.sqrt((x**2).mean())
def yaz(ad,x,tepe=0.89,guc=None,kal=0.5):
    """guc: hedef rms (dB); tepe siniri"""
    x=np.nan_to_num(np.asarray(x,float)); x=x-x.mean(0); 
    if guc is not None:
        e=np.abs(x) if x.ndim==1 else np.abs(x).max(1); ak=e>0.02*e.max(); q=rms(x[ak]) if ak.any() else 1; x=x*10**(guc/20)/(q+1e-9); m=np.abs(x).max(); x=np.tanh(x/m*1.0*max(1,m/tepe))*tepe if m>tepe else x
    else: x=x/(np.abs(x).max()+1e-9)*tepe
    os.makedirs(C_,exist_ok=True); f=f'{C_}/{ad}.ogg'
    with sf.SoundFile(f,'w',SR,1 if x.ndim==1 else 2,format='OGG',subtype='VORBIS',compression_level=1-kal) as h:
        for i in range(0,len(x),SR*4): h.write(x[i:i+SR*4])
    return len(x)/SR
def vurumlar(x,esik=0.18,ara=0.22,uz=0.34,on=0.012):
    """kayittaki tek tek darbeleri (adim, tik) ayirir"""
    e=np.sqrt(nd.uniform_filter1d(x**2,int(0.012*SR))); th=esik*np.percentile(e,99.7); L=[];i=0
    while i<len(e):
        if e[i]>th and (i<int(0.02*SR) or e[max(0,i-int(0.02*SR))]<e[i]*0.7): a=max(0,i-int(on*SR)); p=x[a:a+int(uz*SR)].copy(); p*=zarf(len(p),0.004,uz*0.45); L.append((float(np.abs(p).max()),p)); i+=int(ara*SR)
        else: i+=64
    return [p/(np.abs(p).max()+1e-9) for q,p in L if q>0.12]
def metal(s,F,tau,t=0,eg=None):
    T=zmn(s); r=R(t); return sum(a*np.sin(2*np.pi*f*T+r.random()*6)*np.exp(-T/(tau*(F[0]/f)**0.5)) for f,a in zip(F,eg or [1/(i+1)**0.6 for i in range(len(F))]))
def gum(s=0.6,f0=90,f1=42,tau=0.13,t=0,g=0.35): T=zmn(s); ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-T/0.035))/SR; return np.sin(ph)*np.exp(-T/tau)+g*alt(gur(s,t),900)*np.exp(-T/0.03)
def formant(kay,F,B=None,G=None): 
    y=0
    for i,f in enumerate(F): b=(B or [90,110,160,220,300])[i]; r=math.exp(-math.pi*b/SR); a=[1,-2*r*math.cos(2*math.pi*f/SR),r*r]; y=y+sg.lfilter([1-r],a,kay)*(G or [1,0.7,0.45,0.3,0.2])[i]
    return y
def girtlak(f0,jit=0.01,t=0,yum=0.6,purz=0.0):
    """f0 (ornek basina Hz) -> girtlak kaynagi; purz: alt harmonik puruz"""
    r=R(t); n=len(f0); j=nd.gaussian_filter1d(r.normal(0,1,n),SR*0.004); j/=j.std()+1e-9; p=np.cumsum(f0*(1+jit*j))/SR; q=p%1; s=np.where(q<yum,0.5*(1-np.cos(np.pi*q/yum)),np.cos(np.pi*(q-yum)/(2*(1-yum)+1e-9)).clip(0)); s=np.diff(s,prepend=s[0]); s/=np.abs(s).max()+1e-9
    if purz: s=s*(1-purz+purz*(np.sin(np.pi*p)>0)*1.6)*(1+purz*0.8*alt(r.normal(0,1,n),70)/0.05*0.05)
    return s
