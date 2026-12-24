# -*- coding: utf-8 -*-
"""Konagin mimarisi: duvarlar, lambriler, pervazlar, pencereler, merdivenler, cati, bodrum, dis cephe.
Cikti: Assets/Modeller/Ev.fbx, Kapilar.fbx + kapilar.json (menteseler)"""
import sys,json,math
from ortak import *
from plan import *

STIL={ # zemin, zemin acisi, duvar, lambri(yukseklik,malzeme,tur), pervaz malzemesi, kartonpiyer, tavan
 'antre':dict(z='Z_Mermer',d='K_Antre',l=(1.15,'A_Koyu','pano'),p='A_Koyu',t='T_Siva',kp=1.7,gobek=1.0),
 'salon':dict(z='Z_Balik',za=45,d='K_Salon',l=(0.95,'A_Koyu','pano'),p='A_Koyu',t='T_Siva',kp=1.4,gobek=0.75),
 'kutuphane':dict(z='Z_Balik',za=45,d='K_Kutuphane',l=(1.10,'A_Koyu','pano'),p='A_Koyu',t='T_Siva',kp=1.2,kaset=True),
 'koridor':dict(z='Z_Tahta',d='K_AltKoridor',l=(1.0,'A_Koyu','pano'),p='A_Koyu',t='T_Siva',kp=1.1),
 'koridor2':dict(z='Z_Tahta',d='K_UstKoridor',l=(0.95,'A_Koyu','pano'),p='A_Koyu',t='T_Siva',kp=1.1),
 'yemek':dict(z='Z_Balik',za=45,d='K_Yemek',l=(0.95,'A_Maun','pano'),p='A_Maun',t='T_Siva',kp=1.3,gobek=0.7),
 'mutfak':dict(z='Z_Karo',d='D_SivaYesil',l=(1.5,'D_Fayans','karo'),p='A_Yesil',t='T_Siva',kiris=(5,'A_Kaba')),
 'hizmetli':dict(z='Z_Tahta',za=90,d='K_Hizmetli',l=None,p='A_Orta',t='T_Siva'),
 'camasirlik':dict(z='Z_Karo',d='D_SivaMavi',l=(1.2,'D_Fayans','karo'),p='A_Yesil',t='T_Siva'),
 'ebeveyn':dict(z='Z_Tahta',d='K_Ebeveyn',l=(0.85,'A_Koyu','pano'),p='A_Koyu',t='T_Siva',kp=1.2,gobek=0.6),
 'giyinme':dict(z='Z_Tahta',d='K_Giyinme',l=None,p='A_Koyu',t='T_Siva',kp=0.8,sira=0.9),
 'cocuk':dict(z='Z_Tahta',d='K_Cocuk',l=(0.95,'A_Beyaz','lata'),p='A_Beyaz',t='T_Siva',kp=0.8),
 'bebek':dict(z='Z_Tahta',d='K_Bebek',l=None,p='A_Beyaz',t='T_Siva',kp=0.8,sira=0.85),
 'banyo':dict(z='Z_Altigen',d='D_SivaMavi',l=(1.65,'D_Fayans','karo'),p='A_Beyaz',t='T_Siva'),
 'misafir':dict(z='Z_Tahta',za=90,d='K_Misafir',l=None,p='A_Koyu',t='T_Siva',kp=1.0,sira=0.9),
 'dikis':dict(z='Z_Tahta',za=90,d='K_Dikis',l=None,p='A_Orta',t='T_Siva',kp=0.8),
 'nine':dict(z='Z_Tahta',za=90,d='K_Nine',l=(0.9,'A_Koyu','pano'),p='A_Koyu',t='T_Siva',kp=1.1),
 'bodrum':dict(z='Z_Tas',d='D_Tugla',l=None,p='A_Kaba',t='A_Kaba',kiris=(9,'A_Kaba')),
 'mahzen':dict(z='Z_Tas',d='D_Tugla',l=None,p='A_Kaba',t='D_Tugla',tonoz=(2.05,0.55)),
 'gizli':dict(z='Z_Tas',d='D_Tas',l=None,p='A_Kaba',t='A_Kaba',kiris=(5,'A_Kaba')),
}
PERVAZ=[(0,0),(0.016,0),(0.020,0.006),(0.020,0.022),(0.026,0.030),(0.026,0.078),(0.032,0.086),(0.036,0.096),(0.036,0.110),(0,0.112)]
SUPURGELIK=[(0.022,0),(0.022,0.125),(0.019,0.138),(0.012,0.146),(0.010,0.158),(0,0.162)]
KORNIS=[(0.150,0),(0.150,0.012),(0.135,0.018),(0.125,0.020),(0.110,0.034),(0.085,0.052),(0.062,0.080),(0.048,0.098),(0.030,0.104),(0.030,0.118),(0.014,0.124),(0.014,0.150),(0,0.150)]
SIRA=[(0,-0.032),(0.012,-0.030),(0.020,-0.018),(0.026,-0.006),(0.034,0.0),(0.034,0.012),(0.024,0.018),(0,0.018)]

parca={}
def P_(ad): 
    if ad not in parca: parca[ad]=Orgu(sum(map(ord,ad)))
    return parca[ad]
CARP=Orgu(7)         # gorunmez carpisma orgusu

class Duvar:
    """odanin bir duvari: yerel (u: soldan saga, v: yukari, a: oda icine) cercevesi"""
    def __init__(s,oda,kenar,o=None):
        o=o or ODALAR[oda]; x0,y0,x1,y1=ic(o); z=o['z']; s.o=o; s.H=o['h']; s.k=kenar
        s.O,s.U,s.N,s.L={'K':(vek(x0,y1,z),vek(1,0,0),vek(0,-1,0),x1-x0),'G':(vek(x1,y0,z),vek(-1,0,0),vek(0,1,0),x1-x0),'D':(vek(x1,y1,z),vek(0,-1,0),vek(-1,0,0),y1-y0),'B':(vek(x0,y0,z),vek(0,1,0),vek(1,0,0),y1-y0)}[kenar]
        s.engel=[]
        s.A=[((s.L-b,s.L-a) if kenar in 'GD' else (a,b))+(c,d,q) for a,b,c,d,q in kenar_acikliklari(o,kenar)]; s.A.sort(key=lambda t:t[0])
    def p(s,u,v,a=0.0): return s.O+s.U*u+vek(0,0,1)*v+s.N*a
    def kare(s,og,u0,v0,u1,v1,mat,a=0.0,du=0.0): 
        sc=olcek(mat); og.ekle([s.p(u0,v0,a),s.p(u1,v0,a),s.p(u1,v1,a),s.p(u0,v1,a)],[[0,1,2,3]],[((u0+du)/sc[0],v0/sc[1]),((u1+du)/sc[0],v0/sc[1]),((u1+du)/sc[0],v1/sc[1]),((u0+du)/sc[0],v1/sc[1])],mat)
    def delikli(s,og,v0,v1,mat,a=0.0,du=0.0,del_=None,u0=0,u1=None,ust=None):
        """v0-v1 bandini acikliklari atlayarak doldurur"""
        u1=s.L if u1 is None else u1; A=s.A if del_ is None else del_; us=sorted({u0,u1}|{min(max(x,u0),u1) for t in A for x in t[:2]}); vs=sorted({v0,v1}|{min(max(x,v0),v1) for t in A for x in t[2:4]})
        for i in range(len(us)-1):
            for j in range(len(vs)-1):
                if us[i+1]-us[i]<1e-6 or vs[j+1]-vs[j]<1e-6: continue
                mu,mv=(us[i]+us[i+1])/2,(vs[j]+vs[j+1])/2
                if any(t[0]<mu<t[1] and t[2]<mv<t[3] for t in A): continue
                s.kare(og,us[i],vs[j],us[i+1],vs[j+1],mat,a,du)
    def araliklar(s,ust,pay=0.112):
        """supurgelik/lambri icin (u0,u1,yukseklik): kapilarda kesilir, alcak pencerelerin altinda kisalir"""
        R=[];u=0.0
        for a,b,c,d,q in sorted(s.A+[(a,b,0,9,None) for a,b in s.engel],key=lambda t:t[0]):
            if c>=ust+pay: continue
            ea,eb=(a-pay,b+pay) if q else (a,b)
            if ea-u>0.02: R.append((u,ea,ust))
            if c>0.25: R.append((max(ea,u),min(eb,s.L),c-pay))
            u=eb
        if s.L-u>0.02: R.append((u,s.L,ust))
        return R
    def serit(s,og,prof,u0,u1,v,mat,uc=True): og.supur(prof,[s.p(u0,v),s.p(u1,v)],mat,s.N,uc=uc)

