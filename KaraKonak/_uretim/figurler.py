# -*- coding: utf-8 -*-
"""Hareketsiz figurler: sandalyedeki Nine Safiye (iki bas pozu) ve porselen bebekler. python figurler.py nine|bebek|doku"""
import sys
from insan import *
from hareket import donus
from doku_ortak import gurultu,yumusak,renk,srgb,kar,bulanik,normal
from doku_ozel import ham
from scipy import ndimage as nd
from scipy.spatial import cKDTree
VT=temel()[1]; TH=temel()
def poz(K,Y,don=None):
    D={}
    for k,(a,b,u) in K.items():
        g=np.eye(3) if u is None else D[u]; R=donus(g@(b-a),vek(*Y[k]))@g if k in Y else g
        if don and k in don: x=birim(R@(b-a)); c=math.radians(don[k]); k_=np.array([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]); R=(np.eye(3)+math.sin(c)*k_+(1-math.cos(c))*k_@k_)@R
        D[k]=R
    return D
def fk(K,D,H):
    P={}
    for k,(a,b,u) in K.items(): P[k]=a if u is None else (np.asarray(H,float) if k=='kalca' else P[u]+D[u]@(a-K[u][0]))
    return P
def deri_uygula(V,W,ad,K,D,H): P=fk(K,D,H); return sum(W[:,i:i+1]*((V-K[k][0])@D[k].T+P[k]) for i,k in enumerate(ad) if W[:,i].max()>0)
def iki(k,a): return {k+'_L':a,k+'_R':(-a[0],a[1],a[2])}
def yumru(K,Y,ac=(35,45,35)):
    """parmaklari kivir"""
    pass
class Fig:
    def __init__(s,H,boy):
        V=insan(H); b=np.unique(np.concatenate([f for f,_ in grup('body')])); z=V[b][:,2]; s.ol=boy/(z.max()-z.min()); s.V=(V-[0,0,z.min()])*s.ol; s.b=b; s.K=iskelet(s.V); s.W,s.ad=agirlik(s.K); s.G={c:s.V[np.unique(np.concatenate([f for f,_ in grup(f'helper-{c}-eye')]))].mean(0) for c in 'lr'}; s.gr=(lambda q:(q[:,2].max()-q[:,2].min())/2)(s.V[np.unique(np.concatenate([f for f,_ in grup('helper-l-eye')]))]); s.o=Orgu(3)
    def pz(s,Y,H,don=None): s.D=poz(s.K,Y,don); s.H=vek(*H); return s
    def d(s,V,W): return deri_uygula(V,W,s.ad,s.K,s.D,s.H)
    def ekle(s,F,mat,V=None,W=None,uv=None,olc=None,ters=False):
        """yuz listesini poz vererek Orgu'ya ekler"""
        V=s.V if V is None else V; W=s.W if W is None else W; v,f,u,w,k=ayikla(F,V,W); p=s.d(v,w)
        for n in(3,4):
            q=[i for i in range(len(f)) if len(f[i])==n]
            if q: U_=[tuple(VT[x]) for i in q for x in u[i]] if uv is None else [uv(v[x]) for i in q for x in f[i]]; s.o.ekle(p,[f[i][::-1] if ters else f[i] for i in q],U_ if not ters else [x for i in q for x in [tuple(VT[y]) for y in u[i]][::-1]],mat)
        return p
    def sec(s,g,kos): return [(f,u) for f,u in grup(g) if kos(s.V[f].mean(0),{a:w for a,w in zip(s.ad,s.W[f].mean(0)) if w>0.01})]
    def goz(s,mat,kis=1.0,bak=(0,0)):
        import esya1
        for c in 'lr':
            p=s.G[c]; k=s.ad.index('kafa'); w=np.zeros((1,len(s.ad))); w[0,k]=1; q=s.d(p[None],w)[0]; R=s.D['kafa']; B=np.eye(4); ax=R@vek(math.sin(bak[0]),-1,math.sin(bak[1])); z=birim(ax); x=birim(np.cross(R@vek(0,0,1),z)); B[:3,:3]=np.stack([x,np.cross(z,x),z],1); B[:3,3]=q; n=16; V=[];U_=[]
            for i in range(9): t=math.pi*0.55*i/8; [ (V.append(s.gr*vek(math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t))),U_.append((0.5+0.49*min(1,t/1.57)*math.cos(a),0.5+0.49*min(1,t/1.57)*math.sin(a)))) for a in np.linspace(0,2*math.pi,n+1)]
            V=(np.c_[np.array(V),np.ones(len(V))]@B.T)[:,:3]; F=[[i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1] for i in range(8) for j in range(n)]; s.o.ekle(V,F,[U_[x] for f in F for x in f],mat)
