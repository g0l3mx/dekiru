# -*- coding: utf-8 -*-
"""Yerlesim denetimi: cakisma, duvar, kapi savrulmasi, yurunebilirlik. python denetle.py ev.pkl [harita.png]"""
import sys,json,pickle,math
import numpy as np
from plan import *
import yerlesim as Y
from scipy import ndimage as nd
def ayak(e,pay=0.0):
    a,b=Y.sinir(e['m']); s=e['s']; t=math.radians(e['yaw']); c,k=math.cos(t),math.sin(t); P=[(a[0]*s[0]-pay,a[1]*s[1]-pay),(b[0]*s[0]+pay,a[1]*s[1]-pay),(b[0]*s[0]+pay,b[1]*s[1]+pay),(a[0]*s[0]-pay,b[1]*s[1]+pay)]
    return np.array([(e['p'][0]+x*c-y*k,e['p'][1]+x*k+y*c) for x,y in P]),(e['p'][2]+a[2]*s[2],e['p'][2]+b[2]*s[2])
def kesis(P,Q):
    """iki disbukey cokgenin en az giris derinligi (<=0 ayrik)"""
    m=1e9
    for A in(P,Q):
        for i in range(len(A)):
            n=A[(i+1)%len(A)]-A[i]; n=np.array([n[1],-n[0]]); n/=np.linalg.norm(n)+1e-12; p,q=P@n,Q@n; m=min(m,min(p.max(),q.max())-max(p.min(),q.min()))
    return m
parca,CARP,L,N=pickle.load(open(sys.argv[1],'rb')); S=[]
K=[e for e in Y.ESYA if e['carp']==1 and e['oda']!='Bahce']; F={id(e):ayak(e) for e in K}
for i,e in enumerate(K):
    P,z=F[id(e)]
    if e['oda'] in ODALAR:
        r=ic(ODALAR[e['oda']]); d=max(r[0]-P[:,0].min(),r[1]-P[:,1].min(),P[:,0].max()-r[2],P[:,1].max()-r[3])
        if d>0.03: S.append(f"DUVAR {e['id']} {d:.2f} m tasiyor")
    for f in K[i+1:]:
        if f['oda']!=e['oda']: continue
        Q,w=F[id(f)]; dz=min(z[1],w[1])-max(z[0],w[0])
        if dz>0.03:
            d=kesis(P,Q)
            if d>0.03 and not(e['m'].startswith(('Yemek','Mutfak_M')) and f['m'].startswith('Sandalye')) and not (f['m'].startswith('Nine') or e['m'].startswith('Nine')): S.append(f"CAKISMA {e['id']} x {f['id']} {d:.2f}")
def yelpaze(l):
    h=np.array([l['x'],l['z']]); u=np.array([l['ux'],l['uz']]); a0=math.atan2(u[1],u[0]); a1=a0-math.radians(l['aci'])*1.0; return h,a0,a1,l['en']
for l in L:
    h,a0,a1,r=yelpaze(l); y0=l['y']
    for e in K:
        P,z=F[id(e)]
        if z[0]>y0+l['boy'] or z[1]<y0+0.05: continue
        for t in np.linspace(0.12,1,9):
            a=a0+(a1-a0)*t; q=h+np.array([math.cos(a),math.sin(a)])*r; n=np.array([-math.sin(a),math.cos(a)])*0.02; s0=h+np.array([math.cos(a),math.sin(a)])*0.06; D=np.array([s0-n,q-n,q+n,s0+n]); d=kesis(P,D)
            if d>0.0: S.append(f"KAPI {l['nesne']} -> {e['id']} (aci %{int(t*100)})"); break
for p in PENCERELER:
    for e in K:
        P,z=F[id(e)]
        if z[1]<p['z']+p['a']+0.05 or z[0]>p['z']+p['u']: continue
        ax=0 if p['d']=='x' else 1; o=1-ax; T=T_DIS/2; ic_=[p['k']+T,p['k']+T+0.35] if p['k']<1 else [p['k']-T-0.35,p['k']-T]; q=np.zeros((4,2)); q[:,ax]=[ic_[0],ic_[1],ic_[1],ic_[0]]; q[:,o]=[p['m']-p['g']/2]*2+[p['m']+p['g']/2]*2
        if kesis(P,q)>0.05: S.append(f"PENCERE {p['ad']} onu: {e['id']}")