def pano(og,d,u0,v0,u1,v1,mat,der=0.024,cer=0.0):
    """kabartmali ahsap pano (ic ice cerceveler)"""
    L=[(0,der),(0.004,der-0.004),(0.016,der-0.013),(0.028,der-0.015),(0.036,der-0.015),(0.070,der-0.004),(0.074,der-0.003)]; L=[(min(i,(u1-u0)*0.42,(v1-v0)*0.42),a) for i,a in L]; sc=olcek(mat); V=[];F=[];UV=[]; ox,oy=og.r.random(2)*4; dik=(v1-v0)>(u1-u0)
    def uv(u,v): return ((v/sc[0]+ox,u/sc[1]+oy) if dik else (u/sc[0]+ox,v/sc[1]+oy))
    K=[[(u0+i,v0+i),(u1-i,v0+i),(u1-i,v1-i),(u0+i,v1-i)] for i,_ in L]
    for k,(i,a) in enumerate(L): V+=[d.p(u,v,a) for u,v in K[k]]
    for k in range(len(L)-1):
        for j in range(4): q=[(k,j),(k,(j+1)%4),(k+1,(j+1)%4),(k+1,j)]; F.append([a*4+b for a,b in q]); UV+=[uv(*K[a][b]) for a,b in q]
    k=len(L)-1; F.append([k*4+j for j in range(4)]); UV+=[uv(*K[k][j]) for j in range(4)]; og.ekle(V,F,UV,mat)

def lambri(og,d,h,mat,tur):
    for u0,u1,t in d.araliklar(h):
        w=u1-u0
        if t<0.3 or w<0.06: 
            if t>0.17: d.kare(og,u0,0,u1,t,mat,0.004)
            d.serit(og,SUPURGELIK,u0,u1,0,mat); continue
        der=0.024; cs=0.075; alt=0.235; us=t-0.085
        if tur=='lata':                                   # dikey lambri citalari
            n=max(1,round(w/0.085)); e=w/n
            for i in range(n): a=u0+i*e; og.supur([(0.012,0.0),(0.018,0.004),(0.018,e-0.010),(0.012,e-0.006),(0.008,e-0.003),(0.012,e)],[d.p(a,t-0.02),d.p(a,0.15)],mat,d.N)
        else:
            n=max(1,round((w-cs)/0.68)); e=(w-cs)/n; L=[u0]
            if w<0.34: d.kare(og,u0,0.15,u1,t-0.02,mat,der)
            else:
                d.kare(og,u0,0.15,u1,alt,mat,der); d.kare(og,u0,us,u1,t-0.02,mat,der,du=0.7)
                for i in range(n+1): a=u0+i*e; sc=olcek(mat); og.ekle([d.p(a,alt,der),d.p(a+cs,alt,der),d.p(a+cs,us,der),d.p(a,us,der)],[[0,1,2,3]],[(alt/sc[0],a/sc[1]),(alt/sc[0],(a+cs)/sc[1]),(us/sc[0],(a+cs)/sc[1]),(us/sc[0],a/sc[1])],mat)
                for i in range(n): pano(og,d,u0+i*e+cs,alt,u0+(i+1)*e,us,mat,der)
            for u,sg in((u0,-1),(u1,1)):                  # acikta kalan yan yuzler
                if 0.01<u<d.L-0.01: q=[d.p(u,0.15,0),d.p(u,0.15,der),d.p(u,t-0.02,der),d.p(u,t-0.02,0)]; og.yuz(q if sg>0 else q[::-1],mat)
        k=0.024 if tur!='lata' else 0.016
        d.serit(og,[(k+a*0.45,b) if a>0 else (0,b) for a,b in SUPURGELIK],u0,u1,0,mat); d.serit(og,[(k,-0.036),(k+0.006,-0.032),(k+0.012,-0.020),(k+0.020,-0.012),(k+0.022,0.0),(k+0.016,0.006),(0,0.008)],u0,u1,t,mat)

def pervaz(og,d,a,b,c,e,mat,pencere=False,buyuk=False):
    """aciklik pervazi (gonyeli), kapilarda taban blogu, buyuklerde ust korniş"""
    pr=[(x*(1.3 if buyuk else 1),y*(1.25 if buyuk else 1)) for x,y in PERVAZ]; g=pr[-1][1]
    if pencere:
        og.supur(pr,[d.p(a,c),d.p(a,e),d.p(b,e),d.p(b,c)],mat,d.N,uc=True); og.kutu(d.p((a+b)/2,c-0.018,0.012)+0,np.abs(d.U)*(b-a+2*g+0.05)+np.abs(d.N)*0.10+vek(0,0,0.034),mat,0.008); d.serit(og,[(0,-g*0.9),(0.016,-g*0.86),(0.020,-0.06),(0.030,-0.034),(0,-0.034)],a-g*0.8,b+g*0.8,c,mat)
    else:
        t=0.20; og.supur(pr,[d.p(a,c+t),d.p(a,e),d.p(b,e),d.p(b,c+t)],mat,d.N,uc=True)
        for u in(a-g/2,b+g/2): og.kutu(d.p(u,c+t/2,0.02),np.abs(d.U)*(g+0.012)+np.abs(d.N)*0.055+vek(0,0,t),mat,0.006,lif=2)
        if buyuk: og.supur([(0.0,0.0),(0.044,0.0),(0.044,0.07),(0.060,0.085),(0.085,0.11),(0.095,0.13),(0.095,0.15),(0,0.16)],[d.p(a-g-0.03,e+g),d.p(b+g+0.03,e+g)],mat,d.N,uc=True)

def kasa(og,a,mat,T):
    """duvar kalinligi icindeki kaplama (iki yan, ust, alt esik) + kapi lambasi"""
    k=a['k']; h=T/2; m,g=a['m'],a['g']/2; z0,z1=a['z']+a['a'],a['z']+a['u']; f=(lambda s,t,z:vek(k+t,s,z)) if a['d']=='x' else (lambda s,t,z:vek(s,k+t,z)); sg=1 if a['d']=='x' else -1
    def q(P): og.yuz(P if sg>0 else P[::-1],mat)
    q([f(m-g,-h,z0),f(m-g,-h,z1),f(m-g,h,z1),f(m-g,h,z0)]); q([f(m+g,-h,z0),f(m+g,h,z0),f(m+g,h,z1),f(m+g,-h,z1)]); q([f(m-g,-h,z1),f(m+g,-h,z1),f(m+g,h,z1),f(m-g,h,z1)])
    if a['tur']!='pencere':
        e=np.array([T+0.02,2*g,0.02]) if a['d']=='x' else np.array([2*g,T+0.02,0.02]); og.kutu(f(m,0,z0+0.001),e,'A_Koyu' if a['tur']!='bosluk' else mat,0.006,kapat='-z')
    else: q([f(m-g,-h,z0),f(m-g,h,z0),f(m+g,h,z0),f(m+g,-h,z0)])

def pencere(og,cam,a,mat,dis='A_Koyu'):
    """giyotin pencere: iki kanat, kayitlar; cam ayri malzeme"""
    g=a['g']/2; z0,z1=a['z']+a['a'],a['z']+a['u']; k=a['k']; ice=1 if k<1 else -1; f=(lambda s,t,z:vek(k+t*ice,s,z)) if a['d']=='x' else (lambda s,t,z:vek(s,k+t*ice,z)); m=a['m']
    def kt(s0,s1,t0,t1,q0,q1,mt=mat,p=0.004,o=og): o.ks(f(s0,t0,q0),f(s1,t1,q1),mt,p)
    if a.get('tip')=='mazgal':
        kt(m-g,m+g,-0.05,0.0,z0,z0+0.04); kt(m-g,m+g,-0.05,0.0,z1-0.04,z1)
        for i in range(6): s=m-g+0.08+i*(2*g-0.16)/5; og.sil(f(s,-0.12,z0),f(s,-0.12,z1),0.011,'DemirPasli',8)
        cam.yuz([f(m-g,-0.02,z0),f(m+g,-0.02,z0),f(m+g,-0.02,z1),f(m-g,-0.02,z1)],'Cam_Pencere'); return
    c=0.045
    for s0,s1,q0,q1 in((m-g,m-g+c,z0,z1),(m+g-c,m+g,z0,z1),(m-g,m+g,z1-c,z1),(m-g,m+g,z0,z0+c*0.8)): kt(s0,s1,-0.09,0.03,q0,q1)      # sabit kasa
    orta=(z0+z1)/2; u=g-c
    for q0,q1,t in((z0+0.03,orta+0.025,0.0),(orta-0.025,z1-0.03,-0.045)):
        r=0.05; 
        for s0,s1,w0,w1 in((m-u,m-u+r,q0,q1),(m+u-r,m+u,q0,q1),(m-u+r,m+u-r,q0,q0+(0.075 if t==0 else 0.05)),(m-u+r,m+u-r,q1-0.05,q1)): kt(s0,s1,t-0.02,t+0.02,w0,w1)
        nx=2 if a['g']<1.2 else 3
        for i in range(1,nx): s=m-u+r+i*(2*u-2*r)/nx; kt(s-0.011,s+0.011,t-0.014,t+0.014,q0+0.05,q1-0.05,p=0.005)
        kt(m-u+r,m+u-r,t-0.014,t+0.014,(q0+q1)/2-0.011,(q0+q1)/2+0.011,p=0.005)
        P=[f(m-u+r,t,q0+0.05),f(m+u-r,t,q0+0.05),f(m+u-r,t,q1-0.05),f(m-u+r,t,q1-0.05)]; uv=[(0,0),(1,0),(1,1),(0,1)]; cam.yuz(P,'Cam_Pencere',uv=uv)