def seyrelt(o,oran):
    """Orgu'yu Blender'in kenar daraltmasiyla sadelestirir (uv + malzeme korunur)"""
    import bpy
    b=nesne('sd',o); b.modifiers.new('d','DECIMATE').ratio=oran; e=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); y=Orgu(1); V=np.array([v.co for v in e.vertices]); uv=e.uv_layers[0].data; mt=[m.name for m in b.data.materials]
    for m in set(p.material_index for p in e.polygons):
        for n in(3,4):
            q=[p for p in e.polygons if p.material_index==m and p.loop_total==n]
            if q: y.ekle(V,[list(p.vertices) for p in q],[tuple(uv[i].uv) for p in q for i in p.loop_indices],mt[m].split('.')[0])
    bpy.data.objects.remove(b); return y
def ortu(P0,nx,ny,igne,engel,kare=75,mass=0.3,bend=0.5,t=1):
    """kumas simulasyonu: P0 (ny+1,nx+1,3) baslangic; igne: sabit kose dizini"""
    import bpy
    for o in engel: o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=0.007; o.collision.cloth_friction=25; o.collision.damping=0.6
    F=[(j*(nx+1)+i,(j+1)*(nx+1)+i,(j+1)*(nx+1)+i+1,j*(nx+1)+i+1) for j in range(ny) for i in range(nx)]; me=bpy.data.meshes.new('k'); me.from_pydata(P0.reshape(-1,3).tolist(),[],F); k=bpy.data.objects.new('k',me); bpy.context.scene.collection.objects.link(k); c=k.modifiers.new('k','CLOTH'); S=c.settings; S.quality=8; S.mass=mass; S.air_damping=2; S.tension_stiffness=20; S.compression_stiffness=14; S.shear_stiffness=6; S.bending_stiffness=bend; c.collision_settings.distance_min=0.007; c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=0.004; c.point_cache.frame_end=kare+5
    if len(igne): g=k.vertex_groups.new(name='i'); g.add([int(i) for i in igne],1.0,'REPLACE'); S.vertex_group_mass='i'
    for f in range(1,kare+1): bpy.context.scene.frame_set(f)
    P=np.array([v.co for v in k.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]).reshape(ny+1,nx+1,3); bpy.data.objects.remove(k); return P
def ciftyuz(o,P,mat,uv,kal=0.004):
    """kalinligi olan kumas: ust + alt yuz"""
    a=np.gradient(P,axis=1); b=np.gradient(P,axis=0); N=np.cross(a,b); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; o.izgara(P,mat,uv=uv,ters=True); o.izgara(P+N*kal,mat,uv=uv)
def kum(s,F,pay,t=1,guc=0.0,frek=26):
    """yuzleri normal boyunca disari iter (kumas kalinligi) + kiris"""
    N=kose_normal(s.V,[f for f,_ in F]); g=Gurultu3(t).fbm(s.V*[1,1,0.4],frek,3); V=s.V+N*(pay+guc*g)[:,None]; return V
