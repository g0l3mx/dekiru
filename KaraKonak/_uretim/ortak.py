# -*- coding: utf-8 -*-
"""Geometri kutuphanesi: parcalari numpy ile kurar, Blender (bpy) nesnesine cevirir, Unity icin FBX yazar.
Kural: Blender'da x=dogu y=kuzey z=yukari; esyalarin onu -Y'ye bakar, tabani z=0."""
import numpy as np, json, os, math
U=os.path.dirname(os.path.abspath(__file__)); PROJE=os.path.dirname(U); MODEL=PROJE+'/Assets/Modeller'; DOKU=PROJE+'/Assets/Dokular'
# bir doku karosunun gercek boyu (m)
OLCEK={'Z_Tahta':(1.9,1.9),'Z_TahtaKaba':(1.9,1.9),'Z_Balik':(1.8,1.8),'Z_Mermer':(2.4,2.4),'Z_Karo':(1.6,1.6),'Z_Altigen':(1.0,1.0),'Z_Tas':(2.4,2.4),
 'D_Fayans':(1.2,1.2),'D_Tugla':(2.0,2.0),'D_Tas':(2.4,2.4),'D_Siva':(2.4,2.4),'D_SivaYesil':(2.4,2.4),'D_SivaMavi':(2.4,2.4),'T_Siva':(3.0,3.0),'D_Beton':(2.4,2.4),
 'B_Cim':(2.0,2.0),'B_Kabuk':(0.8,0.8),'B_Kiremit':(1.6,1.6),'Dosek':(0.5,0.5),'Cuval':(0.5,0.5),'E_Mermer':(1.2,1.2)}
for k in('Kadife_Kirmizi','Kadife_Yesil','Keten','Yun_Siyah','Deri_Kahve','Deri_Siyah'): OLCEK[k]=(0.4,0.4)
for k in('Pirinc','Demir','DemirPasli','Bakir','Gumus','Celik','Emaye','EmayeYesil','Porselen','Kagit','Balmumu','Altin','Kil','Lastik'): OLCEK[k]=(0.5,0.5)
try: OLCEK.update({k:tuple(v) for k,v in json.load(open(U+'/kagit_olcu.json')).items()})
except FileNotFoundError: pass
def olcek(m): return OLCEK.get(m,(1.0,1.0))