SOMINE={'Salon':('B',4.5,1.75),'Kutuphane':('D',5.1,1.75)}      # oda: (duvar, eksen konumu, en)

def oda_kur(ad):
    o=ODALAR[ad]; S=STIL[o['stil']]; x0,y0,x1,y1=ic(o); z,H=o['z'],o['h']; Z,Dv,A,T=P_(ad+'_Zemin'),P_(ad+'_Duvar'),P_(ad+'_Ahsap'),P_(ad+'_Tavan'); bod=o['stil'] in('bodrum','mahzen','gizli')
    a=math.radians(S.get('za',0)); u=vek(math.cos(a),math.sin(a),0); Z.yuz([vek(x0,y0,z),vek(x1,y0,z),vek(x1,y1,z),vek(x0,y1,z)],S['z'],u=u,o=(x0,y0,0) if S['z'] in('Z_Mermer','Z_Karo') else (0,0,0))
    CARP.yuz([vek(x0,y0,z),vek(x1,y0,z),vek(x1,y1,z),vek(x0,y1,z)],'C')
    ton=S.get('tonoz')
    if ton:                                                # besik tonoz (dogu-bati)
        n=14; yk=(y1-y0)/2; ym=(y0+y1)/2; R=(yk*yk+ton[1]**2)/(2*ton[1]); al=math.asin(yk/R); t=np.linspace(-al,al,n+1); G=np.array([[[x,ym+R*math.sin(q),z+ton[0]+ton[1]-R+R*math.cos(q)] for q in t] for x in np.linspace(x0,x1,12)]); sc=olcek(S['t']); T.izgara(G,S['t'],uv=np.stack(np.broadcast_arrays((R*t)[None,:]/sc[0],np.linspace(0,x1-x0,12)[:,None]/sc[1]),-1),ters=False)
        for x in np.arange(x0+1.6,x1-0.5,3.1):              # destek kemerleri
            Rr=R-0.10; q=[vek(x,ym+Rr*math.sin(k),z+ton[0]+ton[1]-R+Rr*math.cos(k)) for k in t]; A.supur([(-0.02,-0.17),(0.10,-0.17),(0.10,0.17),(-0.02,0.17)],[p for p in q],'D_Tugla',[birim(vek(0,-math.sin(k),-math.cos(k))) for k in t])
            for yy_,sg in((y0,1),(y1,-1)): A.ks((x-0.17,yy_,z),(x+0.17,yy_+sg*0.10,z+ton[0]+0.02),'D_Tugla',0.01)
    else: T.yuz([vek(x0,y0,z+H),vek(x0,y1,z+H),vek(x1,y1,z+H),vek(x1,y0,z+H)],S['t'],u=vek(1,0,0) if S['t']!='A_Kaba' else vek(0,1,0))
    CARP.yuz([vek(x0,y0,z+H),vek(x0,y1,z+H),vek(x1,y1,z+H),vek(x1,y0,z+H)],'C')
    for kn in 'KDGB':
        d=Duvar(ad,kn); ust=ton[0]+0.001 if ton and kn in 'KG' else H; du={'K':0,'D':0.37,'G':0.81,'B':1.23}[kn]; L=S['l']
        yan=[t for t in d.A if t[4]['tur']!='pencere'];
        if ad in SOMINE and SOMINE[ad][0]==kn: _,m_,w_=SOMINE[ad]; um=(m_-y0) if kn=='B' else (y1-m_); d.engel=[(um-w_/2,um+w_/2)]; somine(ad,d,um,w_,S)
        d.delikli(CARP,0,H,'C',del_=yan)
        if L and L[2]=='karo':
            d.delikli(Dv,0,L[0],L[1],du=du); d.delikli(Dv,L[0],ust,S['d'],du=du)
            for u0,u1,t in d.araliklar(L[0]):
                if t>=L[0]-0.01: d.serit(A,[(0,-0.03),(0.010,-0.026),(0.014,-0.014),(0.014,0.010),(0.008,0.018),(0,0.02)],u0,u1,L[0],'Porselen_Koyu')
                d.serit(A,[(0.012,0),(0.012,0.09),(0.006,0.10),(0,0.102)],u0,u1,0,'Porselen_Koyu')
        else:
            alt=0.0
            if L: 
                lambri(A,d,L[0],L[1],L[2])
                for u0,u1,t in d.araliklar(L[0]):
                    if t<L[0]-0.01: d.delikli(Dv,t,L[0],S['d'],du=du,u0=u0,u1=u1)
                alt=L[0]; d.delikli(Dv,alt,ust,S['d'],du=du)
                for a_,b_,c_,e_,q in d.A:                    # kapi pervazi arkasinda kalan bosluk
                    if c_<0.25:
                        for u0,u1 in((a_-0.115,a_),(b_,b_+0.115)): d.kare(Dv,max(u0,0),0,min(u1,d.L),alt,S['d'],0,du)
            else:
                d.delikli(Dv,0,ust,S['d'],du=du)
                if not bod:
                    for u0,u1,t in d.araliklar(0.17): d.serit(A,SUPURGELIK,u0,u1,0,S['p'])
            if S.get('sira'):
                for u0,u1,t in d.araliklar(S['sira']):
                    if t>=S['sira']-0.01: d.serit(A,SIRA,u0,u1,S['sira'],S['p'])
        for a_,b_,c_,e_,q in d.A:
            if q['tur'] in('kapi','cift','kemer'):
                if q['ad'] in('Mahzen_Gizli',): continue
                if bod or q.get('stil')=='tahta' and bod: 
                    for s0,s1,w0,w1 in((a_-0.10,a_,0,e_),(b_,b_+0.10,0,e_),(a_-0.12,b_+0.12,e_,e_+0.12)): A.ks(d.p(s0,w0,-0.01),d.p(s1,w1,0.035),'A_Kaba',0.008)
                else: pervaz(A,d,a_,b_,c_,e_,S['p'],buyuk=q['tur'] in('cift','kemer'))
            elif q['tur']=='pencere' and q.get('tip')!='mazgal': pervaz(A,d,a_,b_,c_,e_,S['p'],pencere=True)
        if ton and kn in 'DB':
            pass
    if S.get('kp') and not bod:
        k=S['kp']; yol=[vek(x0,y0,z+H),vek(x0,y1,z+H),vek(x1,y1,z+H),vek(x1,y0,z+H)]
        if ad in SOMINE:
            kn,m_,w_=SOMINE[ad]; g=0.32
            if kn=='B': yol[1:1]=[vek(x0,m_-w_/2,z+H),vek(x0+g,m_-w_/2,z+H),vek(x0+g,m_+w_/2,z+H),vek(x0,m_+w_/2,z+H)]
            else: yol[3:3]=[vek(x1,m_+w_/2,z+H),vek(x1-g,m_+w_/2,z+H),vek(x1-g,m_-w_/2,z+H),vek(x1,m_-w_/2,z+H)]
        T.supur([(a_*k,b_*k) for a_,b_ in KORNIS],yol,'Alci',vek(0,0,-1),kapali=True)
    if S.get('gobek'):
        r=S['gobek']; c=vek((x0+x1)/2,(y0+y1)/2 if ad!='Antre' else 3.6,z+H); pr=[(r*a_,-b_) for a_,b_ in((1.0,0),(0.98,0.012),(0.93,0.022),(0.88,0.018),(0.84,0.020),(0.80,0.045),(0.72,0.050),(0.66,0.030),(0.40,0.026),(0.34,0.034),(0.28,0.060),(0.18,0.068),(0.10,0.060),(0,0.060))]; T.torna(c,pr[::-1],'Alci',40)
        for i in range(16): q=i*math.pi/8; T.torna(c+vek(math.cos(q)*r*0.53,math.sin(q)*r*0.53,-0.026),[(0,-0.020),(r*0.045,-0.016),(r*0.075,0)],'Alci',8,D4(rz=math.degrees(q),s=(2.3,1,1)))
    if S.get('kaset'):                                     # kaset tavan
        nx,ny=4,5; b=0.16
        for i in range(nx+1): x=x0+(x1-x0)*i/nx; A.ks((max(x-b/2,x0),y0,z+H-0.17),(min(x+b/2,x1),y1,z+H),'A_Koyu',0.01)
        for j in range(ny+1):
            y=y0+(y1-y0)*j/ny
            for i in range(nx): xa,xb=x0+(x1-x0)*i/nx+b/2,x0+(x1-x0)*(i+1)/nx-b/2; A.ks((xa,max(y-b/2,y0),z+H-0.15),(xb,min(y+b/2,y1),z+H),'A_Koyu',0.01)
        for i in range(nx):
            for j in range(ny): xa,xb=x0+(x1-x0)*i/nx+b/2,x0+(x1-x0)*(i+1)/nx-b/2; ya,yb=y0+(y1-y0)*j/ny+b/2,y0+(y1-y0)*(j+1)/ny-b/2; T.supur([(0.05,0),(0.04,0.016),(0.022,0.03),(0.010,0.05),(0,0.055)],[vek(xa,ya,z+H),vek(xa,yb,z+H),vek(xb,yb,z+H),vek(xb,ya,z+H)],'A_Koyu',vek(0,0,-1),kapali=True)
    if S.get('kiris'):
        n,mt=S['kiris']; 
        for i in range(n): x=x0+(x1-x0)*(i+0.5)/n; A.ks((x-0.06,y0,z+H-0.17),(x+0.06,y1,z+H),mt,0.012)

