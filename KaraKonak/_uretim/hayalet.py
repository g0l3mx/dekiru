# -*- coding: utf-8 -*-
"""Alkarisi: beden, elbise (kumas simulasyonu), sac kartlari, pence, goz, dis; iskelet + agirlik + sekil anahtarlari. Cikti: karakter.pkl"""
import sys,pickle
from hayalet_bicim import *
from doku_ortak import gurultu,yumusak,renk,srgb,kar,bulanik,normal
from doku_ozel import ham
import bpy
from scipy import ndimage as nd
from scipy.spatial import cKDTree
OL=0.872; n_=2048
HB=dict(H); HB['head-scale-vert-incr']=0.28; H.update(HB)
BG=np.unique(np.concatenate([f for f,_ in grup('body')])); TAB=bicim()[BG][:,2].min()
def yer(V): V=(V-[0,0,TAB])*OL; return V
goz_ix={s:np.unique(np.concatenate([f for f,_ in grup(f'helper-{s}-eye')])) for s in 'lr'}
def yontma(V0):
    """goz cukurlarini derinlestir, alt ceneyi incelt"""
    V=V0.copy(); 
    for s in 'lr':
        c=V0[goz_ix[s]].mean(0); d=V[BG]-(c+[0,-0.012,0]); r=np.linalg.norm(d*[1.0,0.8,1.15],axis=1); w=np.exp(-((r-0.030)/0.014)**2)*(V[BG][:,1]<c[1]+0.02); k=V[BG]; k[:,1]+=0.0085*w; V[BG]=k
    return V
def ciglik(V0):
    """insan ustu ciglik: cene asagi uzar, agiz yirtilir"""
    V=yer(yontma_ham({'mouth-open':1.15,'mouth-retraction':0.35,'mouth-lowerlip-height-incr':0.5,'mouth-scale-horiz-incr':-0.45,'chin-jaw-drop-incr':1.6,'eye-left-opened-up':1.1,'eye-right-opened-up':1.1,'eyebrows-left-inner-up':1.0,'eyebrows-right-inner-up':1.0,'nose-compression':0.5}))
    zm=AGIZ[2]; k=V.copy(); q=(V[:,2]<zm+0.004)&(V[:,2]>zm-0.16)&(V[:,1]<KF['kafa'][0][1]+0.03)&(np.abs(V[:,0])<0.09); u=np.clip((zm+0.004-V[:,2])/0.05,0,1); a=u*u*(3-2*u); t=np.clip((V[:,2]-(zm-0.16))/0.055,0,1); a*=t*t*(3-2*t); k[q,2]-=0.052*a[q]; k[q,1]+=0.010*a[q]; k[q,0]*=(1-0.10*a[q]); return k
def yontma_ham(ek=None): return yontma(bicim(ek))
V=yer(yontma_ham()); KF=iskelet(V); GOZ={s:V[goz_ix[s]].mean(0) for s in 'lr'}; UD=np.unique(np.concatenate([f for f,_ in grup('helper-upper-teeth')])); LD=np.unique(np.concatenate([f for f,_ in grup('helper-lower-teeth')])); AGIZ=(V[UD].mean(0)+V[LD].mean(0))/2; CV=ciglik(V)
W,KAD=agirlik(KF); BOY=V[BG][:,2].max()
def kapali():
    k=yer(yontma_ham({'eye-left-closure':0.75,'eye-right-closure':0.75})); return k
GK=kapali()
P={}                                       # parca: ad -> dict(V,F,UV,mat,W,C(ciglik),K(goz kisik))
def govde():
    F=grup('body'); zb=KF['kalca'][0][2]; E_=lambda f:V[f].mean(0); bz=KF['bacak_L'][1][2]; ko=[KF['kol_L'],KF['kol_R']]; tut=[]
    for f,u in F:
        c=E_(f); w=W[f].mean(0); d={a:w[KAD.index(a)] for a in('gogus','sirt','bel','kalca','bacak_L','bacak_R','baldir_L','baldir_R','kol_L','kol_R','koprucuk_L','koprucuk_R')}
        ort=d['sirt']+d['bel']+d['kalca']>0.5 or (d['gogus']>0.6 and c[2]<KF['boyun'][0][2]-0.13) or ((d['bacak_L']+d['bacak_R'])>0.5 and c[2]>bz+0.05)
        if not ort: tut.append((f,u))
    v,f,u,w,k=ayikla(tut,V,W); P['Beden']=dict(V=v,F=f,UV=[[VT[i] for i in q] for q in u],mat='Hayalet_Deri',W=w,C=CV[k],K=GK[k])