def nine(ek,kafa,kd):
    H={}; 
    for kl,w in(('averageweight',0.35),('minweight',0.65)):
        for k,v in makro('female',{'old':1.0},'minmuscle',kl,('minheight',0.35),('uncommonproportions',0.3)).items(): H[k]=H.get(k,0)+v*w
    H.update({'head-age-incr':1.0,'head-fat-decr':0.8,'lr:cheek-volume-decr':0.9,'chin-prognathism-incr':0.4,'nose-hump-incr':0.7,'nose-scale-vert-incr':0.4,'nose-point-down':0.5,'mouth-lowerlip-volume-decr':1.0,'mouth-upperlip-volume-decr':1.0,'eye-left-closure':0.55 if ek else 0.9,'eye-right-closure':0.55 if ek else 0.9,'mouth-open':0.55 if ek else 0.12,'lr:hand-fingers-diameter-decr':0.6})
    s=Fig(H,1.56); K=s.K; s.pz({'kalca':(0,0.22,1),'bel':(0,0.20,1),'sirt':(0,0.10,1),'gogus':(0,-0.10,1),'boyun':(0,-0.45,1) if not ek else (0,-0.20,1),**kafa,**iki('bacak',(0.10,-1,0.02)),**iki('baldir',(0.02,-0.12,-1)),**iki('ayak',(0.05,-1,-0.30)),**iki('kol',(0.34,-0.22,-0.95)),**iki('onkol',(0.08,-1,-0.02)),**iki('el',(-0.02,-1,-0.10)),**{f'p{p}{q}_{y}':(0,-0.85 if q==1 else -0.45,-0.35 if q==1 else -0.9) for p in range(2,6) for q in(1,2,3) for y in 'LR'},**{f'p1{q}_{y}':((-0.55 if y=='L' else 0.55),-0.75,-0.35) for q in(1,2,3) for y in 'LR'}},(0,0.085,0.50+0.075),kd)
    s.ekle(s.sec('body',lambda c,w:w.get('kafa',0)+w.get('boyun2',0)+w.get('boyun',0)+w.get('cene',0)>0.5 or sum(v for k,v in w.items() if k[:3]=='el_' or (k[0]=='p' and k[1].isdigit()))>0.4),'Nine_Deri'); s.goz('Nine_Goz')
    D=np.unique(np.concatenate([f for f,_ in grup('helper-upper-teeth')])); (s.ekle(grup('helper-lower-teeth'),'Dis'),s.ekle(grup('helper-upper-teeth'),'Dis')) if ek else None
    kz=K['bel'][0][2]; m=lambda p:(p[0]/0.4+p[1]/0.8,p[2]/0.4); F=s.sec('helper-tights',lambda c,w:c[2]>kz-0.14 and sum(v for k,v in w.items() if k[:3] in('bac','bal','aya','par','el_'))<0.4 and not(c[2]>K['boyun'][0][2]+0.03)); s.ekle(F,'Yun_Siyah',kum(s,F,0.017,3,0.008,20),uv=m)
    F=s.sec('helper-tights',lambda c,w:sum(v for k,v in w.items() if k[:3] in('bac','bal'))>=0.35 and w.get('ayak_L',0)+w.get('ayak_R',0)<0.5); s.ekle(F,'Yun_Siyah',kum(s,F,0.026,4,0.008,18),uv=m); s.ekle(s.sec('body',lambda c,w:w.get('ayak_L',0)+w.get('ayak_R',0)+w.get('parmak_L',0)+w.get('parmak_R',0)>0.45),'Deri_Siyah',kum(s,grup('body'),0.006,5))
    return s
def koltuk_engel():
    e=Orgu(1); e.ks((-0.27,-0.26,0.40),(0.27,0.24,0.46),'x',0.02); [e.ks((x-0.03,-0.33,0.60),(x+0.03,0.2,0.655),'x',0.01) for x in(-0.30,0.30)]; e.ks((-0.25,0.24,0.5),(0.25,0.30,1.22),'x',0.01); e.ks((-2,-2,-0.05),(2,2,0.0),'x',0); return nesne('sand',e)
def battaniye(s):
    """dizlerden yere inen orgu battaniye; ust kenari kucakta sabit"""
    temizle(); b=nesne('b',s.o); nx,ny=40,68; W,L=0.62,1.06; X,T=np.meshgrid(np.linspace(-0.5,0.5,nx+1),np.linspace(0,1,ny+1)); P=np.stack([X*W,-0.045-L*T,0.735+0.02*np.cos(X*9)+0.0*T],-1); P=ortu(P,nx,ny,range(nx+1),[b,koltuk_engel()],85,0.4,0.5); return P,np.stack([X*W/0.42,-T*L/0.42],-1)
def sal(s,ek):
    """bas ve omuzlari orten sal: on kenari alinda sabit, gerisi serbest dokulur"""
    temizle(); b=nesne('b',s.o); ka=s.ad.index('kafa'); w=np.zeros((1,len(s.ad))); w[0,ka]=1; z=s.V[s.b][:,2].max(); on=s.d(vek(0,s.G['l'][1]-0.012,s.G['l'][2]+0.062)[None],w)[0]; te=s.d(vek(0,s.K['kafa'][0][1]+0.02,z+0.012)[None],w)[0]; nx,ny=78,70; W,L=1.30,1.12; X,T=np.meshgrid(np.linspace(-0.5,0.5,nx+1),np.linspace(0,1,ny+1)); P=np.stack([X*W,on[1]-0.004+T*L,np.maximum(on[2]+0.012,te[2]+0.014)-0.35*(X*W)**2+0.0*T],-1); d=np.clip(T*L/0.10,0,1); P[...,2]=np.minimum(P[...,2],on[2]+0.010+(te[2]+0.02-on[2])*np.sin(d*math.pi/2)-0.35*(X*W)**2)
    ig=[i for i in range(nx+1) if abs(X[0,i]*W)<0.028]; P=ortu(P,nx,ny,ig,[b,koltuk_engel()],80,0.25,0.35,2); return P,np.stack([X*W/0.45,-T*L/0.45],-1)