def merdiven(ad,sad=True,halili=False,mat='A_Koyu'):
    m=MERDIVEN[ad]; o=P_('Merdiven_'+ad); r,t,n=m['r'],m['t'],m['n']; e0,e1=m['en']; z0,b=m['z0'],m['bas']; ek='xy'.index(m['yon'][1]); sg=1 if m['yon'][0]=='+' else -1
    def f(i,e,z): return vek(b+sg*i,e,z) if ek==0 else vek(e,b+sg*i,z)
    altz=lambda q:max(z0,z0+0.02+(q-0.1)*(n*r-0.24-0.02)/((n-1)*t-0.1))     # alt yuzey cizgisi
    for i in range(n):
        z=z0+i*r; o.ks(f(i*t+0.0,e0,z),f(i*t+0.022,e1,z+r-0.03),mat,0.002)                                   # rihit
        son=i==n-1; o.ks(f(i*t-0.03,e0,z+r-0.032),f((i+1)*t+0.022 if not son else i*t+0.10,e1,z+r),mat,0.008,lif=1-ek)       # basamak
        for e,yn in((e0,-1),(e1,1)):                         # basamak yanlarini kapat
            i0,i1=i*t+0.005,((i+1)*t+0.005 if not son else i*t+0.09); q=[f(i0,e,altz(i0)),f(i1,e,altz(i1)),f(i1,e,z+r-0.03),f(i0,e,z+r-0.03)]; nn=np.cross(q[1]-q[0],q[2]-q[0]); yv=(vek(0,yn,0) if ek==0 else vek(yn,0,0)); o.yuz(q if nn@yv>0 else q[::-1],mat,u=vek(0,0,1))
    # rampa: carpisma ve alt yuzey
    P=[f(-0.02,e0,z0),f(-0.02,e1,z0),f((n-1)*t,e1,z0+n*r),f((n-1)*t,e0,z0+n*r)]; q=P if (ek==0)==(sg>0) else P[::-1]
    nn=np.cross(q[1]-q[0],q[2]-q[0]); q=q if nn[2]>0 else q[::-1]; CARP.yuz(q,'C')
    d=0.24; A=[f(0.0+0.1,e0,z0+0.02),f(0.1,e1,z0+0.02),f((n-1)*t,e1,z0+n*r-d),f((n-1)*t,e0,z0+n*r-d)]; nn=np.cross(A[1]-A[0],A[2]-A[0]); A=A if nn[2]<0 else A[::-1]; o.yuz(A,'T_Siva' if mat!='A_Kaba' else 'A_Kaba'); CARP.yuz(A,'C')
    if halili:                                             # basamak halisi + pirinc cubuklar
        w=0.50; c=(e0+e1)/2; Y=[]; 
        for i in range(n): z=z0+i*r; Y+=[(i*t-0.012,z+0.004),(i*t-0.012,z+r-0.045),(i*t-0.040,z+r-0.035),(i*t-0.040,z+r+0.004),(i*t-0.030,z+r+0.010)]+([(i*t+t-0.014,z+r+0.010)] if i<n-1 else [(i*t+0.05,z+r+0.010)])
        G=np.array([[f(a,c-w,q),f(a,c+w,q)] for a,q in Y]); s_=np.r_[0,np.cumsum([math.hypot(Y[k+1][0]-Y[k][0],Y[k+1][1]-Y[k][1]) for k in range(len(Y)-1)])]/2.0; uv=np.stack([np.stack([np.zeros(len(Y)),s_],-1),np.stack([np.ones(len(Y)),s_],-1)],1); o.izgara(G,'H_Merdiven',uv=uv,ters=(ek==1)==(sg>0))
        for i in range(1,n): z=z0+i*r; o.sil(f(i*t-0.022,c-w-0.05,z+0.016),f(i*t-0.022,c+w+0.05,z+0.016),0.007,'Pirinc',8)
    return f