def vek(*a): return np.array(a,np.float64)
def birim(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
def D4(rz=0,rx=0,ry=0,t=(0,0,0),s=1.0):
    """4x4 donusum: once olcek, sonra x,y,z eksen donusleri (derece), sonra oteleme"""
    a,b,c=[math.radians(q) for q in(rx,ry,rz)]; X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    M=np.eye(4); M[:3,:3]=(Z@Y@X)*np.asarray(s,float); M[:3,3]=t; return M

class Orgu:
    """parca biriktirici (kose, yuz, uv, malzeme)"""
    def __init__(s,tohum=0): s.V=[];s.L=[];s.T=[];s.UV=[];s.M=[];s.n=0;s.mat=[];s.r=np.random.default_rng(tohum)
    def mid(s,m):
        if m not in s.mat: s.mat.append(m)
        return s.mat.index(m)
    def ekle(s,V,F,UV,mat):
        """V (k,3); F: yuz listesi (ayni uzunlukta satirlar ya da karisik liste); UV: yuz kosesi basina (toplam,2)"""
        V=np.asarray(V,float).reshape(-1,3)
        if isinstance(F,np.ndarray): T=np.full(len(F),F.shape[1]); L=F.reshape(-1)
        else: T=np.array([len(f) for f in F]); L=np.concatenate([np.asarray(f) for f in F]) if len(F) else np.zeros(0,int)
        s.V.append(V); s.L.append(L+s.n); s.T.append(T); s.UV.append(np.asarray(UV,float).reshape(-1,2)); s.M.append(np.full(len(T),s.mid(mat))); s.n+=len(V); assert len(s.UV[-1])==len(L),(len(s.UV[-1]),len(L)); return s
    def kat(s,o,M=None):
        """baska bir orguyu (donusumle) ekler"""
        if not o.V: return s
        V=np.concatenate(o.V); 
        ters=False
        if M is not None: V=V@M[:3,:3].T+M[:3,3]; ters=np.linalg.det(M[:3,:3])<0
        L=np.concatenate(o.L); T=np.concatenate(o.T); UV=np.concatenate(o.UV); mm=np.concatenate(o.M)
        if ters:
            b=np.r_[0,np.cumsum(T)]; ix=np.concatenate([np.arange(b[i+1]-1,b[i]-1,-1) for i in range(len(T))]); L=L[ix]; UV=UV[ix]
        s.V.append(V); s.L.append(L+s.n); s.T.append(T); s.UV.append(UV); s.M.append(np.array([s.mid(m) for m in o.mat])[mm]); s.n+=len(V); return s
    def don(s,M):
        o=Orgu(); o.kat(s,M); s.V,s.L,s.T,s.UV,s.M,s.n,s.mat=o.V,o.L,o.T,o.UV,o.M,o.n,o.mat; return s
    # ------------------------------------------------ temel parcalar
    def yuz(s,P,mat,u=None,v=None,o=None,uv=None):
        """duzlemsel cokgen (disaridan saat yonunun tersi). u,v: doku eksenleri; o: doku kokeni"""
        P=np.asarray(P,float)
        if uv is None:
            n=birim(np.cross(P[1]-P[0],P[2]-P[0]))
            if u is None: u=birim(np.cross([0,0,1],n)) if abs(n[2])<0.9 else vek(1,0,0)
            u=birim(u); v=np.cross(n,u) if v is None else birim(v); sc=olcek(mat); q=P-(np.zeros(3) if o is None else np.asarray(o,float)); uv=np.stack([q@u/sc[0],q@v/sc[1]],-1)
        return s.ekle(P,[list(range(len(P)))],uv,mat)
    def kutu(s,c,b,mat,pah=0.004,M=None,lif=None,ust=None,kapat=''):
        """kenarlari pahli kutu. c: merkez, b: boyut (x,y,z). lif: ahsap lif ekseni (0,1,2; bos: en uzun kenar). kapat: cizilmeyecek yuzler ('-z' gibi)"""
        c=np.asarray(c,float); b=np.asarray(b,float); h=b/2; p=min(pah,h.min()*0.45); lif=int(np.argmax(b)) if lif is None else lif; kos=s.r.random(3)*7; sc=olcek(mat); V=[];F=[];UV=[]; ix={}
        def uvf(P,n):
            e=[k for k in range(3) if k!=n]; a=lif if lif in e else e[0]; d=[k for k in e if k!=a][0]; q=P+kos; return np.stack([q[:,a]/sc[0],q[:,d]/sc[1]],-1)
        for n in range(3):
            for sg in(-1,1):
                a,d=(n+1)%3,(n+2)%3; k=[(-1,-1),(1,-1),(1,1),(-1,1)]; k=k if sg>0 else k[::-1]; P=np.zeros((4,3)); P[:,n]=sg*h[n]
                for i,(x,y) in enumerate(k): P[i,a]=x*(h[a]-p); P[i,d]=y*(h[d]-p); t=[0,0,0]; t[n]=sg; t[a]=x; t[d]=y; ix[(n,)+tuple(t)]=len(V)+i
                b0=len(V); V+=list(P)
                if f"{'-' if sg<0 else '+'}{'xyz'[n]}" in kapat: continue
                F.append([b0,b0+1,b0+2,b0+3]); UV.append(uvf(P,n))
        V=np.array(V)
        if p>1e-5:
            for n in range(3):                                    # kenar pahlari: n ekseni boyunca
                a,d=(n+1)%3,(n+2)%3
                for x in(-1,1):
                    for y in(-1,1):
                        def g(yuz,z): t=[0,0,0]; t[n]=z; t[a]=x; t[d]=y; return ix[(yuz,)+tuple(t)]
                        f=[g(a,-1),g(d,-1),g(d,1),g(a,1)]; f=f if x*y<0 else f[::-1]
                        if any(k in kapat for k in(f"{'-' if x<0 else '+'}{'xyz'[a]}",f"{'-' if y<0 else '+'}{'xyz'[d]}")): continue
                        nn=birim(np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])); out=np.zeros(3); out[a]=x; out[d]=y
                        if nn@out<0: f=f[::-1]
                        F.append(f); UV.append(uvf(V[f],a))
            for x in(-1,1):
                for y in(-1,1):
                    for z in(-1,1):
                        f=[ix[(k,x,y,z)] for k in range(3)]; nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
                        if any(k in kapat for k in(f"{'-' if x<0 else '+'}x",f"{'-' if y<0 else '+'}y",f"{'-' if z<0 else '+'}z")): continue
                        if nn@vek(x,y,z)<0: f=f[::-1]
                        F.append(f); UV.append(uvf(V[f],2))
        if M is not None: V=V@M[:3,:3].T+M[:3,3]
        return s.ekle(V+c if M is None else V+c,F,np.concatenate(UV),mat)
    def ks(s,a,b,mat,pah=0.004,**k):
        """iki kosesinden kutu"""
        a,b=np.minimum(a,b),np.maximum(a,b); return s.kutu((a+b)/2,b-a,mat,pah,**k)
    def torna(s,c,prof,mat,n=24,M=None,aci=(0,360),kap=True):
        """z ekseni etrafinda donel yuzey. prof: [(r,z)] asagidan yukari"""
        P=np.array(prof,float); tam=abs(aci[1]-aci[0]-360)<1e-6; t=np.radians(np.linspace(aci[0],aci[1],n+1)); K=len(P); V=np.stack([P[:,0][:,None]*np.cos(t),P[:,0][:,None]*np.sin(t),np.repeat(P[:,1][:,None],n+1,1)],-1)
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; sc=olcek(mat); ro=max(P[:,0].max(),1e-3); tur=max(1,round(2*np.pi*ro*0.8/sc[0])) if tam else 2*np.pi*ro*0.8/sc[0]; u=np.linspace(0,1,n+1)*tur+s.r.random(); v=d/sc[1]+s.r.random(); F=[];UV=[]
        ah=mat.startswith('A_')      # ahsapta lif eksen boyunca
        for i in range(K-1):
            for j in range(n):
                q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
                if P[i,0]<1e-6: q=[q[0],q[2],q[3]]
                elif P[i+1,0]<1e-6: q=[q[0],q[1],q[2]]
                F.append([a*(n+1)+(b%n if tam else b) for a,b in q]); UV+=[((v[a],u[b]) if ah else (u[b],v[a])) for a,b in q]
        V=V.reshape(-1,3); M=np.eye(4) if M is None else M; return s.ekle(V@M[:3,:3].T+M[:3,3]+np.asarray(c,float),F,UV,mat)
    def sil(s,a,b,r,mat,n=14,r2=None,kap=True):
        """a'dan b'ye silindir/koni (kapaklari pahli)"""
        a=np.asarray(a,float); b=np.asarray(b,float); L=np.linalg.norm(b-a); z=(b-a)/L; x=birim(np.cross([0,1,0] if abs(z[1])<0.9 else [1,0,0],z)); y=np.cross(z,x); M=np.eye(4); M[:3,:3]=np.stack([x,y,z],1); r2=r if r2 is None else r2; p=min(0.15*min(r,r2),0.004,L*0.2)
        return s.torna(a,([(0,0)] if kap else [])+[(r-p,0),(r,p),(r2,L-p),(r2-p,L)]+([(0,L)] if kap else []),mat,n,M)
    def boru(s,yol,r,mat,n=8,kapali=False,kap=True):
        """yol boyunca boru. r: sayi ya da nokta basina dizi"""
        Y=np.asarray(yol,float); K=len(Y); R=np.broadcast_to(np.asarray(r,float),(K,)); t=np.gradient(Y,axis=0) if not kapali else np.roll(Y,-1,0)-np.roll(Y,1,0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-12; x=birim(np.cross(t[0],[0,0,1] if abs(t[0][2])<0.9 else [1,0,0])); C=[]
        for i in range(K): x=birim(x-t[i]*(x@t[i])); y=np.cross(t[i],x); a=np.linspace(0,2*np.pi,n,endpoint=False); C.append(Y[i]+R[i]*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y))
        V=np.concatenate(C); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Y,axis=0),axis=1))]; sc=olcek(mat); tur=max(1,round(2*np.pi*R.max()/sc[1])); F=[];UV=[]; o=s.r.random(2); son=K if kapali else K-1
        for i in range(son):
            i2=(i+1)%K; d2=d[i2] if i2 else d[-1]+np.linalg.norm(Y[0]-Y[-1])
            for j in range(n): F.append([i*n+j,i*n+(j+1)%n,i2*n+(j+1)%n,i2*n+j]); UV+=[(d[i]/sc[0]+o[0],j/n*tur+o[1]),(d[i]/sc[0]+o[0],(j+1)/n*tur+o[1]),(d2/sc[0]+o[0],(j+1)/n*tur+o[1]),(d2/sc[0]+o[0],j/n*tur+o[1])]
        if kap and not kapali:
            a=np.linspace(0,2*np.pi,n,endpoint=False); q=[(np.cos(k)*R[0]/sc[0],np.sin(k)*R[0]/sc[1]) for k in a]; F+=[list(range(n))[::-1],[(K-1)*n+j for j in range(n)]]; UV+=q[::-1]+q
        return s.ekle(V,F,UV,mat)
    def supur(s,prof,yol,mat,normal,kapali=False,uc=False):
        """kalip/pervaz: prof [(a,b)] - a: normal yonunde cikinti, b: yola dik (sol) yon. yol: duzlemsel kirik cizgi (gonyeli). normal: yol noktasi basina ya da tek vektor.
        Yol, normal'e bakildiginda soldan saga degil: b ekseni = normal x ilerleme"""
        Y=np.asarray(yol,float); K=len(Y); P=np.asarray(prof,float); Nn=np.broadcast_to(np.asarray(normal,float),(K,3)); m=len(P); C=[]; sg=[birim(Y[(i+1)%K]-Y[i]) for i in range(K if kapali else K-1)]
        for i in range(K):
            if kapali: a,b=sg[i-1],sg[i]
            else: a,b=(sg[i-1] if i>0 else sg[0]),(sg[i] if i<K-1 else sg[-1])
            na,nb=np.cross(Nn[i],a),np.cross(Nn[i],b); q=na+nb; q=q/(q@q)*2 if q@q>1e-9 else na; C.append(Y[i]+P[:,0][:,None]*Nn[i]+P[:,1][:,None]*q)
        V=np.array(C); pl=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; sc=olcek(mat); F=[];UV=[]; W=[]; k=0; ox=s.r.random()*5; oy=s.r.random()*5
        for i in range(K if kapali else K-1):
            i2=(i+1)%K; t=sg[i]; A,B=V[i],V[i2]; ua,ub=(A-Y[i])@t,np.linalg.norm(Y[i2]-Y[i])+(B-Y[i2])@t
            W+=list(A)+list(B)                                      # her parca kendi koseleri (gonye keskin kalir)
            for j in range(m-1): F.append([k+j,k+m+j,k+m+j+1,k+j+1]); UV+=[(ua[j]/sc[0]+ox,pl[j]/sc[1]+oy),(ub[j]/sc[0]+ox,pl[j]/sc[1]+oy),(ub[j+1]/sc[0]+ox,pl[j+1]/sc[1]+oy),(ua[j+1]/sc[0]+ox,pl[j+1]/sc[1]+oy)]
            k+=2*m; ox+=1.37
        if uc and not kapali:
            for ii,ters in((0,False),(K-1,True)): W+=list(V[ii]); f=[k+j for j in range(m)]; f=f if ters else f[::-1]; F.append(f); q=[(P[j,0]/sc[0],P[j,1]/sc[1]) for j in range(m)]; UV+=q if ters else q[::-1]; k+=m
        return s.ekle(np.array(W),F,UV,mat)
    def izgara(s,P,mat,uv=None,ters=False,iki=False,uvol=None):
        """P (a,b,3) yuzey izgarasi. uv (a,b,2) bos ise yay uzunluguna gore"""
        P=np.asarray(P,float); a,b=P.shape[:2]
        if uv is None:
            sc=uvol or olcek(mat); du=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0))]/sc[0]; dv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1))]/sc[1]; uv=np.stack(np.broadcast_arrays(du[None,:],dv[:,None]),-1)
        i=(np.arange(a-1)[:,None]*b+np.arange(b-1)[None,:]).reshape(-1); F=np.stack([i,i+1,i+b+1,i+b],1); F=F[:,::-1] if ters else F; U_=np.asarray(uv,float).reshape(-1,2); s.ekle(P.reshape(-1,3),F,U_[F].reshape(-1,2),mat)
        if iki: s.ekle(P.reshape(-1,3),F[:,::-1],U_[F[:,::-1]].reshape(-1,2),mat)
        return s
    # ------------------------------------------------ cikti
    def diz(s): return np.concatenate(s.V),np.concatenate(s.L).astype(int),np.concatenate(s.T).astype(int),np.concatenate(s.UV),np.concatenate(s.M).astype(int)
    def sinir(s): V=np.concatenate(s.V); return V.min(0),V.max(0)
    def ucgen(s): return int((np.concatenate(s.T)-2).sum())