def nine_yap(k):
    A=os.path.dirname(U)+'/Assets/Modeller/Karakter'; os.makedirs(A,exist_ok=True); ek=k=='B'
    s=nine(1,{'boyun2':(0.0,-0.25,1),'kafa':(-0.12,0.02,1)},{'boyun2':-38}) if ek else nine(0,{'boyun2':(0.05,-0.9,0.6),'kafa':(0.22,-0.75,0.70)},{}); o=Orgu(2); P,uv=battaniye(s); ciftyuz(o,P,'Battaniye',uv,0.006); P,uv=sal(s,ek); ciftyuz(o,P,'Yun_Sal',uv,0.003); o.kat(s.o); temizle(); from onar import onar; print(onar([('n',o,(0,0,0))])); fbx(f'{A}/Nine_{k}.fbx',[nesne('Nine_'+k,o)]); print('Nine_'+k,o.ucgen(),flush=True)
def bebek(ad,t,elb,sac,otur=True,kirik=False,kurdele=False,boy=0.48):
    import esya1; r=np.random.default_rng(t); H=makro('female',{'child':0.45,'baby':0.55},'averagemuscle','averageweight',('minheight',0.0),('idealproportions',0.0)); H.update({'head-round':0.5,'lr:cheek-volume-incr':0.7,'lr:eye-scale-incr':0.9,'mouth-scale-horiz-decr':0.6,'mouth-upperlip-volume-incr':0.6,'nose-volume-decr':0.4,'lr:hand-fingers-diameter-incr':0.2}); s=Fig(H,boy); K=s.K
    Y={'kalca':(0,0.04,1),'gogus':(0,-0.02,1),'kafa':(0.14*r.normal(),-0.02,1),**iki('kol',(0.62,-0.42,-0.78)),**iki('onkol',(0.10,-0.86,-0.35)),**iki('el',(0.0,-0.95,-0.15))}; Y.update({**iki('bacak',(0.24,-1,-0.04)),**iki('baldir',(0.12,-1,-0.10)),**iki('ayak',(0.10,-0.75,0.72)),**iki('parmak',(0.10,-0.62,0.80))} if otur else {**iki('bacak',(0.10,-0.02,-1)),**iki('baldir',(0.03,0.02,-1))}); s.pz(Y,(0,0,0.0575*boy/0.48+0.012) if otur else K['kalca'][0]-[0,0,0],{'kafa':r.uniform(-14,14)})
    kz=K['kalca'][0][2]; ic=lambda c,w:sum(v for k,v in w.items() if k in('sirt','bel','kalca') or (k=='gogus' and c[2]<K['boyun'][0][2]-0.03*boy/0.48))>0.5; F=s.sec('body',lambda c,w:not ic(c,w) and w.get('ayak_L',0)+w.get('ayak_R',0)+w.get('parmak_L',0)+w.get('parmak_R',0)<0.5)
    if kirik: c0=s.G['l']+vek(0.012,-0.01,0.022)*boy/0.48; g=Gurultu3(t); rd=0.031*boy/0.48; F=[(f,u) for f,u in F if np.linalg.norm((s.V[f].mean(0)-c0)*[1,0.55,1])>rd*(1+0.16*float(g(s.V[f].mean(0)[None],24*0.48/boy)[0]))]; 
    bas=lambda f:s.W[f].mean(0)[[s.ad.index('kafa'),s.ad.index('cene')]].sum()>0.5; oB=Orgu(5); oG=s.o; s.o=oB; s.ekle([q for q in F if bas(q[0])],'Porselen_Bebek'); (s.ekle([q for q in F if bas(q[0])],'Siyah',kum(s,grup('body'),-0.0028),ters=True) if kirik else None); s.goz('Bebek_Goz',bak=(r.normal(0,0.08),0.0)); s.o=oG; s.ekle([q for q in F if not bas(q[0])],'Porselen_Bebek'); s.ekle(s.sec('body',lambda c,w:w.get('ayak_L',0)+w.get('ayak_R',0)+w.get('parmak_L',0)+w.get('parmak_R',0)>=0.5),'Deri_Siyah',kum(s,grup('body'),0.0035,5))
    m=lambda p:(p[0]/0.42+p[1]/0.7,p[2]/0.42); F=s.sec('helper-tights',lambda c,w:c[2]>K['bel'][0][2]-0.01 and c[2]<K['boyun'][0][2]+0.002 and sum(v for k,v in w.items() if k[:3] in('bac','bal','el_'))<0.3); s.ekle(F,elb,kum(s,F,0.0045,7,0.0012,60),uv=m)
    # etek
    c=s.d(vek(0,0,K['bel'][0][2]+0.004)[None]+[0,K['bel'][0][1]*0.5,0],np.eye(len(s.ad))[[s.ad.index('bel')]])[0]; n=72; k0=boy/0.48; A=np.linspace(0,2*math.pi,n+1); G=np.zeros((12,n+1,3))
    for j in range(12):
        t_=j/11; 
        for i,a in enumerate(A):
            q=0.050*k0+(0.135*k0 if otur else 0.085*k0)*t_**0.75; f=0.006*k0*t_*math.sin(14*a)+0.004*k0*t_*math.sin(5*a+t); G[j,i]=c+vek((q+f)*math.cos(a)*1.05,(q+f)*math.sin(a)*(0.95+(0.35*t_ if otur and math.sin(a)<0 else 0)),(-0.13*k0*t_*(1 if not otur else 0.62+0.25*(math.sin(a)>0))) if not otur else 0)
            if otur: z=c[2]+(0.052*k0-c[2])*t_**1.4 if math.sin(a)<0.1 and abs(math.cos(a))<0.75 else c[2]+(0.006-c[2])*min(1,t_*1.25)**1.2; G[j,i,2]=z+0.002*math.sin(9*a)*t_
    uv=np.stack(np.meshgrid(np.linspace(0,2.2*k0,n+1),np.linspace(0,-0.42*k0,12)),-1); s.o.izgara(G[::-1],elb,uv=uv[::-1],iki=False); s.o.izgara(G[::-1]-[0,0,0.001],elb,uv=uv[::-1],ters=True); s.o.boru([c+vek(0.052*k0*math.cos(a)*1.05,0.052*k0*math.sin(a),0.002) for a in np.linspace(0,2*math.pi,25)[:-1]],0.0045*k0,'Kadife_Kirmizi' if kurdele else 'Keten',6,kapali=True); lb=G[-1][:-1]; s.o.boru([vek(*p) for p in lb[::2]],0.003*k0,'Keten',5,kapali=True)
    # sac: basi saran kabuk + lule
    ka=s.ad.index('kafa'); zg=s.G['l'][2]; F=s.sec('body',lambda c,w:w.get('kafa',0)>0.9 and c[2]>zg+(0.040-0.62*min(max(c[1]-s.G['l'][1]+0.004*k0,0),0.055*k0))*k0*0.82 and not (kirik and np.linalg.norm((c-(s.G['l']+vek(0.012,-0.01,0.022)*k0))*[1,0.55,1])<0.030*k0)); s.ekle(F,sac,kum(s,F,0.0052*k0,9,0.0016*k0,70),uv=lambda p:(math.atan2(p[0],p[1]-K['kafa'][0][1])*0.9,p[2]/0.12)); Rk=s.D['kafa']; w=np.zeros((1,len(s.ad))); w[0,ka]=1
    for i in range(17):
        a=math.radians(-118+236*i/16)+math.pi/2; p=vek(0.056*k0*math.cos(a)*1.04,K['kafa'][0][1]+0.012*k0+0.060*k0*math.sin(a),zg+0.006*k0); q=s.d(p[None],w)[0]; L=r.uniform(0.070,0.10)*k0; h=[q+vek(math.cos(a),math.sin(a),0)*0.003*k0+vek(0.0058*k0*math.cos(x*15+i),0.0058*k0*math.sin(x*15+i),-L*x)+Rk@vek(0,0,0.0) for x in np.linspace(0,1,24)]; esya1.tup(s.o,h,np.linspace(0.0062,0.0034,24)*k0,sac,6)
    if kurdele:
        import esya3; o=esya3.E['Kurdele'](); M=np.eye(4); q=s.d((vek(0.0,K['kafa'][0][1]+0.0,s.V[s.b][:,2].max()+0.006)+vek(0.022,-0.004,-0.004)*k0)[None],w)[0]; M[:3,:3]=Rk@D4(rx=28)[:3,:3]*0.70*k0; M[:3,3]=q; s.o.kat(o,M)
    y=seyrelt(s.o,0.26); y.kat(seyrelt(oB,0.62)); return y
