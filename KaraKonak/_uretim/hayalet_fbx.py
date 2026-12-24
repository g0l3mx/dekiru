# -*- coding: utf-8 -*-
"""Alkarisi klipleri + iskeletli FBX. python hayalet_fbx.py hayalet.pkl [onizleme klasoru]"""
import sys,pickle
from hareket import *
from scipy.spatial.transform import Rotation as Ro
Dp=pickle.load(open(sys.argv[1],'rb')); K0=Dp['K']; K={k:v for k,v in K0.items() if not k.startswith('sac')}
def rot(ax,d): return Ro.from_rotvec(birim(ax)*math.radians(d)).as_matrix()
X_,Y_,Z_=vek(1,0,0),vek(0,1,0),vek(0,0,1)
def tamamla(D,n):
    """eksik kemikler ustunu izler"""
    for k,(a,b,u) in K.items():
        if k not in D: D[k]=np.repeat(np.eye(3)[None],n,0) if u is None else D[u].copy()
    return D
def parmak(D,ac=(18,30,24),yay=0,bas=(8,14,10),n=None,tit=0.0,t0=0):
    """parmak kivrimi; pence gorunumu"""
    r=np.random.default_rng(t0)
    for y in('_L','_R'):
        c=birim(K['p31'+y][0]-K['el'+y][0]); yan=birim(K['p21'+y][0]-K['p51'+y][0]); pn=birim(np.cross(c,yan)); pn=pn if pn[2]<0 else -pn
        for p in range(1,6):
            d=birim(K[f'p{p}2'+y][1]-K[f'p{p}1'+y][0]); ax=np.cross(d,pn); a=0; m=len(D['el'+y]); f=r.random()*6
            for q in range(1,4): a+=(bas if p==1 else ac)[q-1]; s=a+tit*np.sin(np.arange(m)*0.9+f+q); Rs=np.stack([rot(ax,x)@rot(pn,yay*(p-3.5)*(1 if y=='_L' else -1)*(q==1 or 1)) for x in s]); D[f'p{p}{q}'+y]=D['el'+y]@Rs
def ek(D,k,R,cocuk=True):
    """kemige (ve altindakilere) kuresel ek donus uygular; R: (n,3,3) ya da 3x3"""
    A=[k]; 
    for b,(_,_,u) in K.items():
        if u in A and cocuk: A.append(b)
    for b in A:
        if b in D: D[b]=R@D[b]
def poz(Y,n=1,donme=None):
    """Y: {kemik: hedef yon}; dinlenme yonunden en kisa donus"""
    D={}
    for k,(a,b,u) in K.items():
        base=np.eye(3) if u is None else D[u][0]
        R=donus(base@(b-a),vek(*Y[k]))@base if k in Y else base
        if donme and k in donme: R=R@rot(R.T@(R@(b-a)),donme[k])
        D[k]=np.repeat(R[None],n,0)
    return D
def fk(D,H,n=None):
    P={};n=len(H)
    for k,(a,b,u) in K.items(): P[k]=np.repeat(a[None],n,0) if u is None else (H.copy() if k=='kalca' else P[u]+np.einsum('nij,j->ni',D[u],a-K[u][0]))
    return P
def yere(D,H):
    """en alcak ayak noktasini z=0'a oturtur (kare kare, yumusatilmis)"""
    P=fk(D,H); z=np.min([P[k+y][:,2]+(D[k+y]@(K[k+y][1]-K[k+y][0]))[:,2]*e for k in('ayak','parmak') for y in('_L','_R') for e in(0,1)],0); ref=min(K['ayak_L'][0][2],K['parmak_L'][0][2],K['parmak_L'][1][2]); from scipy.ndimage import uniform_filter1d; H=H.copy(); H[:,2]-=uniform_filter1d(z-ref,5,mode='wrap'); return H
