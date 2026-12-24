# -*- coding: utf-8 -*-
"""MakeHuman (CC0) taban modeli: hedef harmanlama, iskelet sadelestirme, agirliklar, UV uzayinda doku boyama yardimcilari."""
import os,json,math,glob
import numpy as np
from ortak import *
MH='/home/user/makehumancommunity/makehuman/makehuman/data'
_t={}
def temel():
    if 'b' in _t: return _t['b']
    V=[];VT=[];F=[];G={};g=None
    for s in open(MH+'/3dobjs/base.obj'):
        if s.startswith('v '): V.append([float(x) for x in s.split()[1:4]])
        elif s.startswith('vt '): VT.append([float(x) for x in s.split()[1:3]])
        elif s.startswith('g '): g=s.split()[1]; G.setdefault(g,[])
        elif s.startswith('f '): q=[tuple(int(x) for x in a.split('/')[:2]) for a in s.split()[1:]]; G[g].append(len(F)); F.append(([a-1 for a,_ in q],[b-1 for _,b in q]))
    _t['b']=(np.array(V),np.array(VT),F,G); return _t['b']
def hedef(ad):
    if ad not in _t:
        f=[p for p in glob.glob(f'{MH}/targets/**/{ad}.target',recursive=True)]
        if not f: raise KeyError(ad)
        A=np.array([[float(x) for x in s.split()] for s in open(f[0]) if s.strip() and s[0]!='#'],float).reshape(-1,4); _t[ad]=(A[:,0].astype(int),A[:,1:4])
    return _t[ad]
def insan(H):
    """H: {hedef adi: agirlik}; 'lr:' oneki sol+sag uygular. donen: koseler (metre, Blender ekseni: x sag, -y on, z yukari)"""
    V=temel()[0].copy()
    for k,w in H.items():
        for a in ([k[3:].replace('*',s) if '*' in k else s+'-'+k[3:] for s in 'lr'] if k.startswith('lr:') else [k]): i,d=hedef(a); V[i]+=d*w
    return eksen(V)
def eksen(V): V=V*0.1; return np.stack([V[:,0],-V[:,2],V[:,1]],1)
def makro(c='female',yas={'young':1.0},kas='minmuscle',kilo='minweight',boy=('maxheight',0.5),oran=('idealproportions',0.5),irk='caucasian'):
    H={}
    for y,w in yas.items():
        H[f'{irk}-{c}-{y}']=w; H[f'universal-{c}-{y}-{kas}-{kilo}']=w
        for a,b in(boy,oran):
            if b: H[f'{c}-{y}-{kas}-{kilo}-{a}']=w*b
    return H
ISK=None
def iskelet(V):
    """sadelestirilmis kemikler: {ad:(bas,son,ust)}; V tum koseler"""
    global ISK
    s=json.load(open(MH+'/rigs/default.mhskel')); J={k:V[v].mean(0) for k,v in s['joints'].items()}; B=s['bones']; j=lambda b,e:J[B[b][e]]
    K={}; K['kok']=(vek(0,0,0),vek(0,0.0,0.15),None); K['kalca']=(j('spine05','head'),j('spine05','tail'),'kok'); K['bel']=(j('spine04','head'),j('spine03','head'),'kalca'); K['sirt']=(j('spine03','head'),j('spine02','head'),'bel'); K['gogus']=(j('spine02','head'),j('neck01','head'),'sirt'); K['boyun']=(j('neck01','head'),j('neck03','head'),'gogus'); K['boyun2']=(j('neck03','head'),j('head','head'),'boyun'); K['kafa']=(j('head','head'),j('head','tail'),'boyun2'); K['cene']=(j('jaw','head'),j('jaw','tail'),'kafa')
    for t,y in(('L','_L'),('R','_R')):
        K['koprucuk'+y]=(j('clavicle.'+t,'head'),j('clavicle.'+t,'tail'),'gogus'); K['kol'+y]=(j('upperarm01.'+t,'head'),j('lowerarm01.'+t,'head'),'koprucuk'+y); K['onkol'+y]=(j('lowerarm01.'+t,'head'),j('wrist.'+t,'head'),'kol'+y); K['el'+y]=(j('wrist.'+t,'head'),j('finger3-1.'+t,'head'),'onkol'+y)
        for p in range(1,6):
            for q in range(1,4): K[f'p{p}{q}'+y]=(j(f'finger{p}-{q}.{t}','head'),j(f'finger{p}-{q}.{t}','tail'),f'p{p}{q-1}'+y if q>1 else 'el'+y)
        K['bacak'+y]=(j('upperleg01.'+t,'head'),j('lowerleg01.'+t,'head'),'kalca'); K['baldir'+y]=(j('lowerleg01.'+t,'head'),j('foot.'+t,'head'),'bacak'+y); K['ayak'+y]=(j('foot.'+t,'head'),j('toe2-1.'+t,'head'),'baldir'+y); K['parmak'+y]=(j('toe2-1.'+t,'head'),j('toe2-3.'+t,'tail'),'ayak'+y)
    return K