# ---- yurunebilirlik: kat basina 5 cm izgara
G=0.05; nx,ny=int(23/G),int(19/G); katlar={'bodrum':-3.4,'zemin':0.0,'ust':4.0,'cati':7.6}; R_=0.27; har={}
def doldur(M,P,v):
    x0,y0=np.floor(P.min(0)/G).astype(int)-1; x1,y1=np.ceil(P.max(0)/G).astype(int)+1; x0,y0=max(0,x0),max(0,y0); X,Y_=np.meshgrid((np.arange(x0,min(nx,x1))+.5)*G,(np.arange(y0,min(ny,y1))+.5)*G,indexing='ij'); ok=np.ones(X.shape,bool)
    for i in range(len(P)): a,b=P[i],P[(i+1)%len(P)]; ok&=((b[0]-a[0])*(Y_-a[1])-(b[1]-a[1])*(X-a[0]))>=-1e-9
    M[x0:x0+X.shape[0],y0:y0+X.shape[1]][ok]=v
kare=lambda x0,y0,x1,y1:np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float)
for k,z in katlar.items():
    M=np.zeros((nx,ny),bool)
    for n,o in ODALAR.items():
        if abs(o['z']-z)<0.01: doldur(M,kare(*ic(o)),True)
    if k=='cati': doldur(M,kare(8.1,1.7,22.3,15.9),True); doldur(M,kare(19.9,12.1,22.3,15.3),False); doldur(M,kare(11.4,11.6,12.6,12.6),False)
    for a in KAPILAR+KEMERLER:
        if abs(a['z']-z)<0.01 and a['tur']!='bosluk': g=a['g']/2-0.02; doldur(M,kare(a['k']-0.22,a['m']-g,a['k']+0.22,a['m']+g) if a['d']=='x' else kare(a['m']-g,a['k']-0.22,a['m']+g,a['k']+0.22),True)
    if k=='zemin': doldur(M,kare(7.6,4.68,9.3,8.9),False); doldur(M,kare(9.3,7.12,10.42,7.24),False); doldur(M,kare(11.14,7.12,11.4,7.24),False); doldur(M,kare(11.28,7.2,11.40,8.9),False)
    sr=dict(bodrum=(13.1,16.32,14.5,17.3),zemin=(13.1,16.3,14.5,17.3),ust=(13.1,11.3,14.5,11.9),cati=(19.9,11.3,22.3,12.1))[k]; doldur(M,kare(*sr),True)
    if k=='zemin': doldur(M,kare(13.1,11.3,14.5,12.0),True)
    if k=='ust': doldur(M,kare(19.9,11.3,20.95,12.1),True)
    for e in Y.ESYA:
        if e['carp']!=1 or e['oda']=='Bahce': continue
        P,w=ayak(e); zz=z if e['oda'] not in OZEL else z
        if w[0]<z+1.7 and w[1]>z+0.16 and abs(Y.ODALAR.get(e['oda'],OZEL.get(e['oda']))['z']-z)<0.01: doldur(M,P,False)
    har[k]=nd.binary_erosion(M,nd.distance_transform_edt(np.ones((13,13)))>=0 if False else np.hypot(*np.mgrid[-6:7,-6:7])*G<=R_,border_value=0),M
bag=[('zemin',(11.25,1.0)),('zemin',(13.8,11.6)),('zemin',(13.8,16.8)),('bodrum',(13.8,16.8)),('ust',(13.8,11.6)),('ust',(14.0,8.0) if False else (13.8,10.1)),('cati',(20.5,11.7))]
E1,_=har['zemin']; lab={k:nd.label(h[0])[0] for k,h in har.items()}
def et(k,p): i,j=int(p[0]/G),int(p[1]/G); w=lab[k][max(0,i-4):i+5,max(0,j-4):j+5]; w=w[w>0]; return int(np.bincount(w).argmax()) if len(w) else 0
ana={'zemin':et('zemin',(11.25,1.2)),'bodrum':et('bodrum',(13.8,16.85)),'ust':et('ust',(10,10.1)),'cati':et('cati',(18.5,9.5))}
for ad,o in ODALAR.items():
    k=[q for q,z in katlar.items() if abs(z-o['z'])<0.01][0]; r=ic(o); w=lab[k][int(r[0]/G):int(r[2]/G),int(r[1]/G):int(r[3]/G)]; oran=(w==ana[k]).mean(); 
    if oran<0.12: S.append(f'ULASIM {ad}: alanin yalniz %{100*oran:.0f} i ana bolgeye bagli')
for a in KAPILAR:
    k=[q for q,z in katlar.items() if abs(z-a['z'])<0.01][0]
    if a['ad'] in('DisKapi','ArkaKapi','UstKoridor_Cati','Koridor_Bodrum','Servis_UstKoridor'): continue
    for s_ in(-0.42,0.42): p=(a['k']+s_,a['m']) if a['d']=='x' else (a['m'],a['k']+s_); (S.append(f"ULASIM kapi {a['ad']} {s_:+} tarafi kapali") if et(k,p)!=ana[k] else None)
