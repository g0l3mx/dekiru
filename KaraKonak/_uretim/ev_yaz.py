# -*- coding: utf-8 -*-
"""Evi, kapilari, carpisma agini, bahceyi, halilari ve olcu modelini FBX + JSON olarak yazar. python ev_yaz.py ev.pkl"""
import sys,json,pickle
from ortak import *
import yerlesim as Y
A_=os.path.dirname(U)+'/Assets'; M=A_+'/Modeller/Ev'
def arazi():
    o=Orgu(3); e=lambda a,b,s0,s1:np.unique(np.round(np.r_[np.arange(a,b+1e-6,s0)],4)); xs=np.unique(np.r_[np.arange(-62,-16,3.0),np.arange(-16,39,0.75),np.arange(39,86,3.0)]); ys=np.unique(np.r_[np.arange(-52,-21,3.0),np.arange(-21,32,0.75),np.arange(32,72,3.0)]); X,Y2=np.meshgrid(xs,ys); Z=Y.arazi(X,Y2); P=np.stack([X,Y2,Z],-1); ic_=(X[:-1,:-1]>0.2)&(X[1:,1:]<22.3)&(Y2[:-1,:-1]>0.2)&(Y2[1:,1:]<17.3); n=len(xs); i=(np.arange(len(ys)-1)[:,None]*n+np.arange(n-1)[None,:])[~ic_]; F=np.stack([i,i+1,i+n+1,i+n],1); uv=np.stack([X/2.2,Y2/2.2],-1).reshape(-1,2); o.ekle(P.reshape(-1,3),F,uv[F].reshape(-1,2),'B_Cim'); return o
def yol(y1):
    o=Orgu(4); r=np.random.default_rng(6); y=Y.KAPIY-3.0
    while y<y1:
        x=11.25+0.9*math.sin(min(y,0)*0.16); s=-0.85
        while s<0.75:
            w=r.uniform(0.34,0.62); d=r.uniform(0.36,0.52); cx,cy=x+s+w/2,y+0.25+r.uniform(-.04,.04); z=float(Y.arazi(cx,cy)); o.kutu((cx,cy,z+0.0),(w-0.05,d,0.075),'Z_Tas',0.012,D4(r.uniform(-7,7),r.uniform(-1.6,1.6),r.uniform(-1.6,1.6))); s+=w
        y+=0.55
    return o
def hali(ad,L,B,t):
    """ince, hafif dalgali hali; ust yuz tam doku, kenar koyu"""
    o=Orgu(t); r=np.random.default_rng(t); nx,ny=max(8,int(L/0.12)),max(6,int(B/0.12)); u,v=np.linspace(0,1,nx+1),np.linspace(0,1,ny+1); X,Q=np.meshgrid(u,v); a=[r.uniform(0,6.28) for _ in range(6)]; Z=0.007+0.0022*(np.sin(X*L*2.1+a[0])*np.sin(Q*B*2.6+a[1])+np.sin(X*L*4.7+Q*B*3.1+a[2])); 
    k=t%4; d=np.hypot((X-(k%2))*L,(Q-(k//2))*B); Z+=0.055*np.clip(1-d/0.34,0,1)**2*(t%3==0); P=np.stack([(X-0.5)*L+0.006*np.sin(Q*B*5+a[3]),(Q-0.5)*B+0.006*np.sin(X*L*4+a[4]),Z],-1); o.izgara(P,ad,uv=np.stack([X,Q],-1)); alt=P*[1,1,0]+[0,0,0.0005]
    for i0,ek in(((0,slice(None)),0),((-1,slice(None)),1),((slice(None),0),1),((slice(None),-1),0)): p,q=P[i0],alt[i0]; g=np.stack([q,p] if ek==0 else [p,q]); w=np.stack([np.stack([X[i0],Q[i0]],-1)]*2)*0.98+0.01; o.izgara(g,ad,uv=w)
    return o
if __name__=='__main__':
    parca,CARP,L,N=pickle.load(open(sys.argv[1],'rb')); os.makedirs(M,exist_ok=True); isler=sys.argv[2:] or ['ev','kapi','carp','hali','bahce','olcu']; T=[]
    if 'ev' in isler: temizle(); fbx(M+'/Ev.fbx',[nesne(a,o) for a,o in parca.items() if o.V]); T.append(('ev',sum(o.ucgen() for o in parca.values())))
    if 'kapi' in isler: temizle(); fbx(M+'/Kapilar.fbx',[nesne(a,o) for a,o,h in N]); json.dump(dict(kapilar=L),open(A_+'/Veri/kapilar.json','w'),ensure_ascii=False,separators=(',',':')); T.append(('kapi',len(N)))
    if 'carp' in isler: temizle(); fbx(M+'/EvCarpisma.fbx',[nesne('EvCarpisma',CARP)]); T.append(('carp',CARP.ucgen()))
    if 'hali' in isler: temizle(); fbx(M+'/Halilar.fbx',[nesne(f'Hali_{i}',hali(h['ad'],h['en'],h['boy'],i)) for i,h in enumerate(Y.HALI)]); T.append(('hali',len(Y.HALI)))
    if 'bahce' in isler: temizle(); a=arazi(); y=yol(-4.6); fbx(M+'/Bahce.fbx',[nesne('Arazi',a),nesne('Yol',y)]); T.append(('bahce',a.ucgen()+y.ucgen()))
    if 'olcu' in isler:
        temizle(); o=Orgu(1); o.ekle([(0,0,0),(1,0,0),(0,2,0),(0,0,3)],[[0,1,2],[0,1,3]],[(0,0)]*6,'Siyah'); fbx(M+'/Olcu.fbx',[nesne('Olcu',o)]); T.append(('olcu',1))
    print(T)
