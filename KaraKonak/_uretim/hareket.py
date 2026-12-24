# -*- coding: utf-8 -*-
"""CMU hareket yakalama (bvh) -> Alkarisi iskeleti. Kuresel donus farklariyla aktarim, dongu kapatma, yerinde yuruyus."""
from insan import *
BV='/home/user/una-dinosauria/cmu-mocap/data'
def bvh(yol,bas=0,son=None,adim=4):
    L=open(yol).read().split('\n'); ad=[];ust=[];of=[];kn=[];yig=[];i=0
    while not L[i].startswith('MOTION'):
        t=L[i].split()
        if t and t[0] in('ROOT','JOINT'): ad.append(t[1]); ust.append(yig[-1] if yig else -1); of.append(None); kn.append([]); son_=len(ad)-1
        elif t and t[0]=='End': ad.append(ad[yig[-1]]+'_son'); ust.append(yig[-1]); of.append(None); kn.append([]); son_=len(ad)-1
        elif t and t[0]=='{': yig.append(son_)
        elif t and t[0]=='}': yig.pop()
        elif t and t[0]=='OFFSET': of[yig[-1]]=[float(x) for x in t[1:4]]
        elif t and t[0]=='CHANNELS': kn[yig[-1]]=t[2:]
        i+=1
    M=np.array([[float(x) for x in l.split()] for l in L[i+3:] if l.strip()]); dt=float(L[i+2].split()[-1]); F=np.vstack([M[:1],M[1+bas:(1+son if son else None):adim]]); n=len(F); R=[None]*len(ad); P=[None]*len(ad); k=0
    for j,a in enumerate(ad):
        r=np.repeat(np.eye(3)[None],n,0); t=np.repeat(np.array(of[j])[None],n,0).copy()
        if kn[j] and len(kn[j])==6: t=F[:,k:k+3].copy()
        for q,c in enumerate(kn[j]):
            if c.endswith('rotation'): x=np.radians(F[:,k+q]); C_,S_=np.cos(x),np.sin(x); o=np.zeros(n); b=np.ones(n); E=dict(X=[b,o,o,o,C_,-S_,o,S_,C_],Y=[C_,o,S_,o,b,o,-S_,o,C_],Z=[C_,-S_,o,S_,C_,o,o,o,b])[c[0]]; r=r@np.stack(E,-1).reshape(n,3,3)
        k+=len(kn[j]); u=ust[j]; R[j]=r if u<0 else R[u]@r; P[j]=t if u<0 else P[u]+np.einsum('nij,nj->ni',R[u],t)
    return {a:(R[j],P[j]) for j,a in enumerate(ad)},dt*adim
