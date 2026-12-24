# -*- coding: utf-8 -*-
"""Ters yuz onarimi: disaridan isin atilir; parca cogunlukla arkadan gorunuyorsa cevrilir, iki taraftan gorunen acik yuzeylere arka yuz eklenir."""
import json,os
from ortak import *
_iki=None
def ciftler(V,F):
    """ayni yerde en az iki yuz varsa (cift tarafli yuzey) True"""
    from collections import defaultdict
    G=defaultdict(list); W=np.round(np.asarray(V)*20000).astype(np.int64)
    for i,f in enumerate(F): G[tuple(sorted(map(tuple,W[f])))].append(i)
    c=np.zeros(len(F),bool)
    for g in G.values():
        if len(g)>1: c[g]=True
    return c
def iki_yuzlu():
    global _iki
    if _iki is None: J=json.load(open(U+'/malzemeler.json')); _iki={k for k,v in J.items() if v.get('iki')}
    return _iki
def onar(L,yon=46,isin=650):
    """L: [(ad,Orgu,kayma)]; Orgu'lari yerinde duzeltir. donen: (cevrilen, eklenen) parca sayisi"""
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    IK=iki_yuzlu(); D=[]; V=[];F=[];sah=[]; n=0
    for p,(a,o,k) in enumerate(L):
        v,l,t,uv,m=o.diz(); b=np.r_[0,np.cumsum(t)]; fid=np.repeat(np.arange(len(t)),t); g=coo_matrix((np.ones(len(l)),(fid,l)),shape=(len(t),len(v))).tocsr(); _,kv=cc(coo_matrix((np.ones(len(l)),(l,l[b[fid]])),shape=(len(v),len(v))),directed=False); D.append(dict(v=v,l=l,t=t,uv=uv,m=m,b=b,kom=kv[l[b[:-1]]],muaf=np.array([x in IK for x in o.mat])[m])); V.append(v+np.asarray(k,float)); F+=[ (l[b[i]:b[i+1]]+n).tolist() for i in range(len(t))]; sah+=[(p,i) for i in range(len(t))]; n+=len(v)
    V=np.concatenate(V); CF=ciftler(V,F); j_=0
    for d in D: d['muaf']=d['muaf']|CF[j_:j_+len(d['t'])]; j_+=len(d['t'])
    B=BVHTree.FromPolygons([Vector(x) for x in V],F); lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; R=np.linalg.norm(hi-lo)/2+0.03; r=np.random.default_rng(1); fr=[np.zeros(len(d['t'])) for d in D]; bk=[np.zeros(len(d['t'])) for d in D]
    for i in range(yon):
        z=1-2*(i+0.5)/yon; q=2.39996*i; d=vek(math.sqrt(1-z*z)*math.cos(q),math.sqrt(1-z*z)*math.sin(q),z); u=birim(np.cross(d,[0,0,1] if abs(z)<0.9 else [1,0,0])); w=np.cross(d,u); dv=Vector(d)
        for s,t in r.uniform(-1,1,(isin,2)):
            h=B.ray_cast(Vector(c-d*R*2+u*s*R+w*t*R),dv)
            if h[0] is not None: p,j=sah[h[2]]; x=h[1].dot(dv); (bk if x>0.02 else fr)[p][j]+=abs(x)>0.02
    cev=ek=0
    for p,(a,o,k) in enumerate(L):
        d=D[p]; nk=d['kom'].max()+1; f_=np.bincount(d['kom'],fr[p],nk); b_=np.bincount(d['kom'],bk[p]*~d['muaf'],nk); ters=b_>f_; cift=(np.where(ters,f_,b_)>=2)&(np.where(ters,f_,b_)>0.03*(f_+b_)); 
        if not ters.any() and not cift.any(): continue
        cev+=int(ters.sum()); ek+=int(cift.sum()); nl=[];nt=[];nu=[];nm=[]; ty=ters[d['kom']]&~d['muaf']; cy=cift[d['kom']]&~d['muaf']
        for i in range(len(d['t'])):
            s=slice(d['b'][i],d['b'][i+1]); x,y=d['l'][s],d['uv'][s]; T=[ty[i]]+([not ty[i]] if cy[i] else [])
            for q in T: nl.append(x[::-1] if q else x); nu.append(y[::-1] if q else y); nt.append(len(x)); nm.append(d['m'][i])
        o.V=[d['v']]; o.L=[np.concatenate(nl)]; o.T=[np.array(nt)]; o.UV=[np.concatenate(nu)]; o.M=[np.array(nm)]
        # arka kopya ayni koseleri paylasirsa normal ortalamasi bozulur: kopyaya ayri kose ver
        if cy.any():
            v=d['v']; L_=o.L[0]; T_=o.T[0]; b=np.r_[0,np.cumsum(T_)]; kop=np.zeros(len(T_),bool); j=0
            for i in range(len(d['t'])):
                j+=1
                if cy[i]: kop[j]=True; j+=1
            mk=np.repeat(kop,T_); L_=L_.copy(); L_[mk]+=len(v); o.V=[np.concatenate([v,v])]; o.L=[L_]; o.n=2*len(v)
    return cev,ek