def gur(n,f,s,g=1.0): t=np.arange(n)/n*2*np.pi; r=np.random.default_rng(s); return g*sum(np.sin(t*k+r.random()*6.28)*r.normal(0.8,0.3)/k**0.5 for k in range(1,f+1))/f**0.5
KL={}
def kaydet(ad,D,H,hiz,dong): n=len(H); D=tamamla(D,n); KL[ad]=dict(D=D,H=H,hiz=round(float(hiz)*30,3),dongu=dong)
def al(a,b0,b1): D,H,dt=aktar(K,f'{BV}/{a.split("_")[0].zfill(3)}/{a}.bvh'); D={k:d[b0:b1] for k,d in D.items()}; return duzle(D,H[b0:b1])
nz=lambda n,f,s,g:np.stack([rot(X_,a)@rot(Y_,b)@rot(Z_,c) for a,b,c in zip(gur(n,f,s,g),gur(n,f,s+1,g),gur(n,f,s+2,g))])
# --- dolasma: topallayan yuruyus
D,H=al('120_22',70,290); D,H,h,e=dongu(D,H,40,110,12); n=len(H); ek(D,'kafa',rot(Y_,16)); parmak(D,(14,24,18),2,tit=2); kaydet('Yuru',D,yere(D,H),h,True); print('Yuru',n,e[0],round(h*30,2))
D,H=al('104_41',60,360); D,H,h,e=dongu(D,H,34,110,12); n=len(H); parmak(D,(10,22,20),5,tit=3); ek(D,'kafa',nz(n,5,3,5)); kaydet('Ara',D,yere(D,H),h,True); print('Ara',n,e[0],round(h*30,2))
# --- kovalama: kosu bacaklari + one uzanan kollar
D,H=al('09_01',0,37); D,H,h,e=dongu(D,H,18,26,6); n=len(H); [ek(D,k,rot(X_,a)) for k,a in(('bel',7),('gogus',7),('boyun',-8))]; t=np.arange(n)/n*2*np.pi
for y,s in(('_L',1),('_R',-1)):
    f=0 if s>0 else np.pi; yon1=lambda i:(0.22*s,-0.93+0.10*math.sin(t[i]+f),-0.10+0.16*math.sin(t[i]+f)); yon2=lambda i:(-0.10*s,-0.97,0.22+0.16*math.sin(t[i]+f+0.6))
    for k,yn in(('kol',yon1),('onkol',yon2)): D[k+y]=np.stack([donus(K[k+y][1]-K[k+y][0],vek(*yn(i))) for i in range(n)])
    D['el'+y]=np.stack([donus(K['onkol'+y][1]-K['onkol'+y][0],vek(-0.05*s,-0.9,0.42))@rot(K['onkol'+y][1]-K['onkol'+y][0],-20*s) for i in range(n)]); [D.pop(f'p{p}{q}'+y,None) for p in range(1,6) for q in range(1,4)]
parmak(D,(8,26,26),6,tit=5); ek(D,'kafa',nz(n,4,9,7)); kaydet('Kos',D,yere(D,H),h,True); print('Kos',n,e[0],round(h*30,2))
D,H=al('104_16',6,80); D,H,h,e=dongu(D,H,24,56,9); n=len(H); parmak(D,(12,30,24),6,tit=6); kaydet('Kos2',D,yere(D,H),h,True); print('Kos2',n,e[0],round(h*30,2))
D,H=al('133_01',118,215); D,H,h,e=dongu(D,H,26,70,8); n=len(H); ek(D,'kafa',rot(X_,-14)); ek(D,'kafa',nz(n,4,12,7)); parmak(D,(4,14,14),7,tit=3); kaydet('Emekle',D,H,h,True); print('Emekle',n,e[0],round(h*30,2),H[:,2].min().round(2))
# --- duruslar
D,H=al('113_21',20,330); D,H,h,e=dongu(D,H,90,170,14); n=len(H); ek(D,'kafa',rot(Y_,24)); ek(D,'kafa',nz(n,9,4,2.2)); ek(D,'gogus',rot(X_,6)); parmak(D,(12,22,18),3,tit=2.5); kaydet('Bekle',D,yere(D,H),0,True); print('Bekle',n,e[0])
D,H=al('77_05',2,126); D,H,h,e=dongu(D,H,60,110,12); n=len(H); parmak(D,(16,30,22),3,tit=2); kaydet('Bak',D,yere(D,H),0,True); print('Bak',n,e[0])
D,H=al('104_17',0,92); n=len(H); H=H*[0.15,0.15,1]; parmak(D,(14,30,24),5,tit=5); kaydet('Sersem',D,yere(D,H),0,False)
KH=K['kalca'][0]
def durus(ad,Y,n,kz,s,g=1.4,don=None,ac=(12,22,18),yay=3,yer=False,hiz=0,x=None):
    D=poz(Y,n); H=np.repeat((KH*[0,0,0]+[0,0,kz])[None],n,0); H[:,2]+=0.006*np.sin(np.arange(n)/n*4*np.pi); [ek(D,k,nz(n,5,s+i*5,g*c)) for i,(k,c) in enumerate((('bel',0.5),('gogus',0.7),('kafa',1.8),('kol_L',0.8),('kol_R',0.8)))]; parmak(D,ac,yay,tit=3); 
    if x: x(D,H)
    kaydet(ad,D,yere(D,H) if yer else H,0,True)