VT=temel()[1]
def deri():
    F=grup('body'); PO,Nn,M=uv_harita(V,[f for f,_ in F],[u for _,u in F],VT,n_); g=Gurultu3(5); g2=Gurultu3(6); a=g.fbm(PO,9,5); b=g2.fbm(PO,28,4); c=g.fbm(PO,140,3); damar=np.maximum(0,1-np.abs(g2.fbm(PO+0.02*np.stack([a,b,a],-1),15,3))*9)**1.5; damar2=np.maximum(0,1-np.abs(g.fbm(PO+3.1,34,2))*8)**1.6
    R=np.ones((n_,n_,3),np.float32)*renk('#8f8a80'); R=kar(R,renk('#6d6570'),yumusak(a,-0.2,1.6)*0.75); R=kar(R,renk('#a89d8a'),yumusak(b,0.3,1.8)*0.45); R=kar(R,renk('#4a3f52'),damar*0.62*yumusak(a,-1.2,0.8)); R=kar(R,renk('#5a4a55'),damar2*0.30)
    top=PO[...,2]; kafa=yumusak(top,KF['boyun2'][0][2]-0.02,KF['boyun2'][0][2]+0.05); dg=np.min([np.linalg.norm((PO-(GOZ[s]+[0,-0.01,-0.004]))*[0.80,0.6,1.0],axis=-1) for s in 'lr'],0); cuk=np.exp(-(dg/0.0265)**2.2); hale=np.exp(-(dg/0.048)**2); R=kar(R,renk('#2b1a20'),np.clip(hale*0.80*(1+0.25*b),0,0.9)*kafa); R=kar(R,renk('#0b0507'),np.clip(cuk*1.25,0,0.97)*kafa)
    ak=np.zeros((n_,n_),np.float32); r=np.random.default_rng(3)                                                                # gozlerden ve agizdan siyah akinti
    for x0,z0,L,w in [(GOZ[s][0]+r.normal(0,0.009),GOZ[s][2]-0.012,r.uniform(0.03,0.12),r.uniform(0.0011,0.0026)) for s in 'lr' for _ in range(7)]+[(AGIZ[0]+r.normal(0,0.022),AGIZ[2]-0.004,r.uniform(0.05,0.17),r.uniform(0.0014,0.0038)) for _ in range(17)]: dx=(PO[...,0]-x0-0.004*g(PO*[0,0,1.0]+x0*50,22))/w; ak=np.maximum(ak,np.exp(-dx**2)*yumusak(z0-top,-0.003,0.006)*yumusak(top-(z0-L),0,0.03)*(Nn[...,1]<0.1))
    dm=np.linalg.norm((PO-(AGIZ+[0,-0.02,0]))*[0.75,0.45,1.15],axis=-1); ag=np.exp(-(dm/0.026)**2.4)*(1+0.35*b); kn=np.clip(np.maximum(ak*0.92,ag*0.95*yumusak(ag+0.35*b,0.25,0.75)),0,0.97)*yumusak(top,KF['gogus'][1][2]-0.12,KF['gogus'][1][2]); R=kar(R,renk('#170607'),kn)
    yl=V[UD][:,1].min(); ic=yumusak(PO[...,1],yl+0.004,yl+0.014)*(np.abs(PO[...,0])<0.034)*(np.abs(top-AGIZ[2])<0.036); R=kar(R,renk('#120304'),ic*0.97)
    uc=np.min([np.linalg.norm(PO-KF[f'p{p}3_{s}'][1],axis=-1) for p in range(1,6) for s in 'LR'],0); el=np.min([np.linalg.norm(PO-KF[f'el_{s}'][1],axis=-1) for s in 'LR'],0); kara=np.clip(1-(uc-0.015)/0.085+0.22*b,0,1)**1.3*(el<0.21); R=kar(R,renk('#120e10'),kara*0.93); ayak=yumusak(0.20-top+0.03*a,0,0.17); R=kar(R,renk('#1e1711'),ayak*0.86); R=kar(R,renk('#4c2c28'),np.exp(-((top-KF['baldir_L'][0][2])/0.05)**2)*yumusak(b,0.2,1.4)*0.6)
    sac=yumusak(top+0.35*(PO[...,1]-GOZ['l'][1]),GOZ['l'][2]+0.062,GOZ['l'][2]+0.085)*kafa; R=kar(R,renk('#0c0a0a'),sac*0.9); R*=(1+0.07*c)[...,None]
    boyn=yumusak(top,KF['boyun'][0][2]-0.06,KF['boyun'][0][2])*(1-kafa); kr=np.sin(top*620+4*g(PO,16)+2*g2(PO,40))*boyn; al=np.sin((top-0.4*np.abs(PO[...,0]))*760+3*g(PO,20))*kafa*yumusak(top,GOZ['l'][2]+0.02,GOZ['l'][2]+0.05)
    h=0.9*b+0.8*c+1.1*damar+1.2*kr+1.0*al+1.5*np.maximum(0,1-np.abs(g.fbm(PO+9,60,2))*6)*kara+1.4*kn; Nm=normal(tasir(h.astype(np.float32),M),0.55); R=tasir(np.clip(R,0,1).astype(np.float32),M); pz=np.clip(0.36+0.07*b+0.34*kn+0.22*cuk*kafa+0.10*kara-0.15*ayak-0.05*c,0.05,0.85); ham('Hayalet_Deri',srgb(R),Nm*0.5+0.5,(np.zeros((n_,n_)),tasir(pz.astype(np.float32),M)),'Karakter')