for e in Y.ESYA:
    if e.get('tur') or e.get('sakla'):
        if e['oda'] in('Bahce',) : continue
        z=(ODALAR.get(e['oda']) or OZEL[e['oda']])['z']; k=[q for q,v in katlar.items() if abs(v-z)<0.01][0]; I,J=np.nonzero(lab[k]==ana[k]); d=np.hypot((I+.5)*G-e['p'][0],(J+.5)*G-e['p'][1]).min()
        if d>(1.25 if not e.get('sakla') else 1.0): S.append(f"UZAK {e['id']} en yakin yurunebilir nokta {d:.2f} m")
# ---- her oyunda degisen yerler: yuzeyin icinde mi, baska esyayla cakisiyor mu, uzanilabiliyor mu
NK=Y.NOKTA; FN=[ayak(n) for n in NK]; HE=[(e,ayak(e)) for e in Y.ESYA if e['oda']!='Bahce']
for i,n in enumerate(NK):
    P,z=FN[i]; ad=f"{n['hedef']}/{n['ad'] or n['ust'] or 'yer'}"; ayni={e['id'] for e in Y.ESYA if abs(e['p'][0]-n['p'][0])+abs(e['p'][1]-n['p'][1])+abs(e['p'][2]-n['p'][2])<1e-6}
    if n.get('yerel'):
        e=next(e for e in Y.ESYA if e['id']==n['ust']); L_=sorted([r for r in Y.Y_[e['m']] if r[5]>=n['enaz']],key=lambda r:-r[0])[n['sira']]; dx,dy=n['yerel']
        if not(L_[1]*e['s'][0]+0.02<dx<L_[2]*e['s'][0]-0.02 and L_[3]*e['s'][1]+0.015<dy<L_[4]*e['s'][1]-0.015): S.append(f"NOKTA {ad} yuzeyin kenarinda/disinda {n['yerel']} {L_[1:5]}")
    for e,(Q,w) in ([] if n.get('asil') else HE):
        if e['id'] in ayni or e['id']==n['ust'] or e['oda']!=n['oda'] or e['m'].startswith(('Ag_','Perde')): continue
        if min(z[1],w[1])-max(z[0],w[0])>0.004 and kesis(P,Q)>0.004: S.append(f"NOKTA {ad} x {e['id']} {kesis(P,Q):.3f}")
    for j in range(i):
        Q,w=FN[j]
        if NK[j]['oda']==n['oda'] and NK[j]['hedef']!=n['hedef'] and min(z[1],w[1])-max(z[0],w[0])>0.004 and kesis(P,Q)>0.004: S.append(f"NOKTA {ad} x nokta {NK[j]['hedef']}/{NK[j]['ad']} {kesis(P,Q):.3f}")
    zk=(ODALAR.get(n['oda']) or OZEL[n['oda']])['z']; k=[q for q,v in katlar.items() if abs(v-zk)<0.01][0]; I,J=np.nonzero(lab[k]==ana[k]); d=np.hypot((I+.5)*G-n['p'][0],(J+.5)*G-n['p'][1]).min()
    if d>1.15: S.append(f"NOKTA {ad} uzak {d:.2f} m")
print('\n'.join(sorted(set(S)))); print(len(set(S)),'sorun')
if len(sys.argv)>2:
    from PIL import Image,ImageDraw
    O_=20; W=Image.new('RGB',(int(23*O_*2),int(18.5*O_*2)),(20,20,24)); d=ImageDraw.Draw(W)
    for n,(k,z) in enumerate(katlar.items()):
        ox,oy=(n%2)*23*O_,(n//2)*int(18.5*O_); im=Image.fromarray(np.where(lab[k]==ana[k],90,np.where(har[k][1],50,18)).astype(np.uint8).T[::-1]).resize((int(nx*G*O_),int(ny*G*O_))); W.paste(im.convert('RGB').crop((0,int(0.5*O_),int(23*O_),int(19*O_))),(ox,oy)); f=lambda x,y:(ox+x*O_,oy+(18.5-y)*O_)
        for e in Y.ESYA:
            if e['oda'] in ODALAR and abs(ODALAR[e['oda']]['z']-z)<0.01 or (k=='cati' and e['oda']=='CatiArasi'): P,w=ayak(e); d.polygon([f(*p) for p in P],outline=(255,170,70) if e['carp'] else (90,140,90)); t=e['yaw']; c=P.mean(0); d.line([f(*c),f(c[0]+0.35*math.sin(math.radians(t)),c[1]-0.35*math.cos(math.radians(t)))],fill=(255,90,90)) if e['carp'] else None
        for l in L:
            if abs(l['y']-z)<0.01: h,a0,a1,r=yelpaze(l); d.line([f(*h),f(h[0]+r*math.cos(a1),h[1]+r*math.sin(a1))],fill=(90,200,255),width=2)
        d.text((ox+4,oy+2),k,fill=(255,255,0))
    W.save(sys.argv[2])