def normaller(V,L,T,aci=48):
    """alan agirlikli, aciyla sinirli kose normalleri (her yuz kosesi icin)"""
    b=np.r_[0,np.cumsum(T)]; f=np.repeat(np.arange(len(T)),T); sira=np.arange(len(L))-b[f]; ileri=np.where(sira==T[f]-1,b[f],np.arange(len(L))+1); A=np.zeros((len(T),3)); np.add.at(A,f,np.cross(V[L],V[L[ileri]])); al=np.linalg.norm(A,axis=1)+1e-20; n=A/al[:,None]
    o=np.argsort(L,kind='stable'); say=np.bincount(L,minlength=len(V)); bas=np.r_[0,np.cumsum(say)]; k=say[L]; i=np.repeat(np.arange(len(L)),k); ic_=np.arange(k.sum())-np.repeat(np.r_[0,np.cumsum(k)[:-1]],k); j=o[bas[L[i]]+ic_]; fi,fj=f[i],f[j]; ok=(n[fi]*n[fj]).sum(1)>math.cos(math.radians(aci)); R=np.zeros((len(L),3)); np.add.at(R,i[ok],A[fj[ok]]); return R/(np.linalg.norm(R,axis=1,keepdims=True)+1e-20)

def nesne(ad,o,aci=48,koken=(0,0,0),bagla=None):
    """Orgu -> Blender nesnesi (malzemeler ada gore)"""
    import bpy
    V,L,T,UV,M=o.diz(); V=V-np.asarray(koken,float); N=normaller(V,L,T,aci); me=bpy.data.meshes.new(ad); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype(np.int32)); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(T)[:-1]].astype(np.int32)); me.polygons.foreach_set('loop_total',T.astype(np.int32)); me.polygons.foreach_set('material_index',M.astype(np.int32))
    me.uv_layers.new(name='UV'); me.uv_layers[0].data.foreach_set('uv',UV.astype(np.float32).ravel())
    for m in o.mat: me.materials.append(malzeme(m))
    me.update(); me.validate(clean_customdata=False); me.polygons.foreach_set('use_smooth',np.ones(len(T),bool)); 
    if len(me.loops)==len(N): me.normals_split_custom_set(N.astype(np.float32).tolist())
    else: print('UYARI',ad,'gecersiz yuz atildi',len(N)-len(me.loops))
    ob=bpy.data.objects.new(ad,me); ob.location=koken; bpy.context.scene.collection.objects.link(ob)
    if bagla: ob.parent=bagla
    return ob