def goz():
    n=512; Y,X=np.mgrid[-1:1:n*1j,-1:1:n*1j].astype(np.float32); r=np.hypot(X,Y); a=np.arctan2(Y,X); g=gurultu(n,60,2,seed=1); R=np.ones((n,n,3),np.float32)*renk('#8f8468'); R=kar(R,renk('#5a2a22'),yumusak(r,0.35,1.0)*0.75); R=kar(R,renk('#4a0c0a'),np.maximum(0,1-np.abs(np.sin(a*9+g*2.2+r*3))*9)*yumusak(r,0.32,0.6)*0.8); iris=yumusak(0.30-r,0,0.02); R=kar(R,renk('#b9c4c0')*(1.0),iris); R=kar(R,renk('#6c7b7c'),iris*yumusak(np.sin(a*46+g*3),-0.2,1)*0.7); R=kar(R,renk('#1d2424'),np.exp(-((r-0.295)/0.02)**2)*0.9); R=kar(R,renk('#020202'),yumusak(0.062-r,0,0.012)); ham('Hayalet_Goz',srgb(R),None,(np.zeros((n,n)),np.full((n,n),0.93)),'Karakter')
    for s,y in(('l','_L'),('r','_R')):
        c=GOZ[s]; rd=(V[goz_ix[s]][:,2].max()-V[goz_ix[s]][:,2].min())/2*1.0; m,k=14,20; L=[];U_=[]
        for i in range(m+1): t=math.pi*0.62*i/m; [ (L.append(c+rd*vek(math.sin(t)*math.cos(p),-math.cos(t),math.sin(t)*math.sin(p))),U_.append((0.5+0.5*min(1,t/1.57)*math.cos(p)*0.98,0.5+0.5*min(1,t/1.57)*math.sin(p)*0.98))) for p in np.linspace(0,2*math.pi,k+1)]
        Fz=[[i*(k+1)+j,i*(k+1)+j+1,(i+1)*(k+1)+j+1,(i+1)*(k+1)+j][::-1] for i in range(m) for j in range(k)]; v=np.array(L); P['Goz'+y]=dict(V=v,F=Fz,UV=[[U_[i] for i in f] for f in Fz],mat='Hayalet_Goz',W=tek('kafa',len(v)))