kb=lambda s,a:( a[0]*s,a[1],a[2])
def iki(k,a): return {k+'_L':kb(1,a),k+'_R':kb(-1,a)}
durus('Suzul',{**iki('kol',(0.42,-0.05,-0.9)),**iki('onkol',(0.30,-0.28,-0.9)),**iki('el',(0.18,-0.35,-0.9)),**iki('bacak',(0.05,-0.04,-1)),**iki('baldir',(0.02,0.16,-1)),**iki('ayak',(0.05,-0.45,-0.9)),**iki('parmak',(0.05,-0.25,-1)),'kafa':(0.42,-0.30,0.85),'boyun2':(0.12,-0.30,0.9)},90,KH[2]+0.02,40,1.8)
durus('Cokmus',{'kalca':(0,-0.25,1),'bel':(0,-0.60,0.85),'sirt':(0,-0.85,0.70),'gogus':(0,-0.95,0.45),'boyun':(0,-0.95,0.25),'boyun2':(0,-0.95,0.05),'kafa':(0,-0.85,-0.55),**iki('bacak',(0.28,-0.95,0.42)),**iki('baldir',(-0.06,0.35,-0.95)),**iki('ayak',(0.05,-0.97,-0.28)),**iki('parmak',(0.05,-1,-0.05)),**iki('kol',(0.42,-0.72,-0.45)),**iki('onkol',(-0.62,-0.72,0.10)),**iki('el',(-0.85,-0.42,-0.10))},100,0.17,60,1.0,yer=True,x=lambda D,H:ek(D,'bel',np.stack([rot(X_,5*math.sin(i/100*4*math.pi)) for i in range(100)])))
# --- yakalama: 0.35 sn'de atilir, sonra kamerayi sarsar
n=75; A=poz({**iki('kol',(0.35,-0.10,-0.92)),**iki('onkol',(0.18,-0.45,-0.88)),'kafa':(0.15,-0.5,0.85),'gogus':(0,-0.25,1)}); B=poz({'bel':(0,-0.30,0.95),'sirt':(0,-0.45,0.9),'gogus':(0,-0.40,0.92),'boyun':(0,-0.75,0.7),'boyun2':(0,-0.80,0.6),'kafa':(0.10,-0.18,0.98),**iki('koprucuk',(0.80,-0.55,0.25)),**iki('kol',(0.52,-0.80,-0.12)),**iki('onkol',(-0.18,-0.88,0.42)),**iki('el',(-0.22,-0.55,0.80)),**iki('bacak',(0.10,-0.12,-0.98)),'baldir_L':(0.02,0.25,-0.97),'baldir_R':(-0.02,0.10,-0.99)}); D={}
from scipy.spatial.transform import Slerp
w=np.clip(np.arange(n)/9,0,1); w=w*w*(3-2*w)
for k in K: D[k]=Slerp([0,1],Ro.from_matrix(np.stack([A[k][0],B[k][0]])))(w).as_matrix()
H=np.repeat(vek(0,0,KH[2])[None],n,0); H[:,1]-=0.10*w; sg=(np.arange(n)>9)*1.0; sar=lambda s,g:np.stack([rot(X_,a)@rot(Y_,b)@rot(Z_,c) for a,b,c in (np.random.default_rng(s).normal(0,g,(n,3))*0.6+np.sin(np.arange(n)[:,None]*[1.9,2.3,2.7]+[0,1,2])*g)*sg[:,None]]); ek(D,'gogus',sar(1,1.6)); ek(D,'kafa',sar(2,4.0)); ek(D,'kol_L',sar(3,2.0)); ek(D,'kol_R',sar(4,2.0)); parmak(D,(-6,20,26),9,(0,8,8),tit=6); kaydet('Yakala',D,yere(D,H),0,False)
# --- igneyle baglanma: geriye kivranip coker
n=110; C1=poz({'bel':(0,0.25,0.97),'sirt':(0,0.45,0.9),'gogus':(0,0.60,0.8),'boyun':(0,0.75,0.65),'boyun2':(0,0.85,0.5),'kafa':(0.1,0.95,0.25),**iki('kol',(0.9,0.25,0.30)),**iki('onkol',(0.55,-0.10,0.80)),**iki('el',(0.2,0.2,0.95)),**iki('bacak',(0.14,-0.35,-0.93)),**iki('baldir',(0.02,0.45,-0.89))}); C2={k:KL['Cokmus']['D'][k][:1] for k in K}; D={}
t=np.arange(n); w1=np.clip(t/14,0,1); w1=w1*w1*(3-2*w1); w2=np.clip((t-60)/34,0,1); w2=w2*w2*(3-2*w2)
for k in K: s1=Slerp([0,1],Ro.from_matrix(np.stack([A[k][0],C1[k][0]])))(w1).as_matrix(); D[k]=np.stack([Slerp([0,1],Ro.from_matrix(np.stack([s1[i],C2[k][0]])))([w2[i]]).as_matrix()[0] for i in range(n)])
H=np.repeat(vek(0,0,KH[2])[None],n,0); sg=np.clip((t-10)/6,0,1)*(1-w2*0.85); ek(D,'gogus',sar(5,3.2)*1.0 if False else np.stack([rot(X_,a)@rot(Y_,b) for a,b in np.random.default_rng(5).normal(0,2.4,(n,2))*sg[:,None]])); ek(D,'kafa',np.stack([rot(X_,a)@rot(Y_,b)@rot(Z_,c) for a,b,c in np.random.default_rng(6).normal(0,6,(n,3))*sg[:,None]])); parmak(D,(6,34,34),6,tit=7); kaydet('Baglan',D,yere(D,H),0,False)
def lbs(V,W,D,H,t,KAD,KH0=K0):
    """dogrusal deri: poz verilmis koseler (sac kemikleri kafayi izler ama asagi sarkar)"""
    P=fk(D,H); o=np.zeros_like(V)
    for i,k in enumerate(KAD):
        w=W[:,i:i+1]
        if w.max()<=0: continue
        if k.startswith('sac'): q='kafa'
        else: q=k
        o+=w*((V-K[q][0])@D[q][t].T+P[q][t])
    return o