def bebek_yap():
    A=os.path.dirname(U)+'/Assets/Modeller/Karakter'; os.makedirs(A,exist_ok=True)
    for ad,a in {'Bebek_1':(1,'K_Bebek','Bebek_Sac',True),'Bebek_2':(2,'Kadife_Yesil','Bebek_SacKoyu',True),'Bebek_3':(3,'K_Cocuk','Bebek_SacKoyu',True,True),'Bebek_Kurdeleli':(4,'Keten','Bebek_SacKoyu',True,False,True),'Bebek_Ayakta':(6,'K_Misafir','Bebek_Sac',False),'Bebek_Ayakta2':(8,'Kadife_Kirmizi','Bebek_SacKoyu',False,True)}.items(): o=bebek(ad,*a); temizle(); from onar import onar; onar([(ad,o,(0,0,0))]); fbx(f'{A}/{ad}.fbx',[nesne(ad,o)]); print(ad,o.ucgen(),o.sinir()[0].round(2),o.sinir()[1].round(2),flush=True)
def doku():
    n=2048; H=makro('female',{'old':1.0},'minmuscle','averageweight'); s=Fig(H,1.56); F=grup('body'); P,N,M=uv_harita(s.V,[f for f,_ in F],[u for _,u in F],VT,n); g,g2=Gurultu3(7),Gurultu3(8); a=g.fbm(P,9,5); b=g2.fbm(P,30,4); c=g.fbm(P,150,3); dg=np.min([np.linalg.norm((P-(s.G[k]+[0,-0.01,0]))*[0.8,0.6,1],axis=-1) for k in 'lr'],0); R=np.ones((n,n,3),np.float32)*renk('#6f6a5e'); R=kar(R,renk('#4a4440'),yumusak(a,-0.2,1.6)*0.8); R=kar(R,renk('#857b68'),yumusak(b,0.3,1.8)*0.4); R=kar(R,renk('#33241c'),np.clip(np.exp(-(dg/0.024)**2)*0.95,0,1)); R=kar(R,renk('#3a2230'),yumusak(-a,0.6,1.8)*0.5); R*=(1+0.08*c)[...,None]; al=np.maximum(0,1-np.abs(g2.fbm(P*[0.55,0.55,1.7]+2.2,42,3))*7); R=kar(R,renk('#3a2c22'),al*0.55); h=1.1*b+c-3.2*al; ham('Nine_Deri',srgb(tasir(np.clip(R,0,1).astype(np.float32),M)),normal(tasir(h.astype(np.float32),M),0.6)*0.5+0.5,(np.zeros((n,n)),tasir(np.clip(0.26+0.06*b,0.05,0.7).astype(np.float32),M)),'Karakter')
    m=1024; H=makro('female',{'child':0.45,'baby':0.55},'averagemuscle','averageweight',('minheight',0),('idealproportions',0)); s=Fig(H,0.48); P,N,M=uv_harita(s.V,[f for f,_ in F],[u for _,u in F],VT,m); D=np.unique(np.concatenate([f for f,_ in grup('helper-upper-teeth')])); ag=s.V[D].mean(0); a=g.fbm(P,20,4); b=g2.fbm(P,90,3); R=np.ones((m,m,3),np.float32)*renk('#d9cbb2'); R=kar(R,renk('#a08a66'),yumusak(a,0.2,2.0)*0.55); ck=np.maximum(0,1-np.abs(g2.fbm(P+1.7,26,3))*34)*yumusak(g(P,9),0.25,0.7); R=kar(R,renk('#1c130c'),np.clip(ck*1.3,0,0.95))
    for q in 'lr': y=vek((1 if s.G[q][0]>0 else -1)*0.030,ag[1]-0.004,ag[2]+0.008); R=kar(R,renk('#b0524a'),np.exp(-(np.linalg.norm((P-y)*[1,0.6,1],axis=-1)/0.0135)**2)*0.55); d=(P-s.G[q])*[1,0.4,1]; e=np.linalg.norm(d,axis=-1); R=kar(R,renk('#1d120e'),np.exp(-((e-s.gr*1.02)/0.0014)**2)*0.9*(d[...,2]>-0.001)*(np.abs(P[...,0])>abs(s.G[q][0])*0.45)*(P[...,0]*s.G[q][0]>0)); R=kar(R,renk('#2b1a10'),np.exp(-((d[...,2]-0.0195+28*d[...,0]**2)/0.0011)**2)*(np.abs(d[...,0])<0.0085)*(P[...,0]*s.G[q][0]>0)*(N[...,1]<0.2)*0.85)
    dm=np.linalg.norm((P-(ag+[0,-0.012,-0.001]))*[0.85,0.5,1.9],axis=-1); R=kar(R,renk('#7a1518'),np.exp(-(dm/0.0095)**4)*0.9); ham('Porselen_Bebek',srgb(tasir(np.clip(R,0,1).astype(np.float32),M)),normal(tasir((-ck*3+0.15*b).astype(np.float32),M),0.8)*0.5+0.5,(np.zeros((m,m)),tasir(np.clip(0.80-0.5*ck-0.15*yumusak(a,0.2,2),0,1).astype(np.float32),M)),'Karakter')
    n=256; Y,X=np.mgrid[-1:1:n*1j,-1:1:n*1j].astype(np.float32); r=np.hypot(X,Y); t=np.arctan2(Y,X)
    for ad,i0,sk in(('Bebek_Goz','#27475c','#cfc7b6'),('Nine_Goz','#8d9590','#9a8c6a')): R=np.ones((n,n,3),np.float32)*renk(sk); R=kar(R,renk('#5e4a3a'),yumusak(r,0.5,1)*0.6); ir=yumusak((0.52 if ad[0]=='B' else 0.36)-r,0,0.03); R=kar(R,renk(i0),ir); R=kar(R,renk('#0a0d10'),ir*yumusak(np.sin(t*30),0,1)*0.5); R=kar(R,renk('#020202') if ad[0]=='B' else renk('#6c7470'),yumusak((0.24 if ad[0]=='B' else 0.12)-r,0,0.02)); ham(ad,srgb(R),None,(np.zeros((n,n)),np.full((n,n),0.95)),'Karakter')
    n=512; rg=np.random.default_rng(4); k=nd.gaussian_filter1d(rg.normal(0,1,n),0.8,mode='wrap')[None,:]; e=gurultu(n,n/3,2,seed=3); y,x=np.mgrid[0:n,0:n]; k=nd.map_coordinates(np.repeat(k,n,0),[y,(x+e*5)%n],order=1,mode='wrap'); k=k/k.std()
    for ad,c,c2 in(('Bebek_Sac','#6b4a26','#2e1c0d'),('Bebek_SacKoyu','#1f130c','#080504')): R=kar(np.ones((n,n,3),np.float32)*renk(c),renk(c2),yumusak(-k,-0.6,1.4)); ham(ad,srgb(R),normal((k*2).astype(np.float32),1.0)*0.5+0.5,(np.zeros((n,n)),np.full((n,n),0.38)),'Karakter')
    n=1024; y,x=np.mgrid[0:n,0:n]; p=64; u=(x%p)/p-0.5; v=((y+np.abs(u)*p*0.6)%32)/32-0.5; h=np.cos(u*np.pi)**0.5*np.cos(v*np.pi)**0.6*6; g_=gurultu(n,n/3,2,seed=5); g3=gurultu(n,5,1.2,seed=6); ser=(y//128)%4; C=np.stack([renk(c) for c in('#4b1a16','#5e5138','#23301f','#3a2a1c')]); R=C[ser].astype(np.float32); R=kar(R,renk('#1a120b'),yumusak(g_,0,2)*0.5); R*=(0.72+0.07*h/2+0.08*g3)[...,None]; ham('Battaniye',srgb(np.clip(R,0,1)),normal((h+g3*0.6).astype(np.float32),0.9)*0.5+0.5,(np.zeros((n,n)),np.full((n,n),0.08)),'Kumas')
if __name__=='__main__':
    for i in sys.argv[1:]: dict(nineA=lambda:nine_yap('A'),nineB=lambda:nine_yap('B'),bebek=bebek_yap,doku=doku)[i]()