def tek(k,n,s=1.0): w=np.zeros((n,len(KAD)),np.float32); w[:,KAD.index(k)]=s; return w
def disler():
    for ad,g,k in(('DisUst','helper-upper-teeth','kafa'),('DisAlt','helper-lower-teeth','cene')):
        v,f,u,w,ix=ayikla(grup(g),V,W); o=v[:,2].max() if k=='kafa' else v[:,2].min(); s=lambda A:np.c_[A[:,:2],o+(A[:,2]-o)*1.12]; x=v[:,0]; P[ad]=dict(V=s(v),F=f,UV=[[VT[i] for i in q] for q in u],mat='Dis',W=tek(k,len(v)),C=(CV[ix]-V[ix])+s(v))
def penceler():
    o=Orgu(9); L=[]
    for s in 'LR':
        for p in range(1,6):
            a,b,_=KF[f'p{p}3_{s}']; d=birim(b-a); e=birim(b-KF[f'p{p}2_{s}'][0]); av=birim(np.cross(KF[f'p2{1}_{s}'][0]-KF[f'el_{s}'][0],KF[f'p5{1}_{s}'][0]-KF[f'el_{s}'][0])); av=av if av[2]>0 else -av; n0=o.n; Y=[a+(b-a)*0.70+av*0.0038,b+av*0.0032,b+d*0.016+av*0.001,b+d*0.034-av*0.006]; import esya1; esya1.tup(o,Y,[0.0044,0.0046,0.0032,0.0004],'Tirnak',6); L.append((n0,o.n,f'p{p}3_{s}'))
    v,l,t,uv,_=o.diz(); F=[];U_=[];i=0
    for q in t: F.append([int(x) for x in l[i:i+q]]); U_.append([tuple(x) for x in uv[i:i+q]]); i+=q
    w=np.zeros((len(v),len(KAD)),np.float32); [w.__setitem__((slice(a,b),KAD.index(k)),1) for a,b,k in L]; P['Pence']=dict(V=v,F=F,UV=U_,mat='Tirnak',W=w)
def boyut_duz(A,F,W_,k):
    """agirliklari komsuluk uzerinden yumusatir"""
    n=len(A); E=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]); E=np.vstack([E,E[:,::-1]]); d=np.bincount(E[:,0],minlength=n)[:,None]; W_=W_.astype(np.float64)
    for _ in range(k): S=np.zeros_like(W_); np.add.at(S,E[:,0],W_[E[:,1]]); W_=0.5*W_+0.5*S/np.maximum(d,1)
    return (W_/W_.sum(1,keepdims=True)).astype(np.float32)