def esle(b):
    """tam iskelet kemigi -> sade kemik"""
    a,_,t=b.partition('.'); y='_'+t if t else ''
    if a.startswith('finger'): return f'p{a[6]}{a[8]}{y}'
    if a.startswith('metacarpal') or a=='wrist': return 'el'+y
    if a.startswith('lowerarm'): return 'onkol'+y
    if a.startswith('upperarm') : return 'kol'+y
    if a.startswith('shoulder') or a=='clavicle': return 'koprucuk'+y
    if a.startswith('upperleg') : return 'bacak'+y
    if a=='pelvis' : return 'kalca'
    if a.startswith('lowerleg'): return 'baldir'+y
    if a=='foot': return 'ayak'+y
    if a.startswith('toe'): return 'parmak'+y
    if a=='breast': return 'gogus'
    if a in('jaw','special04','special03','oris06','oris07','oris05') or a.startswith('tongue'): return 'cene'
    return {'root':'kalca','spine05':'kalca','spine04':'bel','spine03':'sirt','spine02':'gogus','spine01':'gogus','neck01':'boyun','neck02':'boyun','neck03':'boyun2'}.get(a,'kafa')
def agirlik(K):
    """(kose, kemik) agirlik matrisi"""
    W=json.load(open(MH+'/rigs/default_weights.mhw'))['weights']; ad=list(K); ix={a:i for i,a in enumerate(ad)}; M=np.zeros((len(temel()[0]),len(ad)),np.float32)
    for b,L in W.items():
        if L: A=np.array(L); M[A[:,0].astype(int),ix[esle(b)]]+=A[:,1]
    s=M.sum(1,keepdims=True); M/=np.where(s>0,s,1); return M,ad
def grup(ad): return [temel()[2][i] for i in temel()[3][ad]]
def ayikla(F,V,W=None):
    """yuz listesini kendi kose dizisine indirger -> V,F,UVF,W, eski indisler"""
    ks=np.unique(np.concatenate([f for f,_ in F])); y=np.full(len(V),-1); y[ks]=np.arange(len(ks)); return V[ks],[[int(y[i]) for i in f] for f,_ in F],[u for _,u in F],(W[ks] if W is not None else None),ks
def kose_normal(V,F):
    N=np.zeros_like(V)
    for k in(3,4):
        Q=np.array([f for f in F if len(f)==k])
        if len(Q): n=np.cross(V[Q[:,1]]-V[Q[:,0]],V[Q[:,2]]-V[Q[:,0]]) if k==3 else np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]); [np.add.at(N,Q[:,i],n) for i in range(k)]
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def uv_harita(V,F,UVF,VT,n):
    """UV uzayinda konum ve normal haritasi (n x n x 3), maske"""
    P=np.zeros((n,n,3),np.float32); Nn=np.zeros((n,n,3),np.float32); M=np.zeros((n,n),bool); N=kose_normal(V,F)
    for f,u in zip(F,UVF):
        for k in range(1,len(f)-1):
            t=[0,k,k+1]; a=VT[[u[i] for i in t]]*n; a[:,1]=n-a[:,1]; x0,y0=np.floor(a.min(0)-1).astype(int); x1,y1=np.ceil(a.max(0)+1).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,n-1),min(y1,n-1)
            if x1<x0 or y1<y0: continue
            Y,X=np.mgrid[y0:y1+1,x0:x1+1]+0.5; d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
            if abs(d)<1e-9: continue
            w0=((a[1,1]-a[2,1])*(X-a[2,0])+(a[2,0]-a[1,0])*(Y-a[2,1]))/d; w1=((a[2,1]-a[0,1])*(X-a[2,0])+(a[0,0]-a[2,0])*(Y-a[2,1]))/d; w2=1-w0-w1; e=0.8/max(1.0,math.sqrt(abs(d))); ic=(w0>=-e)&(w1>=-e)&(w2>=-e)
            if not ic.any(): continue
            v=[f[i] for i in t]; P[y0:y1+1,x0:x1+1][ic]=(w0[ic][:,None]*V[v[0]]+w1[ic][:,None]*V[v[1]]+w2[ic][:,None]*V[v[2]]); Nn[y0:y1+1,x0:x1+1][ic]=(w0[ic][:,None]*N[v[0]]+w1[ic][:,None]*N[v[1]]+w2[ic][:,None]*N[v[2]]); M[y0:y1+1,x0:x1+1]|=ic
    return P,Nn,M
def tasir(A,M,k=24):
    """maske disina en yakin rengi yayar (dikis izi onleme)"""
    from scipy import ndimage as nd
    d,(i,j)=nd.distance_transform_edt(~M,return_indices=True); return A[i,j]
class Gurultu3:
    """3B dokumsuz gurultu (kafes + kubik ara deger)"""
    def __init__(s,t,n=48): s.r=np.random.default_rng(t).normal(0,1,(n,n,n)).astype(np.float32); s.n=n
    def __call__(s,P,f):
        from scipy import ndimage as nd
        q=P.reshape(-1,3)*f; return nd.map_coordinates(s.r,(q.T)%s.n,order=1,mode='grid-wrap').reshape(P.shape[:-1])
    def fbm(s,P,f,o=5,g=0.55): return sum(s(P+i*7.3,f*2**i)*g**i for i in range(o))/sum(g**(2*i) for i in range(o))**0.5