BABA=[(0.055,0),(0.055,0.02),(0.042,0.035),(0.036,0.07),(0.040,0.10),(0.022,0.13),(0.019,0.16),(0.030,0.24),(0.034,0.33),(0.028,0.45),(0.018,0.56),(0.017,0.585),(0.028,0.60),(0.028,0.615),(0.018,0.63),(0.022,0.70),(0.026,0.76),(0.026,0.84)]
def tirabzan(o,a,b,mat='A_Koyu',h=0.94,ara=0.13,pay=0.0,taban=True,egim_t=None):
    """a->b arasinda korkuluk: torna babalar + kupeste. a,b: zemin/burun cizgisi"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm((b-a)[:2]); n=max(1,int(round(L/ara))); yon=birim((b-a)*[1,1,0]); yan=vek(-yon[1],yon[0],0)
    kp=[(-0.0,-0.030),(0.022,-0.033),(0.040,-0.026),(0.052,-0.012),(0.055,0.0),(0.052,0.012),(0.040,0.026),(0.022,0.033),(0.0,0.030),(-0.012,0.018),(-0.012,-0.018),(0.0,-0.030)]; nrm=birim(np.cross(b-a,yan)); nrm=nrm if nrm[2]>0 else -nrm
    o.supur(kp,[a+vek(0,0,h),b+vek(0,0,h)],mat,nrm,uc=True)
    for i in range(n):
        q=(i+0.5)/n; p=a+(b-a)*q; z0=p[2]
        if egim_t: z0=egim_t(q)
        s=(p[2]+h-0.01-z0)/0.84; o.torna(vek(p[0],p[1],z0),[(r*0.52 if k>3 else r*0.6,z*s) for k,(r,z) in enumerate(BABA)],mat,8,kap=False)
    if taban: c=(a+b)/2; o.supur([(0,-0.045),(0.045,-0.045),(0.05,-0.035),(0.05,0.035),(0.045,0.045),(0,0.045)],[a,b],mat,nrm,uc=True)
    CARP.yuz([a,b,b+vek(0,0,1.1),a+vek(0,0,1.1)],'C'); CARP.yuz([a+vek(0,0,1.1),b+vek(0,0,1.1),b,a],'C')
def baba(o,p,h=1.12,mat='A_Koyu',b=0.12):
    p=np.asarray(p,float); o.kutu(p+vek(0,0,h*0.44),(b,b,h*0.88),mat,0.008,lif=2); o.kutu(p+vek(0,0,0.09),(b+0.03,b+0.03,0.18),mat,0.008,lif=2); o.kutu(p+vek(0,0,h*0.90),(b+0.045,b+0.045,0.03),mat,0.008); o.torna(p+vek(0,0,h*0.915),[(0.035,0),(0.030,0.012),(0.045,0.03),(0.062,0.06),(0.064,0.085),(0.052,0.115),(0.028,0.138),(0,0.145)],mat,18)

class Cerceve:
    """serbest duzlem cercevesi (Duvar ile ayni yerel eksenler)"""
    kare=Duvar.kare; delikli=Duvar.delikli; serit=Duvar.serit; araliklar=Duvar.araliklar
    def __init__(s,O,U_,N,L,A=()): s.O=np.asarray(O,float); s.U=birim(U_); s.N=birim(N); s.L=L; s.A=list(A); s.engel=[]
    def p(s,u,v,a=0.0): return s.O+s.U*u+vek(0,0,1)*v+s.N*a

def somine(ad,d,um,w,S):
    """duvardan cikan baca govdesi + mermer somine"""
    o=P_(ad+'_Somine'); g=0.32; fw,fh=0.92,0.80; c=Cerceve(d.p(um-w/2,0,g),d.U,d.N,w,[(w/2-fw/2-0.0,w/2+fw/2,0.0,fh,None)]); H=d.H; mat=S['d']; lh=S['l'][0]
    c.delikli(o,0,H,mat); y1=Cerceve(d.p(um-w/2,0,0),d.N,-d.U,g); y2=Cerceve(d.p(um+w/2,0,g),-d.N,d.U,g); y1.kare(o,0,0,g,H,mat); y2.kare(o,0,0,g,H,mat)
    for q in(y1,y2): 
        q.kare(o,0,0.15,g,lh-0.02,S['l'][1],0.012); q.serit(o,SUPURGELIK,0,g,0,S['l'][1]); q.serit(o,SIRA,0,g+0.02,lh,S['l'][1])
    k=fw/2; der=0.42; I=lambda u,v,a:c.p(w/2+u,v,a)
    for P in([I(-k,0,0),I(-k,0,-der),I(-k,fh,-der),I(-k,fh,0)],[I(k,0,-der),I(k,0,0),I(k,fh,0),I(k,fh,-der)],[I(-k,0,-der),I(k,0,-der),I(k,fh,-der),I(-k,fh,-der)],[I(-k,fh,-der),I(k,fh,-der),I(k,fh,0),I(-k,fh,0)],[I(-k,0.03,0),I(k,0.03,0),I(k,0.03,-der),I(-k,0.03,-der)]): o.yuz(P,'Tugla_Is')
    def b(u0,u1,v0,v1,a0,a1,m='E_Mermer',p=0.006): o.ks(I(u0,v0,a0),I(u1,v1,a1),m,p)
    for sg in(-1,1):
        x=sg*(k+0.165); b(x-0.095,x+0.095,0,0.14,0,0.085); b(x-0.080,x+0.080,0.14,0.93,0,0.060); b(x-0.050,x+0.050,0.22,0.84,0.055,0.072); b(x-0.10,x+0.10,0.93,1.02,0,0.09)
        cx=sg*(k+0.035); o.yuz([I(cx-0.035,0,0.012),I(cx+0.035,0,0.012),I(cx+0.035,fh+0.035,0.012),I(cx-0.035,fh+0.035,0.012)],'Cini_Serit',uv=[(0,0),(0.07/0.2,0),(0.07/0.2,fh/0.2),(0,fh/0.2)])
    b(-k-0.09,k+0.09,fh+0.03,1.02,0,0.055); b(-0.20,0.20,fh+0.06,0.99,0.05,0.075); o.torna(I(0,(fh+1.05)/2,0.07),[(0.0,0.022),(0.03,0.018),(0.055,0.012),(0.075,0.0)][::-1],'E_Mermer',20,np.block([[np.stack([d.U,vek(0,0,1),d.N],1),np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]]))
    b(-w/2-0.04,w/2+0.04,1.02,1.045,0,0.16); b(-w/2-0.07,w/2+0.07,1.045,1.09,0,0.235,p=0.012); b(-w/2-0.02,w/2+0.02,0,0.035,0,0.46,p=0.01); b(-k,k,0,0.034,-der,0,'Tugla_Is')
    a=d.p(um-w/2,0,0); e=d.p(um+w/2,H,g); CARP.ks(a,e,'C',0.0); CARP.ks(I(-w/2-0.04,0,0),I(w/2+0.04,1.08,0.2),'C',0.0)

def plaka(o,r,z,kal,ust,alt='T_Siva',yan='A_Koyu',u=(1,0,0),carp=True):
    """sahanlik/doseme levhasi"""
    x0,y0,x1,y1=r; q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; o.yuz([vek(a,b,z) for a,b in q],ust,u=vek(*u)); o.yuz([vek(a,b,z-kal) for a,b in q[::-1]],alt,u=vek(1,0,0))
    for i in range(4): a,b=q[i],q[(i+1)%4]; o.yuz([vek(*a,z-kal),vek(*b,z-kal),vek(*b,z),vek(*a,z)],yan)
    if carp: CARP.yuz([vek(a,b,z) for a,b in q],'C'); CARP.yuz([vek(a,b,z-kal) for a,b in q[::-1]],'C')

def antre():
    r=4.0/23; o=P_('Antre_Merdiven'); merdiven('Ana1',halili=True); merdiven('Ana2',halili=True); plaka(o,(7.6,7.2,9.3,8.9),10*r,0.22,'Z_Tahta'); plaka(o,(12.66,7.2,14.9,8.9),4.0,0.30,'Z_Tahta')
    # merdiven alti kaplamalari
    s1=lambda y:(y-4.68)/0.28*r+0.02; y0,y1=4.70,7.2; F=Cerceve((9.3,y0,0),(0,1,0),(1,0,0),y1-y0)
    n=7
    for i in range(n):
        a,b=(y1-y0)*i/n,(y1-y0)*(i+1)/n; P=[F.p(a,0),F.p(b,0),F.p(b,max(s1(y0+b),0.03)),F.p(a,max(s1(y0+a),0.02))]; o.yuz(P,'A_Koyu',u=vek(0,0,1))
        if i: o.ks(F.p(a-0.03,0.0,0.0),F.p(a+0.03,max(s1(y0+a)-0.05,0.03),0.016),'A_Koyu',0.004)
    CARP.yuz([F.p(0,0),F.p(y1-y0,0),F.p(y1-y0,1.7),F.p(0,0.03)],'C')
    def egik(p,q,h,kal,N): p,q=vek(*p),vek(*q); L=np.linalg.norm(q-p); t=(q-p)/L; M=np.eye(4); M[:3,:3]=np.stack([t,N,np.cross(t,N)],1); o.kutu((p+q)/2,(L,kal,h),'A_Koyu',0.006,M=M)
    egik((9.315,4.62,0.10),(9.315,7.22,1.71),0.30,0.035,vek(1,0,0)); egik((9.28,7.185,1.76),(12.70,7.185,3.88),0.30,0.035,vek(0,1,0))
    s2=lambda x:10*r+(x-9.3)/0.28*r-0.12; G=Cerceve((9.3,7.2,0),(1,0,0),(0,-1,0),2.0,[(1.12,1.84,0,1.80,None)])
    for a,b in((0,0.56),(0.56,1.12),(1.12,1.84),(1.84,2.0)):
        v=1.80 if a==1.12 else 0.0; o.yuz([G.p(a,v),G.p(b,v),G.p(b,s2(9.3+b)),G.p(a,s2(9.3+a))],'A_Koyu',u=vek(0,0,1))
        if v==0 and a>0: o.ks(G.p(a-0.03 if a<1 else a,0,0),G.p(a+0.03 if a<1 else a+0.05,s2(9.3+a)-0.04,0.016),'A_Koyu',0.004)
    pr=[(x*0.8,y*0.7) for x,y in PERVAZ]; o.supur(pr,[G.p(1.12,0),G.p(1.12,1.80),G.p(1.84,1.80),G.p(1.84,0)],'A_Koyu',G.N,uc=True)
    E_=Cerceve((11.3,7.2,0),(0,1,0),(1,0,0),1.7); E_.kare(o,0,0,1.7,s2(11.3),'A_Koyu'); CARP.yuz([G.p(0,0),G.p(2.0,0),G.p(2.0,2.7),G.p(0,1.7)],'C'); CARP.yuz([E_.p(0,0),E_.p(1.7,0),E_.p(1.7,2.7),E_.p(0,2.7)],'C')
    # dolap ici
    ic_n=vek(10.6,8.05,1.0)
    for P in([(11.28,7.22,0),(11.28,7.22,2.6),(11.28,8.88,2.6),(11.28,8.88,0)],[(9.6,8.88,0),(11.28,8.88,0),(11.28,8.88,2.6),(9.6,8.88,2.6)],[(9.62,7.22,0),(9.62,8.88,0),(9.62,8.88,2.0),(9.62,7.22,2.0)],[(9.3,7.215,0),(10.42,7.215,0),(10.42,7.215,2.2),(9.3,7.215,1.75)],[(11.14,7.215,0),(11.3,7.215,0),(11.3,7.215,2.75),(11.14,7.215,2.65)],[(10.42,7.215,1.80),(11.14,7.215,1.80),(11.14,7.215,2.65),(10.42,7.215,2.2)]):
        Q=[vek(*p) for p in P]; nn=np.cross(Q[1]-Q[0],Q[2]-Q[0]); o.yuz(Q if nn@(ic_n-Q[0])>0 else Q[::-1],'A_Kaba',u=vek(0,0,1))
    # korkuluklar
    t1=lambda q:(math.floor(q*9*0.999)+1)*r; tirabzan(o,(9.22,4.68,r),(9.22,7.20,10*r),egim_t=t1,taban=False,ara=0.14); baba(o,(9.22,4.60,0),1.20); baba(o,(9.22,7.28,10*r),1.30)
    t2=lambda q:10*r+(math.floor(q*12*0.999)+1)*r; tirabzan(o,(9.30,7.28,11*r),(12.66,7.28,4.0),egim_t=t2,taban=False,ara=0.14); baba(o,(12.70,7.28,4.0),1.14); tirabzan(o,(12.76,7.28,4.0),(14.90,7.28,4.0)); tirabzan(o,(12.52,8.97,4.0),(7.60,8.97,4.0)); baba(o,(12.60,8.97,4.0),1.14)
    for x in(12.78,14.80):                                 # sahanlik sutunlari
        o.kutu((x,7.31,0.12),(0.26,0.26,0.24),'A_Koyu',0.01); o.torna((x,7.31,0.24),[(0.115,0),(0.120,0.02),(0.105,0.045),(0.098,0.07),(0.102,0.10),(0.092,0.12),(0.095,1.2),(0.082,3.05),(0.090,3.07),(0.090,3.10),(0.080,3.12),(0.095,3.20),(0.125,3.25)],'A_Koyu',22); o.kutu((x,7.31,3.60),(0.30,0.24,0.22),'A_Koyu',0.01); CARP.ks((x-0.12,7.2,0),(x+0.12,7.43,3.6),'C',0)

def ozel_duvar(ad,o,mat,A_mat='A_Yesil',kenarlar='KDGB',H=None):
    Dv,A=P_(ad+'_Duvar'),P_(ad+'_Ahsap'); o=dict(o); o['h']=H or o['h']
    for kn in kenarlar:
        d=Duvar(None,kn,o); d.delikli(Dv,0,o['h'],mat,du={'K':0,'D':0.4,'G':0.9,'B':1.3}[kn]); d.delikli(CARP,0,o['h'],'C',del_=[t for t in d.A if t[4]['tur']!='pencere'])
        for a,b,c,e,q in d.A:
            for s0,s1,w0,w1 in((a-0.09,a,c,e),(b,b+0.09,c,e),(a-0.09,b+0.09,e,e+0.09)): A.ks(d.p(max(s0,0),w0,0),d.p(min(s1,d.L),w1,0.022),A_mat,0.004)
    return o

def servis():
    o=OZEL['ServisMerdiven']; ozel_duvar('ServisMerdiven',o,'D_SivaYesil'); m=P_('ServisMerdiven_Ahsap'); merdiven('Servis',mat='A_Kaba'); merdiven('Bodrum',mat='A_Kaba')
    for k,kal in(('ServisAlt',0.16),('ServisUst',0.18),('BodrumUst',0.16)): plaka(m,SAHANLIK[k][0],SAHANLIK[k][1],kal,'Z_TahtaKaba',alt='T_Siva',yan='A_Kaba')
    x0,y0,x1,y1=13.1,11.3,14.5,17.3; T=P_('ServisMerdiven_Tavan'); T.yuz([vek(x0,y0,7.3),vek(x0,y1,7.3),vek(x1,y1,7.3),vek(x1,y0,7.3)],'T_Siva'); m.yuz([vek(x0,16.2,-3.4),vek(x1,16.2,-3.4),vek(x1,y1,-3.4),vek(x0,y1,-3.4)],'Z_Tas'); CARP.yuz([vek(x0,16.2,-3.4),vek(x1,16.2,-3.4),vek(x1,y1,-3.4),vek(x0,y1,-3.4)],'C')
    for a,b in(((14.43,16.2,1.0),(14.43,11.9,4.0+0.93)),((14.43,16.3,-3.4+1.05),(14.43,12.0,0.95))):   # duvar tutamagi
        a,b=vek(*a),vek(*b); m.boru([a,(a+b)/2,b],0.021,'A_Orta',10)
        for q in(0.08,0.5,0.92): p=a+(b-a)*q; m.sil(p+vek(0,0,-0.01),p+vek(0.07,0,-0.05),0.007,'Demir',6)

EGIM=lambda y:MAHYA_H-CATI_EGIM*abs(y-MAHYA_Y)
def cati():
    z=KAT['cati']; o4=dict(OZEL['CatiMerdiven']); o4['h']=3.6; ozel_duvar('CatiMerdiven',o4,'D_Siva','A_Kaba'); m=P_('CatiMerdiven_Ahsap'); merdiven('Cati1',mat='A_Kaba'); merdiven('Cati2',mat='A_Kaba')
    m.yuz([vek(19.9,11.3,4.0),vek(22.3,11.3,4.0),vek(22.3,15.3,4.0),vek(19.9,15.3,4.0)],'Z_TahtaKaba'); CARP.yuz([vek(19.9,11.3,4.0),vek(22.3,11.3,4.0),vek(22.3,15.3,4.0),vek(19.9,15.3,4.0)],'C'); plaka(m,(19.9,14.1,22.3,15.3),5.8,0.16,'Z_TahtaKaba',alt='A_Kaba',yan='A_Kaba')
    C=P_('CatiArasi_Zemin'); X0,X1,Y0,Y1=8.1,22.3,1.7,15.9; hx,hy0,hy1=19.9,12.1,15.3
    for r in((X0,Y0,hx,Y1),(hx,Y0,X1,hy0),(hx,hy1,X1,Y1)): C.yuz([vek(r[0],r[1],z),vek(r[2],r[1],z),vek(r[2],r[3],z),vek(r[0],r[3],z)],'Z_TahtaKaba',u=vek(0,1,0)); CARP.yuz([vek(r[0],r[1],z),vek(r[2],r[1],z),vek(r[2],r[3],z),vek(r[0],r[3],z)],'C')
    C.yuz([vek(hx,11.3,z-0.3),vek(hx,hy0,z-0.3),vek(X1,hy0,z-0.3),vek(X1,11.3,z-0.3)],'A_Kaba'); CARP.yuz([vek(hx,11.3,z-0.3),vek(hx,hy0,z-0.3),vek(X1,hy0,z-0.3),vek(X1,11.3,z-0.3)],'C'); C.yuz([vek(X1,hy0,z-0.3),vek(hx,hy0,z-0.3),vek(hx,hy0,z),vek(X1,hy0,z)],'A_Kaba')
    A,T,Dv=P_('CatiArasi_Ahsap'),P_('CatiArasi_Tavan'),P_('CatiArasi_Duvar')
    for ya,yb in((Y0,MAHYA_Y),(MAHYA_Y,Y1)): Q=[vek(X0,ya,z+EGIM(ya)),vek(X0,yb,z+EGIM(yb)),vek(X1,yb,z+EGIM(yb)),vek(X1,ya,z+EGIM(ya))]; T.yuz(Q,'Z_TahtaKaba',u=vek(1,0,0)); CARP.yuz(Q,'C')
    for y,sg in((Y0,1),(Y1,-1)): Q=[vek(X1,y,z),vek(X0,y,z),vek(X0,y,z+EGIM(y)),vek(X1,y,z+EGIM(y))]; Q=Q if sg>0 else Q[::-1]; Dv.yuz(Q,'Z_TahtaKaba',u=vek(1,0,0)); CARP.yuz(Q,'C')
    def kalkan(x,sg,pen):
        ys=[Y0,8.15,8.75,9.35,Y1]
        for a,b in zip(ys[:-1],ys[1:]):
            P=[(0,EGIM(a),0,EGIM(b))] if not(pen and 8.1<a<9.3) else [(0,0.9,0,0.9),(2.6,EGIM(a),2.6,EGIM(b))]
            for a0,a1,b0,b1 in P: Q=[vek(x,a,z+a0),vek(x,b,z+b0),vek(x,b,z+b1),vek(x,a,z+a1)]; Q=Q if sg>0 else Q[::-1]; Dv.yuz(Q,'D_Tugla' if not pen else 'Z_TahtaKaba',u=vek(0,1,0))
        Q=[vek(x,Y0,z),vek(x,Y1,z),vek(x,Y1,z+EGIM(Y1)),vek(x,MAHYA_Y,z+MAHYA_H),vek(x,Y0,z+EGIM(Y0))]; CARP.yuz(Q if sg>0 else Q[::-1],'C')
    kalkan(X0,1,False); kalkan(X1,-1,True)
    a=dict(ad='CatiPen',d='x',k=22.5,m=8.75,z=z,g=1.2,a=0.9,u=2.6,tur='pencere'); kasa(A,a,'A_Kaba',0.4); pencere(P_('CatiArasi_Pencere'),P_('Camlar'),a,'A_Beyaz'); 
    for s0,s1,w0,w1 in((8.05,8.15,0.9,2.6),(9.35,9.45,0.9,2.6),(8.05,9.45,2.6,2.7),(8.0,9.5,0.84,0.9)): A.ks((X1-0.03,s0,z+w0),(X1+0.01,s1,z+w1),'A_Kaba',0.005)
    al=math.atan(CATI_EGIM)
    for i,x in enumerate(np.arange(X0+0.35,X1,0.9)):
        for ya,yb in((Y0,MAHYA_Y),(Y1,MAHYA_Y)): p=vek(x,ya,z+EGIM(ya)-0.08); q=vek(x,yb,z+MAHYA_H-0.08); t=birim(q-p); M=np.eye(4); M[:3,:3]=np.stack([t,np.cross(vek(1,0,0),t)*-1,vek(1,0,0)],1); M[:3,1]=np.cross(M[:3,2],M[:3,0]); A.kutu((p+q)/2,(np.linalg.norm(q-p),0.15,0.075),'A_Kaba',0.008,M=M)
        if i%2==0: w=(MAHYA_H-3.05)/CATI_EGIM; A.kutu((x+0.08,MAHYA_Y,z+3.0),(0.06,2*w,0.15),'A_Kaba',0.008)
    A.kutu(((X0+X1)/2,MAHYA_Y,z+MAHYA_H-0.14),(X1-X0,0.10,0.22),'A_Kaba',0.01)
    for x in(11.0,15.05,19.1): A.kutu((x,MAHYA_Y,z+MAHYA_H/2),(0.16,0.16,MAHYA_H-0.2),'A_Kaba',0.012); CARP.ks((x-0.08,MAHYA_Y-0.08,z),(x+0.08,MAHYA_Y+0.08,z+4.8),'C',0)
    A.ks((11.5,11.7,z),(12.5,12.5,z+EGIM(12.1)+0.3),'D_Tugla',0.012); CARP.ks((11.5,11.7,z),(12.5,12.5,z+3.9),'C',0)
    for a_,b_ in(((19.86,12.1),(19.86,15.3)),((19.9,12.06),(21.0,12.06)),((19.9,15.34),(22.3,15.34))):                 # merdiven boslugu korkulugu
        a,b=vek(*a_,z),vek(*b_,z); L=np.linalg.norm(b-a); n=max(1,round(L/0.9))
        for i in range(n+1): A.kutu(a+(b-a)*i/n+vek(0,0,0.5),(0.07,0.07,1.0),'A_Kaba',0.006)
        for h in(0.5,0.96): c=(a+b)/2+vek(0,0,h); A.kutu(c,np.abs(b-a)+vek(0.045,0.045,0.09),'A_Kaba',0.006)
        CARP.yuz([a,b,b+vek(0,0,1.1),a+vek(0,0,1.1)],'C'); CARP.yuz([a+vek(0,0,1.1),b+vek(0,0,1.1),b,a],'C')

ZEMIN_DIS=-1.45
def dis_cephe():
    o,A=P_('Dis_Duvar'),P_('Dis_Ahsap'); x0,y0,x1,y1=-0.2,-0.2,22.7,17.7; zt=lambda y:KAT['cati']+EGIM(y)
    for kn,O,Uu,N,L in(('G',(x0,y0,0),(1,0,0),(0,-1,0),x1-x0),('D',(x1,y0,0),(0,1,0),(1,0,0),y1-y0),('K',(x1,y1,0),(-1,0,0),(0,1,0),x1-x0),('B',(x0,y1,0),(0,-1,0),(-1,0,0),y1-y0)):
        kx=dict(G=('y',0),K=('y',17.5),D=('x',22.5),B=('x',0))[kn]; As=[]
        for a in ACIKLIKLAR+([dict(ad='CatiPen',d='x',k=22.5,m=8.75,z=7.6,g=1.2,a=0.9,u=2.6,tur='pencere')] if kn=='D' else []):
            if a['d']==kx[0] and abs(a['k']-kx[1])<1e-6 and a['tur'] in('pencere','cift','kapi'):
                c=a['m']; u=dict(G=c-x0,K=x1-c,D=c-y0,B=y1-c)[kn]; As.append((u-a['g']/2,u+a['g']/2,a['z']+a['a'],a['z']+a['u'],a))
        d=Cerceve(O,Uu,N,L,As); ust=8.55; d.delikli(o,ZEMIN_DIS+0.0,-0.35,'D_Tas'); d.delikli(o,-0.35,ust,'D_Dis')
        if kn in 'DB':
            n=8
            for i in range(n):
                a,b=L*i/n,L*(i+1)/n; ya=(y0+a) if kn=='D' else (y1-a); yb=(y0+b) if kn=='D' else (y1-b); hs=[t for t in As if t[2]>8]; 
                P=[(ust,ust,zt(yb),zt(ya))]
                o.yuz([d.p(a,ust),d.p(b,ust),d.p(b,max(zt(yb),ust)),d.p(a,max(zt(ya),ust))],'D_Dis',u=d.U)
        for a,b,c,e,q in As:
            if q['tur']=='pencere' and q.get('tip')!='mazgal':
                pervaz(A,d,a,b,c,e,'A_Yesil',pencere=True)
                if q['ad']!='CatiPen':
                    w=(b-a)/2-0.02
                    for u0 in(a-0.13-w,b+0.13):                # kepenkler
                        for s0,s1,w0,w1 in((0,0.05,c,e),(w-0.05,w,c,e),(0.05,w-0.05,c,c+0.09),(0.05,w-0.05,e-0.06,e),(0.05,w-0.05,(c+e)/2-0.03,(c+e)/2+0.03)): A.ks(d.p(u0+s0,w0,0.02),d.p(u0+s1,w1,0.055),'A_Yesil',0.004)
                        nn=int((e-c)/0.11)
                        for i in range(nn): v=c+0.10+(e-c-0.18)*(i+0.5)/nn; A.kutu(d.p(u0+w/2,v,0.036),np.abs(d.U)*(w-0.1)+np.abs(d.N)*0.012+vek(0,0,0.085),'A_Yesil',0.002,M=D4(rx=(28 if kn=='G' else -28) if kn in 'GK' else 0,ry=(28 if kn=='D' else -28) if kn in 'DB' else 0))
            elif q['tur']!='pencere': pervaz(A,d,a,b,c,e,'A_Yesil',buyuk=True)
        for v,h,k_ in((-0.38,0.14,0.05),(3.72,0.22,0.05),(7.45,0.22,0.05)): 
            for u0,u1 in [(0,L)]:
                if not any(t[2]<v+h and t[3]>v for t in As): A.ks(d.p(u0-0.03,v,0),d.p(u1+0.03,v+h,k_),'A_Yesil',0.006)
        for u0,u1 in((-0.02,0.16),(L-0.16,L+0.02)): A.ks(d.p(u0,-0.24,0),d.p(u1,8.5,0.04),'A_Yesil',0.006)
    C=P_('Dis_Cati'); e=1.0; Z=lambda y:KAT['cati']+MAHYA_H-CATI_EGIM*abs(y-MAHYA_Y)+0.16
    for ya,yb in((y0-e,MAHYA_Y),(y1+e,MAHYA_Y)):
        P=[vek(x0-0.7,ya,Z(ya)),vek(x1+0.7,ya,Z(ya)),vek(x1+0.7,yb,Z(yb)),vek(x0-0.7,yb,Z(yb))]; P=P if ya<yb else P[::-1]; C.yuz(P,'B_Kiremit',u=vek(1,0,0)); C.yuz([p-vek(0,0,0.13) for p in P[::-1]],'A_Kaba',u=vek(1,0,0)); A.ks((x0-0.7,ya-0.02,Z(ya)-0.24),(x1+0.7,ya+0.02,Z(ya)+0.01),'A_Yesil',0.006)
        for x in(x0-0.7,x1+0.7): Q=[vek(x,ya,Z(ya)-0.22),vek(x,yb,Z(yb)-0.22),vek(x,yb,Z(yb)+0.02),vek(x,ya,Z(ya)+0.02)]; C.yuz(Q,'A_Yesil'); C.yuz(Q[::-1],'A_Yesil')
    for x,y,s in((0.4,4.5,0.5),(22.1,5.1,0.5),(12.0,12.1,0.45)): C.ks((x-s,y-0.4,Z(y)-0.6),(x+s,y+0.4,13.6),'D_Tugla',0.02); C.ks((x-s-0.08,y-0.48,13.45),(x+s+0.08,y+0.48,13.62),'D_Beton',0.02)
    # on sundurma ve basamaklar
    V=P_('Dis_Sundurma'); X0,X1=8.6,13.9; V.ks((X0,-2.9,-0.16),(X1,y0,-0.02),'Z_TahtaKaba',0.01,lif=0); V.ks((X0+0.1,-2.8,ZEMIN_DIS),(X1-0.1,y0,-0.16),'D_Tas',0.01)
    for i in range(7): z=-0.02-(i+1)*0.2; V.ks((10.0,-2.9-(i+1)*0.30,ZEMIN_DIS-0.05),(12.5,-2.9-i*0.30,z),'E_Mermer',0.012)
    for x in(X0+0.2,10.0,12.5,X1-0.2): V.kutu((x,-2.7,0.45),(0.26,0.26,0.94),'A_Yesil',0.012); V.torna((x,-2.7,0.92),[(0.11,0),(0.12,0.03),(0.095,0.06),(0.09,0.10),(0.092,1.0),(0.075,2.15),(0.085,2.17),(0.12,2.25)],'A_Yesil',18)
    V.ks((X0-0.15,-3.0,3.17),(X1+0.15,y0,3.42),'A_Yesil',0.01); V.ks((X0-0.3,-3.15,3.42),(X1+0.3,y0,3.50),'A_Yesil',0.01)
    for a,b in(((X0+0.2,-2.7),(10.0,-2.7)),((12.5,-2.7),(X1-0.2,-2.7)),((X0+0.2,-2.7),(X0+0.2,-0.3)),((X1-0.2,-2.7),(X1-0.2,-0.3))): 
        a,b=vek(*a,0),vek(*b,0); c=(a+b)/2; V.kutu(c+vek(0,0,0.88),np.abs(b-a)+vek(0.07,0.07,0.06),'A_Yesil',0.006); V.kutu(c+vek(0,0,0.14),np.abs(b-a)+vek(0.05,0.05,0.05),'A_Yesil',0.006); L=np.linalg.norm(b-a)
        for i in range(int(L/0.14)): p=a+(b-a)*(i+0.5)/int(L/0.14); V.kutu(p+vek(0,0,0.5),(0.035,0.035,0.72),'A_Yesil',0.004)

def kanat(og,b,h,stil,yon):
    """kapi kanadi: mentese (0,0,0), +u yonune uzanir; yon: +u'nun dunya vektoru. iki yuzu de kabartmali"""
    u=vek(*yon); n=np.cross(u,vek(0,0,1)); kal=0.044; mat={'koyu':'A_Koyu','dis':'A_Koyu','sade':'A_Yesil','beyaz':'A_Beyaz','tahta':'A_Kaba','gizli':'D_Tugla'}[stil]; z0=0.012; h=h-0.006
    if stil=='gizli':
        og.kutu(u*b/2+vek(0,0,(h+z0)/2),np.abs(u)*b+np.abs(n)*0.10+vek(0,0,h-z0),'D_Tugla',0.004,lif=int(np.argmax(np.abs(u)))); return
    if stil=='tahta':
        k=max(4,round(b/0.15)); e=b/k
        for i in range(k): og.kutu(u*(i+0.5)*e+vek(0,0,(h+z0)/2),np.abs(u)*(e-0.004)+np.abs(n)*0.032+vek(0,0,h-z0),mat,0.005,lif=2)
        for sg in(1,):
            for z in(0.28,h/2,h-0.28): og.kutu(u*b/2+vek(0,0,z)+n*sg*0.030,np.abs(u)*(b-0.06)+np.abs(n)*0.028+vek(0,0,0.14),mat,0.006)
        for sg in(1,-1):
            q=0.052 if sg>0 else 0.018; og.torna(u*(b-0.09)+vek(0,0,1.0)+n*sg*q,[(0,0.008),(0.028,0.006),(0.034,0)][::-1],'DemirPasli',14,np.block([[np.stack([u,np.cross(n*sg,u),n*sg],1),np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]])); t=np.linspace(0,2*np.pi,18,endpoint=False); og.boru([u*(b-0.09+0.045*math.cos(a))+vek(0,0,0.958+0.045*math.sin(a))+n*sg*(q+0.012) for a in t],0.006,'DemirPasli',7,kapali=True)
        for z in(0.28,h-0.28): og.kutu(u*0.24+vek(0,0,z)-n*0.020,np.abs(u)*0.48+np.abs(n)*0.008+vek(0,0,0.045),'DemirPasli',0.003)
        return
    st=0.115 if b>0.7 else 0.10; cols=2 if b>0.72 else 1; w=(b-st*(cols+1))/cols
    satir=[(0.24,0.80),(0.95,h-0.62),(h-0.50,h-0.13)] if stil in('koyu','dis') else [(0.24,0.86),(1.02,h-0.13)]; Pn=[(st+i*(w+st),st+i*(w+st)+w,a,c,None) for i in range(cols) for a,c in satir]
    for sg in(1,-1):
        c=Cerceve(vek(0,0,0)+n*sg*kal/2+(u*b if sg<0 else 0),u if sg>0 else -u,n*sg,b,Pn); A=[((b-p[1],b-p[0]) if sg<0 else (p[0],p[1]))+p[2:] for p in Pn]
        us=sorted({0,b}|{x for p in A for x in p[:2]}); vs=[z0]+sorted({x for p in A for x in p[2:4]})+[h]; sc=olcek(mat); ox,oy=og.r.random(2)*5
        def kv(a0,b0,a1,b1,dik): 
            uv=[(q[1]/sc[0]+ox,q[0]/sc[1]+oy) if dik else (q[0]/sc[0]+ox,q[1]/sc[1]+oy) for q in((a0,b0),(a1,b0),(a1,b1),(a0,b1))]; og.ekle([c.p(a0,b0),c.p(a1,b0),c.p(a1,b1),c.p(a0,b1)],[[0,1,2,3]],uv,mat)
        kv(0,z0,st,h,True); kv(b-st,z0,b,h,True); y=[z0]+[x for s in satir for x in s]+[h]
        for i in range(0,len(y),2): kv(st,y[i],b-st,y[i+1],False)
        if cols==2:
            for a,e in satir: kv(st+w,a,2*st+w,e,True)
        for p in A: pano(og,c,p[0],p[2],p[1],p[3],mat,der=0.0)
        k=np.block([[np.stack([u,np.cross(n*sg,u),n*sg],1),np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]]); q=u*(b-0.058)+vek(0,0,0.98)+n*sg*kal/2; m2='Pirinc'; og.kutu(q+n*sg*0.002-vek(0,0,0.03),np.abs(u)*0.048+np.abs(n)*0.006+vek(0,0,0.20),m2,0.002); og.torna(q,[(0.013,0),(0.011,0.02),(0.012,0.028),(0.024,0.036),(0.029,0.050),(0.026,0.064),(0.014,0.072),(0,0.074)],m2 if stil!='beyaz' else 'Porselen',18,k); og.sil(q-vek(0,0,0.075)+n*sg*0.004,q-vek(0,0,0.075)+n*sg*0.0062,0.006,'Lastik',10)
    for P in([u*0-n*kal/2,u*0+n*kal/2],[u*b+n*kal/2,u*b-n*kal/2]): a,e=P; og.yuz([a+vek(0,0,z0),e+vek(0,0,z0),e+vek(0,0,h),a+vek(0,0,h)],mat,u=vek(0,0,1))
    og.yuz([-n*kal/2+vek(0,0,h),n*kal/2+vek(0,0,h),n*kal/2+u*b+vek(0,0,h),-n*kal/2+u*b+vek(0,0,h)],mat,u=u); og.yuz([n*kal/2+vek(0,0,z0),-n*kal/2+vek(0,0,z0),-n*kal/2+u*b+vek(0,0,z0),n*kal/2+u*b+vek(0,0,z0)],mat,u=u)