_mal={}
def malzeme(ad):
    import bpy
    m=bpy.data.materials.get(ad)
    if m: return m
    m=bpy.data.materials.new(ad); m.use_nodes=True; return m

def temizle():
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)

def fbx(yol,nesneler,anim=False,iskelet=False):
    """Unity'ye (x,z,y) olarak oturan FBX: once z ekseninde 180 derece dondurulur"""
    import bpy; from mathutils import Matrix
    R=Matrix.Rotation(math.pi,4,'Z'); bpy.ops.object.select_all(action='DESELECT')
    for o in nesneler:
        if o.parent is None and o.type=='MESH': 
            o.data=o.data.copy(); o.data.transform(R@Matrix.Identity(4)); o.location=R@o.location
        o.select_set(True)
    os.makedirs(os.path.dirname(yol),exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=yol,use_selection=True,object_types={'MESH','ARMATURE','EMPTY'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',bake_space_transform=not iskelet,axis_forward='-Z',axis_up='Y',use_mesh_modifiers=True,mesh_smooth_type='OFF',use_tspace=False,add_leaf_bones=False,bake_anim=anim,path_mode='STRIP',embed_textures=False)
    for o in nesneler:
        if o.parent is None and o.type=='MESH': o.data.transform(R); o.location=R@o.location