def elbise():
    """ust: tayt yardimcisindan govde+kol; alt: etek yardimcisindan, kumas simulasyonu ile"""
    zb=KF['bel'][0][2]; N=kose_normal(V,[f for f,_ in grup('helper-tights')]); ti=[]
    ix=lambda a:KAD.index(a)
    for f,u in grup('helper-tights'):
        w=W[f].mean(0); c=V[f].mean(0); alt=w[[ix(a) for a in('bacak_L','bacak_R','baldir_L','baldir_R','ayak_L','ayak_R')]].sum(); el=w[[ix(a) for a in('el_L','el_R')]].sum(); s='L' if c[0]>0 else 'R'; q=(c-KF['onkol_'+s][0])@(KF['onkol_'+s][1]-KF['onkol_'+s][0])/np.sum((KF['onkol_'+s][1]-KF['onkol_'+s][0])**2)
        yk_=KF['boyun'][0]; ya=c[2]>yk_[2]-0.050+0.55*max(0,abs(c[0])-0.045)-0.10*(c[1]<yk_[1]-0.03)*max(0,1-abs(c[0])/0.07)
        if not ya and alt<0.25 and c[2]>zb-0.10 and el<0.3 and (w[ix('onkol_'+s)]<0.4 or q<0.72): ti.append((f,u))
    v,f,u,w,k=ayikla(ti,V+N*0.010,W); temizle(); me=bpy.data.meshes.new('u'); me.from_pydata(v.tolist(),[],f); o=bpy.data.objects.new('u',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('s','SUBSURF'); m.levels=1; d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v2=np.array([x.co for x in d.vertices]); f2=[list(p.vertices) for p in d.polygons]; ag=cKDTree(v); dd,ii=ag.query(v2,k=4); ww=1/np.maximum(dd,1e-5); w2=(w[ii]*ww[...,None]).sum(1)/ww.sum(1)[:,None]; g=Gurultu3(21); N2=kose_normal(v2,f2); q=g.fbm(v2*[1.0,1.0,0.35],26,3); s_=np.abs(v2[:,0]); kol=yumusak(w2[:,[ix(a) for a in('kol_L','kol_R','onkol_L','onkol_R')]].sum(1),0.2,0.7); v2=v2+N2*(0.0035*q+0.004)[:,None]
    for s in 'LR': a,b,_=KF['onkol_'+s]; t=np.clip((v2-a)@(b-a)/np.sum((b-a)**2),0,1); y=(w2[:,ix('onkol_'+s)]>0.4); e=a+(b-a)*t[:,None]; v2[y]=e[y]+(v2[y]-e[y])*(1+1.5*t[y][:,None]**1.4)+np.outer(t[y]**1.5,[0,0,-0.022])
    UVu=lambda A,F_: [[(math.atan2(A[i][0]-(0 if abs(A[i][0])<0.16 else 0),-A[i][1])/6.283*2.0 if False else A[i][0]/0.4+0.5*A[i][1]/0.4,A[i][2]/0.4) for i in q] for q in F_]
    P['ElbiseUst']=dict(V=v2,F=f2,UV=UVu(v2,f2),mat='Hayalet_Elbise',W=boyut_duz(v2,f2,w2,2))
    # etek: halkalar halinde yeni orgu
    n,mk=96,34; z1=KF['bel'][0][2]+0.035; z0=0.045; hb=V[grup_ks('helper-tights')]; r0=[]; A=np.linspace(0,2*math.pi,n,endpoint=False); c0=vek(0,KF['bel'][0][1]*0.6-0.005,0); hl=hb[(np.abs(hb[:,2]-z1)<0.03)&(np.abs(hb[:,0])<0.21)]
    for a in A: d=vek(math.cos(a),math.sin(a),0); r0.append(np.max((hl-c0)@d*((np.cross(hl-c0,d)[:,2]**2)<0.05**2)))
    r0=np.array(r0)+0.012; G=np.zeros((mk,n,3)); rg=np.random.default_rng(4); fz=rg.random(4)*6
    for j in range(mk): t=j/(mk-1); R=r0*(1-t**0.7)+(0.20+0.16*t)*t**0.7+0.028*t*np.sin(13*A+fz[0])+0.014*t*np.sin(29*A+fz[1]); R=np.maximum(R,r0*(1-t)+0.0); G[j]=np.stack([c0[0]+R*np.cos(A)*1.05,c0[1]+R*np.sin(A)*0.95,np.full(n,z1-(z1-z0+0.10)*t)],-1)
    v=G.reshape(-1,3); f=[[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n] for j in range(mk-1) for i in range(n)]; temizle(); vb,fb,_,_,_=ayikla(grup('body'),V); me=bpy.data.meshes.new('b'); me.from_pydata(vb.tolist(),[],fb); b=bpy.data.objects.new('b',me); bpy.context.scene.collection.objects.link(b); b.modifiers.new('c','COLLISION'); b.collision.thickness_outer=0.006; ze=bpy.data.meshes.new('z'); ze.from_pydata([(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)],[],[(0,1,2,3)]); zo=bpy.data.objects.new('z',ze); bpy.context.scene.collection.objects.link(zo); zo.modifiers.new('c','COLLISION')
    me=bpy.data.meshes.new('e'); me.from_pydata(v.tolist(),[],f); e=bpy.data.objects.new('e',me); bpy.context.scene.collection.objects.link(e); vg=e.vertex_groups.new(name='igne'); vg.add(list(range(2*n)),1.0,'REPLACE'); c=e.modifiers.new('k','CLOTH'); s=c.settings; s.vertex_group_mass='igne'; s.quality=8; s.mass=0.3; s.tension_stiffness=25; s.compression_stiffness=25; s.shear_stiffness=5; s.bending_stiffness=0.25; c.collision_settings.distance_min=0.006; c.point_cache.frame_end=60
    for k_ in range(1,56): bpy.context.scene.frame_set(k_)
    v=np.array([x.co for x in e.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]); t=np.repeat(np.linspace(0,1,mk),n); w=np.zeros((len(v),len(KAD)),np.float32); zk=KF['baldir_L'][0][2]; sg=yumusak(v[:,0],-0.10,0.10); ub=yumusak(z1-0.10-v[:,2],0,0.42); lb=yumusak(zk+0.12-v[:,2],0,0.40)*0.72; w[:,ix('bel')]=yumusak(v[:,2],z1-0.06,z1+0.02)*(1-ub); w[:,ix('kalca')]=(1-ub)-w[:,ix('bel')]; 
    for y,q in(('_L',sg),('_R',1-sg)): w[:,ix('bacak'+y)]=ub*q*(1-lb); w[:,ix('baldir'+y)]=ub*q*lb
    uv=[]; 
    for j in range(mk-1):
        for i in range(n): a,b_=i/n*5,(i+1)/n*5; t0,t1=1-j/(mk-1),1-(j+1)/(mk-1); uv.append([(a,t0),(a,t1),(b_,t1),(b_,t0)])
    P['ElbiseAlt']=dict(V=v,F=f,UV=uv,mat='Hayalet_Etek',W=boyut_duz(v,f,w,3)); 
    # kusak
    o=Orgu(3); Y=[c0+vek(math.cos(a)*(r+0.010),math.sin(a)*(r+0.010),z1-0.01+0.006*math.sin(a*3)) for a,r in zip(A,nd.gaussian_filter1d(r0,2,mode='wrap'))]; o.supur([(0.0,-0.035),(0.007,-0.030),(0.009,-0.010),(0.005,-0.002),(0.010,0.010),(0.007,0.032),(0,0.036)][::-1],Y,'Hayalet_Kusak',[birim((y-c0)*[1,1,0]) for y in Y],kapali=True); 
    vv,l,t_,uv_,_=o.diz(); F=[];U_=[];i=0
    for q in t_: F.append([int(x) for x in l[i:i+q]]); U_.append([tuple(x) for x in uv_[i:i+q]]); i+=q
    P['Kusak']=dict(V=vv,F=F,UV=U_,mat='Hayalet_Kusak',W=tek('bel',len(vv),0.6)+tek('kalca',len(vv),0.4))
def grup_ks(a): return np.unique(np.concatenate([f for f,_ in grup(a)]))
def elbise_doku():
    n=1024; w=np.sin(np.arange(n)*2*np.pi/4)[None,:]*0.5+np.sin(np.arange(n)*2*np.pi/4)[:,None]*0.5; g=gurultu(n,300,2.1,seed=31); g2=gurultu(n,60,1.7,seed=32); g3=gurultu(n,5,1.1,seed=33); R=np.ones((n,n,3),np.float32)*renk('#3d0b0b'); R=kar(R,renk('#5e1512'),yumusak(g,-0.2,1.8)*0.6); R=kar(R,renk('#140606'),yumusak(-g,-0.1,1.8)*0.75); R=kar(R,renk('#2a1c12'),yumusak(g2,0.5,2.0)*0.45); R*=(1+0.06*w+0.07*g3)[...,None]; h=w*1.1+g3*0.7+g2*0.6; ham('Hayalet_Elbise',srgb(np.clip(R,0,1)),normal(h,0.8)*0.5+0.5,(np.zeros((n,n)),np.clip(0.14+0.08*yumusak(-g,0,2),0,1)),'Karakter')
    # etek: V=0 uc; uc kismi yirtik (alfa) ve camurlu. 5 kez tekrar eder
    y=np.linspace(1,0,n)[:,None]; tz=np.repeat(nd.gaussian_filter1d(np.random.default_rng(8).normal(0,1,n),5,mode='wrap')[None,:]*2.2+nd.gaussian_filter1d(np.random.default_rng(9).normal(0,1,n),30,mode='wrap')[None,:]*5.0,n,0); lif=np.repeat(nd.gaussian_filter1d(np.random.default_rng(10).normal(0,1,n),1.0,mode='wrap')[None,:],n,0); kenar=0.05+0.050*tz+0.03*lif; a=yumusak(y-kenar,-0.004,0.004); dl=(g2*0.8+g3*0.35+lif*0.7)-(3.1-2.6*yumusak(0.42-y,0,0.42)); a*=1-yumusak(dl,0,0.10); R2=kar(R,renk('#120d0a'),yumusak(0.34-y+0.05*g,0,0.34)*0.85); R2=kar(R2,renk('#2c1a12'),np.exp(-((y-kenar)/0.015)**2)*0.7); I=np.dstack([srgb(np.clip(R2,0,1)),np.clip(a,0,1)]); ham('Hayalet_Etek',I,normal(h+3*np.repeat(np.sin(np.arange(n)*2*np.pi/n*9)[None,:],n,0)*0,0.8)*0.5+0.5,(np.zeros((n,n)),np.broadcast_to(np.clip(0.14+0.25*yumusak(0.2-y,0,0.2),0,1),(n,n))),'Karakter',png=True)
    # sac: ince teller (alfa)
    r=np.random.default_rng(12); m=512; A=np.zeros((n,m),np.float32); B=np.zeros((n,m),np.float32); yy=np.arange(n)
    for i in range(300): x0=r.beta(1.35,1.35)*m*0.94+m*0.03; x=x0+np.cumsum(nd.gaussian_filter1d(r.normal(0,1,n),60))*1.3*(0.4+yy/n)+(x0-m/2)*(-0.10)*(yy/n)**2*2; L=int(n*(1-r.beta(1.2,2.0)*0.85)); q=r.uniform(0.35,1.0); w=r.uniform(0.6,1.5); t=np.clip((L-yy)/80,0,1); xs=np.clip(x,1,m-2); [np.maximum.at(A,(yy,np.clip((xs+d).astype(int),0,m-1)),(t>0.02)*(1.0 if d==0 else 0.55)*np.minimum(1,t*3)) for d in(0,1)]; np.maximum.at(B,(yy,xs.astype(int)),q)
    B=np.maximum(B,nd.grey_dilation(B,(1,3))*0.9); R3=np.ones((n,m,3),np.float32)*renk('#060505'); R3=kar(R3,renk('#1b1512'),B*0.55); hy=np.dstack([srgb(R3),np.clip(nd.gaussian_filter(A,(0,0.5))*1.25,0,1)]); ham('Sac_Kart',hy,normal(B*3,0.8)*0.5+0.5,(np.zeros((n,m)),np.full((n,m),0.42)),'Karakter',png=True)
def sac():
    """sac kartlari; kemikler: arka/sol/sag/on zincirleri"""
    top=V[BG]; kf=top[W[BG][:,KAD.index('kafa')]>0.8]; zg=GOZ['l'][2]; yk=KF['kafa'][0][1]; N=kose_normal(V,[f for f,_ in grup('body')]); ks=BG[(W[BG][:,KAD.index('kafa')]>0.9)]; q=V[ks]; hat=lambda p:p[:,2]>zg+0.070-0.62*np.clip(p[:,1]-(GOZ['l'][1]-0.005),0,0.075)*1.6; se=ks[hat(q)&(N[ks][:,2]>-0.3)]; r=np.random.default_rng(15); K=[]
    zin={'a':vek(0,yk+0.10,zg+0.02),'l':vek(0.085,yk+0.02,zg+0.02),'r':vek(-0.085,yk+0.02,zg+0.02),'o':vek(0.045,GOZ['l'][1]-0.02,zg+0.05)}; S={}
    for k,p in zin.items():
        ust='kafa'; L=(0.17,0.17,0.17,0.17) if k!='o' else (0.13,0.13,0.13)
        for i,l in enumerate(L): e=p+vek(0,0.012 if k=='a' else 0,-l); S[f'sac_{k}{i+1}']=(p,e,ust); ust=f'sac_{k}{i+1}'; p=e
    sec=[]; kalan=list(se); r.shuffle(kalan); 
    for i in kalan:
        if all(np.linalg.norm(V[i]-V[j])>0.0105 for j in sec): sec.append(i)
    print('sac koku',len(sec)); VV=[];FF=[];UU=[];WW=[]; ka=KAD+list(S); kol=cKDTree(np.array([V[i] for i in BG])); BN=N[BG]; BV=V[BG]; tepe=vek(0,yk+0.012,kf[:,2].max())
    for i in sec:
        p=V[i].copy(); nn=N[i]; on=p[1]<GOZ['l'][1]+0.035 and abs(p[0])<0.055; L=r.uniform(0.62,0.92) if not on else r.uniform(0.34,0.60); w=r.uniform(0.016,0.030); m=11; d=birim(nn*0.16+birim((p-tepe)*[1,1,0.0]+[0,0,-0.02])*0.9+r.normal(0,0.07,3)); 
        if on: yan=1 if p[0]+r.normal(0,0.018)>-0.012 else -1; d=birim(nn*0.30+vek(yan*0.85,-0.30,0.0)+r.normal(0,0.08,3))
        Y=[p-nn*0.004]; q=p+nn*0.003; gec=vek(0,0,-1); 
        for j in range(m):
            t=(j+1)/m; g_=gec if q[2]>KF['boyun2'][0][2]+0.03 or abs(q[0])<0.075 else vek(-math.copysign(0.75,q[0]),-0.45 if p[1]<yk+0.02 else 0.45,-1); d=birim(d*(1-0.42)+g_*(0.42+0.25*t)+r.normal(0,0.040,3)); q=q+d*L/m; dd,ii=kol.query(q); e=(q-BV[ii])@BN[ii]; 
            pay=(0.004+0.008*r.random()) if q[2]>KF['boyun'][0][2] else 0.017+0.014*r.random()
            if e<pay: q=q+BN[ii]*(pay-e)
            Y.append(q.copy())
        Y=np.array(Y); tg=np.gradient(Y,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; n0=len(VV); dis=[birim(np.cross(tg[j],birim((Y[j]-vek(0,yk,Y[j][2]))+vek(0,0,0.001)))) for j in range(m+1)]; u0=r.choice([0.0,0.5]); du=0.5
        for j in range(m+1):
            t=j/m; ww=w*(0.75+0.5*math.sin(math.pi*min(1,t*1.1)))*(1-0.35*t); o_=birim((Y[j]-vek(0,yk,Y[j][2])))*0.0045
            for k,sx in enumerate((-1,0,1)): VV.append(Y[j]+dis[j]*sx*ww*0.5+(o_ if sx==0 else 0)); W_=np.zeros(len(ka),np.float32); kz=('o' if on and Y[j][0]>-0.02 else ('a' if Y[j][1]>yk+0.045 else ('l' if Y[j][0]>0 else 'r'))); z=S[f'sac_{kz}1'][0][2]-Y[j][2]; nk=3 if kz=='o' else 4; lk=0.13 if kz=='o' else 0.17; x=z/lk; W_h=1-float(yumusak(np.array(x),-0.15,0.35)); W_[ka.index('kafa')]=W_h; x=min(max(x,0),nk-0.5); i0=int(x); fr=x-i0; fr=max(0,(fr-0.5)); i1=min(i0+1,nk-1); W_[ka.index(f'sac_{kz}{i0+1}')]+=(1-W_h)*(1-fr); W_[ka.index(f'sac_{kz}{i1+1}')]+=(1-W_h)*fr; WW.append(W_)
        for j in range(m):
            for k in(0,1): a=n0+j*3+k; f=[a,a+3,a+4,a+1]; FF.append(f); UU.append([(u0+du*(k*0.5),1-j/m),(u0+du*(k*0.5),1-(j+1)/m),(u0+du*((k+1)*0.5),1-(j+1)/m),(u0+du*((k+1)*0.5),1-j/m)])
    P['Sac']=dict(V=np.array(VV),F=FF,UV=UU,mat='Sac_Kart',W=np.array(WW)); return S,ka
if __name__=='__main__':
    import threading,time; t=time.time(); isler=set(sys.argv[2:]); hep=not isler
    if 'deri' in isler: deri(); sys.exit()
    if 'doku' in isler: elbise_doku(); goz(); sys.exit()
    govde(); goz(); disler(); penceler(); elbise(); S,ka=sac(); KF.update(S)
    for a,p in P.items():
        if p['W'].shape[1]<len(ka): p['W']=np.hstack([p['W'],np.zeros((len(p['W']),len(ka)-p['W'].shape[1]),np.float32)])
    pickle.dump(dict(P=P,K=KF,KAD=ka,BOY=BOY,GOZ=GOZ,AGIZ=AGIZ),open(sys.argv[1],'wb')); print('hayalet',{a:sum(len(f)-2 for f in p['F']) for a,p in P.items()},'boy',round(float(BOY),2),round(time.time()-t),'s')