if __name__=='__main__':
    import bpy; from onizle import *
    temizle(); PA=Dp['P']; KAD=Dp['KAD']
    ar=bpy.data.armatures.new('Iskelet'); ao=bpy.data.objects.new('Iskelet',ar); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
    for k,(a,b,u) in K0.items(): e=ar.edit_bones.new(k); e.head=a; e.tail=b if np.linalg.norm(b-a)>0.004 else a+vek(0,0,0.01); e.parent=ar.edit_bones[u] if u else None; e.use_connect=False
    bpy.ops.object.mode_set(mode='OBJECT'); BR={b.name:np.array(b.matrix_local) for b in ar.bones}
    def orgu(ad,L):
        V=[];F=[];UV=[];MI=[];W=[];Cg=[];Kp=[];ms=[]; n0=0
        for a in L:
            p=PA[a]; V.append(p['V']); W.append(p['W']); Cg.append(p.get('C',p['V'])); Kp.append(p.get('K',p['V'])); F+=[[i+n0 for i in f] for f in p['F']]; UV+=[c for f in p['UV'] for c in f]; ms.append(p['mat']) if p['mat'] not in ms else None; MI+=[ms.index(p['mat'])]*len(p['F']); n0+=len(p['V'])
        V,W,Cg,Kp=map(np.vstack,(V,W,Cg,Kp)); me=bpy.data.meshes.new(ad); me.from_pydata(V.tolist(),[],F); me.uv_layers.new(name='UV').data.foreach_set('uv',np.array(UV,np.float32).ravel()); [me.materials.append(malzeme(m)) for m in ms]; me.polygons.foreach_set('material_index',MI); me.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new(ad,me); bpy.context.scene.collection.objects.link(o)
        W=np.where(W<0.02,0,W); s4=np.sort(W,1)[:,-4:-3]; W=np.where(W<s4,0,W); W/=W.sum(1,keepdims=True)
        for i,k in enumerate(KAD):
            ix=np.nonzero(W[:,i]>0)[0]
            if len(ix):
                g=o.vertex_groups.new(name=k); q=np.round(W[ix,i],3)
                for x in np.unique(q): g.add([int(z) for z in ix[q==x]],float(x),'REPLACE')
        if np.abs(Cg-V).max()>1e-4:
            o.shape_key_add(name='Basis',from_mix=False)
            for nm,A in(('Ciglik',Cg),('GozKisik',Kp)): s=o.shape_key_add(name=nm,from_mix=False); s.data.foreach_set('co',A.astype(np.float32).ravel())
        o.parent=ao; m=o.modifiers.new('Iskelet','ARMATURE'); m.object=ao; return o
    orgu('Hayalet_Beden',['Beden','Goz_L','Goz_R','DisUst','DisAlt','Pence','ElbiseUst','ElbiseAlt','Kusak']); orgu('Hayalet_Sac',['Sac'])
    sc=bpy.context.scene; sc.render.fps=30; ao.animation_data_create(); sira=list(K0); inv={k:np.linalg.inv(BR[k]) for k in sira}; yer_={k:(inv[K0[k][2]]@BR[k] if K0[k][2] else BR[k]) for k in sira}; [setattr(b,'rotation_mode','QUATERNION') for b in ao.pose.bones]
    for ad,c in KL.items():
        D,H=c['D'],c['H']; n=len(H); ac=bpy.data.actions.new(ad); ac.use_fake_user=True; G={}; P=fk(D,H); ekle=[*range(n)]+([0] if c['dongu'] else [])
        ao.animation_data.action=ac
        if hasattr(ac,'slots') and len(ac.slots)==0: s=ac.slots.new(id_type='OBJECT',name='Iskelet'); ao.animation_data.action_slot=s
        for k in sira:
            u=K0[k][2]; sk=k.startswith('sac'); M=np.repeat(np.eye(4)[None],n,0)
            if sk: M=G[u]@yer_[k]
            else: M[:,:3,:3]=D[k]@BR[k][:3,:3]; M[:,:3,3]=P[k]
            G[k]=M; 
            if sk: continue
            B=np.linalg.inv(yer_[k])@(np.linalg.inv(G[u])@M if u else M); B=B[ekle]; q=Ro.from_matrix(B[:,:3,:3]).as_quat()[:,[3,0,1,2]]
            for i in range(1,len(q)):
                if q[i]@q[i-1]<0: q[i]*=-1
            kanal=[('rotation_quaternion',j,q[:,j]) for j in range(4)]+([('location',j,B[:,j,3]) for j in range(3)] if k=='kalca' else [])
            for yol,j,v in kanal: fc=ac.fcurves.new(f'pose.bones["{k}"].{yol}',index=j); fc.keyframe_points.add(len(v)); fc.keyframe_points.foreach_set('co',np.stack([np.arange(len(v)),v],1).astype(np.float32).ravel()); [setattr(z,'interpolation','LINEAR') for z in fc.keyframe_points]
        c['kare']=len(ekle)
    A_=os.path.dirname(U)+'/Assets/Modeller/Karakter'; os.makedirs(A_,exist_ok=True); ao.animation_data.action=None
    for b in ao.pose.bones: b.matrix_basis.identity()
    bpy.ops.export_scene.fbx(filepath=A_+'/Hayalet.fbx',object_types={'ARMATURE','MESH'},apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0.0,mesh_smooth_type='FACE',use_tspace=False,use_mesh_modifiers=False,armature_nodetype='NULL')
    json.dump({k:dict(hiz=c['hiz'],dongu=c['dongu'],kare=c['kare']) for k,c in KL.items()},open(U+'/hayalet_klip.json','w'),indent=0); print('fbx',os.path.getsize(A_+'/Hayalet.fbx')//1024,'KB',{k:(c['kare'],c['hiz']) for k,c in KL.items()})
    if len(sys.argv)>2: pickle.dump(KL,open(sys.argv[2],'wb'))