def kapilar():
    L=[]; N=[]
    for a in KAPILAR:
        T=T_DIS if abs(a['k']) in(0,22.5,17.5) and a['d']=='y' and a['k'] in(0,17.5) else T_IC; ac=a.get('ac',{'dis':'+y','civili':'-y'}.get(a.get('kilit'),'+y')); nv=vek(*{'+x':(1,0,0),'-x':(-1,0,0),'+y':(0,1,0),'-y':(0,-1,0)}[ac]); ks=vek(0,1,0) if a['d']=='x' else vek(1,0,0); kal=0.05 if a['stil']=='gizli' else 0.026
        orta=(vek(a['k'],0,0) if a['d']=='x' else vek(0,a['k'],0))+nv*(T/2-kal); g=a['g']; m=a['m']; P=[(m-g/2+0.004,ks,g-0.008,'')] if a['tur']=='kapi' else [(m-g/2+0.004,ks,g/2-0.006,'_Sol'),(m+g/2-0.004,-ks,g/2-0.006,'_Sag')]
        if a.get('mente')==1 and a['tur']=='kapi': P=[(m+g/2-0.004,-ks,g-0.008,'')]
        for s,u,b,ek in P:
            o=Orgu(sum(map(ord,a['ad']+ek))); kanat(o,b,a['u'],a['stil'],u); h=orta+ks*s+vek(0,0,a['z']); ad='Kapi_'+a['ad']+ek; N.append((ad,o,h)); isa=1 if np.cross(u,nv)[2]>0 else -1
            L.append(dict(ad=a['ad'],nesne=ad,kilit=a.get('kilit',''),stil=a['stil'],x=round(h[0],4),y=round(h[2],4),z=round(h[1],4),aci=-95.0*isa,en=round(b,3),boy=a['u'],ux=float(u[0]),uz=float(u[1])))
    return L,N

