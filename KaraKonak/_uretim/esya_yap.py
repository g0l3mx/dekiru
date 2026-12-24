# -*- coding: utf-8 -*-
"""Tum elde modellenmis esyalari FBX olarak yazar + esya.json (olculer, alev/ampul noktalari). python esya_yap.py [ad ...]"""
import sys,json,glob
from ortak import *
import multiprocessing as mp
MOD=['esya1','esya2','esya3']
def hepsi():
    import importlib; E={}
    for m in MOD:
        if os.path.exists(f'{U}/{m}.py'): q=importlib.import_module(m); E.update({a:(q,f) for a,f in q.E.items()})
    return E
def yap(adlar):
    import esya1; E=hepsi(); R={}
    for ad in adlar:
        q,f=E[ad]; esya1.ALEV.clear(); esya1.AMPUL.clear()
        try: r=f()
        except Exception as h: import traceback; print('HATA',ad,repr(h)[:200],[t.lineno for t in traceback.extract_tb(h.__traceback__)],flush=True); continue
        L=r if isinstance(r,list) else [(ad,r,(0,0,0))]; temizle(); from onar import onar; onar(L); onar(L); N=[]; lo,hi=np.full(3,1e9),np.full(3,-1e9)
        for i,(a,o,k) in enumerate(L):
            ob=nesne(ad if i==0 else a,o); ob.location=k; N.append(ob); s=o.sinir(); lo=np.minimum(lo,s[0]+np.array(k)); hi=np.maximum(hi,s[1]+np.array(k))
        kl=f'{A_}/Modeller/'+('Tablo' if ad.startswith('Tablo_') else 'Esya'); os.makedirs(kl,exist_ok=True); fbx(f'{kl}/{ad}.fbx',N); R[ad]=dict(min=[round(float(x),3) for x in lo],max=[round(float(x),3) for x in hi],ucgen=sum(o.ucgen() for _,o,_ in L),parca=[a for a,_,_ in L[1:]],alev=[[round(float(x),4) for x in p] for p in esya1.ALEV],ampul=[[round(float(x),4) for x in p] for p in esya1.AMPUL],mal=sorted({m for _,o,_ in L for m in o.mat}))
    return R
A_=os.path.dirname(U)+'/Assets'
if __name__=='__main__':
    yol0=list(sys.path); ad=sys.argv[1:] or list(hepsi()); sys.path[:]=yol0; n=4;   # bpy sys.path'i degistirir, alt surecler bozulmasin
    ag=[a for a in ad if a.startswith('Ortulu')]; ad=[a for a in ad if a not in ag]; g=[ag[i::n]+ad[i::n] for i in range(n)]
    with mp.get_context('spawn').Pool(n) as p: S=p.map(yap,g)
    f=U+'/esya.json'; J=json.load(open(f)) if os.path.exists(f) else {}; [J.update(s) for s in S]; json.dump(J,open(f,'w'),indent=0,ensure_ascii=False); mal=json.load(open(U+'/malzemeler.json')); print(len(J),'esya,',sum(j['ucgen'] for j in J.values()),'ucgen; eksik malzeme:',sorted({m for j in J.values() for m in j['mal'] if m not in mal}))