C_=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)               # bvh (y yukari, +z on) -> Blender (z yukari, -y on)
ESLE={'kalca':'Hips','bel':'LowerBack','sirt':'Spine','gogus':'Spine1','boyun':'Neck','boyun2':'Neck1','kafa':'Head'}
for t,s in(('_L','Left'),('_R','Right')): ESLE.update({'koprucuk'+t:s+'Shoulder','kol'+t:s+'Arm','onkol'+t:s+'ForeArm','el'+t:s+'Hand','bacak'+t:s+'UpLeg','baldir'+t:s+'Leg','ayak'+t:s+'Foot','parmak'+t:s+'ToeBase'})
UC={'kalca':'LowerBack','bel':'Spine','sirt':'Spine1','gogus':'Neck','boyun':'Neck1','boyun2':'Head','kafa':'Head_son'}
for t,s in(('_L','Left'),('_R','Right')): UC.update({'koprucuk'+t:s+'Arm','kol'+t:s+'ForeArm','onkol'+t:s+'Hand','bacak'+t:s+'Leg','baldir'+t:s+'Foot','ayak'+t:s+'ToeBase'})
def donus(a,b):
    a,b=birim(a),birim(b); v=np.cross(a,b); c=a@b
    if c<-0.9999: return -np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def aktar(K,yol,bas=0,son=None,adim=4):
    """donen: {kemik:(n,3,3) kuresel donus farki (dinlenme durumundan)}, kalca konumu (n,3), hiz"""
    B,dt=bvh(yol,bas,son,adim); D={}; ol=np.linalg.norm(K['bacak_L'][0]-K['ayak_L'][0])/np.linalg.norm(B['LeftUpLeg'][1][0]-B['LeftFoot'][1][0])
    for k,b in ESLE.items():
        if b not in B: continue
        R,P=B[b]; R0=C_@R[0]@C_.T; G=C_@R@C_.T@R0.T; A=np.eye(3)
        if k in UC and UC[k] in B and k[:3] in('kol','onk','bac','bal'): A=donus(K[k][1]-K[k][0],C_@(B[UC[k]][1][0]-P[0]))
        elif k.startswith('el'): y=k[-2:]; A=donus(K['onkol'+y][1]-K['onkol'+y][0],C_@(B[UC['onkol'+y]][1][0]-B[ESLE['onkol'+y]][1][0]))
        elif k.startswith('ayak') or k.startswith('parmak'): A=np.eye(3)
        D[k]=(G@A)[1:]
    H=(C_@(B['Hips'][1]-0).T).T*ol; return D,H[1:]+(K['kalca'][0]-H[0])*[0,0,1],dt
def duzle(D,H,yon=True):
    """ortalama ilerleme yonunu -y yapar, baslangici sifirlar"""
    n=len(H); g=H[-1]-H[0]; a=0.0
    if yon and np.linalg.norm(g[:2])>0.4: a=math.atan2(-g[0],-g[1])*-1; a=-(math.atan2(g[1],g[0])+math.pi/2)
    else: o=D['kalca'].mean(0)@vek(0,-1,0); a=-(math.atan2(o[1],o[0])+math.pi/2)
    Z=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); H=(H-[H[0][0],H[0][1],0])@Z.T; return {k:Z@d for k,d in D.items()},H
def rq(R):
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_matrix(R)
def dongu(D,H,enaz,encok,kar_=10,yerinde=True):
    """en iyi dongu araligini bulur, sonunu basina harmanlar"""
    from scipy.spatial.transform import Slerp,Rotation as Ro
    n=len(H); X=np.concatenate([D[k].reshape(n,9)*(1.6 if k[:3] in('bac','bal') else 1) for k in D],1); V_=np.gradient(X,axis=0)*4; Q=np.concatenate([X,V_],1); eb=(1e9,0,0)
    for i in range(0,n-enaz-kar_,2):
        js=np.arange(i+enaz,min(i+encok,n-kar_)); 
        if len(js): d=np.linalg.norm(Q[js]-Q[i],axis=1); j=int(js[d.argmin()]); eb=min(eb,(float(d.min()),i,j))
    _,i,j=eb; m=j-i; hiz=np.linalg.norm((H[j]-H[i])[:2])/m; g=(H[j]-H[i])*[1,1,0]/m; out={}
    for k,d in D.items():
        a=d[i:j].copy()
        for t in range(kar_): w=0.5-0.5*math.cos(math.pi*(t+1)/(kar_+1)); s=Slerp([0,1],Ro.from_matrix(np.stack([d[j+t],d[i+t]]))); a[t]=s(w).as_matrix()
        out[k]=a
    h=H[i:j]-H[i]*[1,1,0]; h2=H[j:j+kar_]-H[j]*[1,1,0]; h=h-np.outer(np.arange(m),g) if yerinde else h; h2=h2-np.outer(np.arange(kar_),g)
    for t in range(kar_): w=0.5-0.5*math.cos(math.pi*(t+1)/(kar_+1)); h[t]=h2[t]*(1-w)+h[t]*w
    h[:,:2]-=h[:,:2].mean(0); return out,h,hiz,eb