ESYA_ODALAR=list(ODALAR)
def kur():
    for ad in ODALAR: oda_kur(ad)
    antre(); servis(); cati()
    for a in ACIKLIKLAR:
        dis=(a['d']=='x' and a['k'] in(0,22.5)) or (a['d']=='y' and a['k'] in(0,17.5)); T=T_DIS if dis else T_IC; od=[n for n,o in ODALAR.items() if any(t[4] is a for k in 'KDGB' for t in kenar_acikliklari(o,k))]; ev=(od or ['ServisMerdiven'])[0]; mt=STIL[ODALAR[ev]['stil']]['p'] if od else 'A_Yesil'
        if a['tur']=='bosluk': mt='Alci'
        kasa(P_(ev+'_Gecit'),a,mt,T); 
        if a['tur']=='pencere': pencere(P_(ev+'_Pencere'),P_('Camlar'),a,'A_Beyaz' if a.get('tip')!='mazgal' else 'DemirPasli')
        elif a['tur']!='bosluk':
            g=a['g']/2; h=T/2+0.02; f=(lambda s,t,z:vek(a['k']+t,s,z)) if a['d']=='x' else (lambda s,t,z:vek(s,a['k']+t,z)); z0,z1=a['z'],a['z']+a['u']
            for Q in([f(a['m']-g,-h,z0),f(a['m']+g,-h,z0),f(a['m']+g,h,z0),f(a['m']-g,h,z0)],[f(a['m']-g,-h,z1),f(a['m']-g,h,z1),f(a['m']+g,h,z1),f(a['m']+g,-h,z1)],[f(a['m']-g,-h,z0),f(a['m']-g,h,z0),f(a['m']-g,h,z1),f(a['m']-g,-h,z1)],[f(a['m']+g,-h,z0),f(a['m']+g,-h,z1),f(a['m']+g,h,z1),f(a['m']+g,h,z0)]): CARP.yuz(Q,'C'); CARP.yuz(Q[::-1],'C')
        else: g=a['g']/2; CARP.yuz([vek(a['m']-g,a['k']-0.12,a['z']),vek(a['m']+g,a['k']-0.12,a['z']),vek(a['m']+g,a['k']+0.12,a['z']),vek(a['m']-g,a['k']+0.12,a['z'])],'C')
    dis_cephe()

if __name__=='__main__':
    import time; t=time.time(); kur(); L,N=kapilar(); print('kuruldu',round(time.time()-t,1),'s; parca',len(parca),'ucgen',sum(o.ucgen() for o in parca.values()),'carpisma',CARP.ucgen(),'kapi',len(N),sum(o.ucgen() for _,o,_ in N))
    import pickle; pickle.dump((parca,CARP,L,N),open(sys.argv[1] if len(sys.argv)>1 else '/tmp/ev.pkl','wb'))
