# -*- coding: utf-8 -*-
"""Elde modellenen esyalar 3: toplanacak esyalar, ortulu mobilyalar (kumas simulasyonu), camasirlar, bahce."""
from esya2 import *
import bpy
def kM(o,c,b,m,p,M): o.kutu((0,0,0),b,m,p,M=M@T(*c))
E={}
def es(ad):
    def d(f): E[ad]=f; return f
    return d
# ---- toplanacaklar
@es('El_Feneri')
def _():
    o=Orgu(200); M=T(rx=90); o.torna((0,0,0),[(0,-0.10),(0.017,-0.10),(0.018,-0.095),(0.018,0.045),(0.020,0.05),(0.030,0.075),(0.031,0.098),(0.029,0.100)],'Celik',22,M); [o.torna((0,0,0),[(0.0195,z),(0.0195,z+0.004),(0.018,z+0.005)],'Bakalit',22,M) for z in np.arange(-0.085,-0.02,0.010)]; o.torna((0,0,0),[(0.029,0.099),(0.010,0.070),(0,0.068)][::-1],'Ayna',22,M); o.torna((0,0,0),[(0.029,0.097),(0,0.0975)],'Cam',22,M); o.kutu((0,0.012,0.019),(0.010,0.022,0.005),'Bakalit',0.002); return o
@es('Pil')
def _(): o=Orgu(201); [ (o.torna((x,0,0),[(0,0),(0.0165,0.0),(0.0165,0.012)],'Bakir',18),o.torna((x,0,0),[(0.0167,0.012),(0.0167,0.056)],'EmayeKirmizi',18),o.torna((x,0,0),[(0.0165,0.056),(0.015,0.058),(0.005,0.0585),(0.005,0.062),(0,0.062)],'Celik',18)) for x in(-0.018,0.018)]; return o
def anahtar(m,s,t,dis=2):
    o=Orgu(t); o.sil((0,0,0),(0.075*s,0,0),0.0036*s,m,10); o.boru([(-0.016*s+0.016*s*C(a)*1.1,0.013*s*S(a)*1.25,0) for a in np.linspace(0,2*PI,17)[:-1]],0.0032*s,m,7,kapali=True); o.torna((0,0,0),[(0.0036*s,0),(0.006*s,0.003*s),(0.0036*s,0.007*s)],m,12,T(0.002*s,0,0,ry=90)); [o.ks(((0.058+i*0.008)*s,-(0.017-0.004*(i%2))*s,-0.0018*s),((0.0635+i*0.008)*s,0,0.0018*s),m,0.0006) for i in range(dis)]; return o
@es('Anahtar_Bodrum')
def _(): return anahtar('DemirPasli',1.35,202,2)
@es('Anahtar_Nine')
def _(): return anahtar('Pirinc',1.15,203,3)
@es('Anahtar_Cati')
def _(): return anahtar('Demir',1.5,204,2)
@es('Civi')
def _(): o=Orgu(205); [ (o.sil((0,y,0),(0.13,y+d,0.0),0.0042,'DemirPasli',6,r2=0.0010),o.torna((0,0,0),[(0.010,0),(0.010,0.003),(0,0.004)],'DemirPasli',7,T(0.001,y,0,ry=-90))) for y,d in((0,0.0),(0.018,-0.012),(0.036,0.008))]; return o
@es('Cuvaldiz')
def _(): o=Orgu(206); o.sil((0,0,0),(0.17,0,0),0.0030,'Celik',8,r2=0.0004); o.boru([(-0.010+0.012*C(a),0.0045*S(a),0) for a in np.linspace(0,2*PI,13)[:-1]],0.0014,'Celik',6,kapali=True); o.boru([(-0.018,0,0),(-0.03,0.01,0.004),(-0.05,0.0,0.002),(-0.06,-0.02,0.001),(-0.045,-0.035,0.001)],0.0012,'Kirmizi_Ip',5); return o
@es('Kurdele')
def _():
    o=Orgu(207); 
    for sg in(-1,1):
        t=np.linspace(0,1,14); G=np.array([[vek(sg*0.055*S(PI*q)*1.0+sg*0.0,0.026*S(2*PI*q)+0.0,0.012+b) for q in t] for b in(-0.011,0.011)]); o.izgara(G,'Kadife_Kirmizi',iki=True); G=np.array([[vek(sg*(0.010+0.05*q)+b*0.9,-0.10*q-0.004,0.004+0.004*S(9*q)+abs(b)*0.1) for q in t] for b in(-0.010,0.010)]); o.izgara(G,'Kadife_Kirmizi',iki=True)
    o.kutu((0,0,0.012),(0.018,0.016,0.024),'Kadife_Kirmizi',0.005); return o
@es('Sac_Tutami')
def _():
    o=Orgu(208); g=o.r
    for i in range(70): a=g.normal(0,0.006); b=g.normal(0,0.004); c=g.normal(0,0.018); L=g.uniform(0.16,0.27); Y=[(a,0.0+b*0,0.006+abs(b)),(a*1.5+0.01*S(i),-L*0.35,0.008+abs(b)),(a*2.2+c*0.7,-L*0.7,0.005+abs(b)*0.6),(a*2.5+c*1.6+0.01,-L,0.002)]; o.boru([vek(*y) for y in Y],0.0007,'Sac',3,kap=False)
    o.boru([(0.010*C(a),-0.03+0.003*S(a),0.008+0.008*S(a)) for a in np.linspace(0,2*PI,13)[:-1]],0.003,'Kirmizi_Ip',6,kapali=True); return o
@es('Gunluk')
def _(): o=Orgu(209); o.ks((-0.075,-0.105,0),(0.075,0.105,0.004),'Deri_Kahve',0.0015); o.ks((-0.072,-0.101,0.004),(0.070,0.101,0.022),'Kagit',0.0005); o.ks((-0.075,-0.105,0.022),(0.075,0.105,0.026),'Deri_Kahve',0.0015); o.ks((-0.079,-0.105,0),(-0.073,0.105,0.026),'Deri_Kahve',0.002); o.ks((0.030,-0.106,-0.001),(0.036,0.106,0.0275),'Kirmizi_Ip',0.0005); return o
for _i,_m in enumerate(('Not_Mektup','Not_El','Not_Daktilo','Not_Gazete')):
    def _f(m=_m,t=210+_i):
        o=Orgu(t); W,H=0.148,0.210; G=np.array([[vek((i/8-0.5)*W,(j/10-0.5)*H,0.0015+0.004*(abs(i/8-0.5)*2)**3*(1 if (i+j)%2 else 0.8)+0.0035*(abs((j/10*3)%1-0.5)*2)**4) for i in range(9)] for j in range(11)]); uv=np.array([[(i/8,j/10) for i in range(9)] for j in range(11)]); o.izgara(G,m,uv=uv,iki=False); return o
    E['Kagit_'+_m[4:]]=_f
# ---- duvar kasasi, kure ...
@es('Kasa_Duvar')
def _():
    o=Orgu(220); m='Demir'; k=o.ks; W,H,D=0.46,0.46,0.30; k((-W/2,-0.03,-H/2),(W/2,0.0,-H/2+0.05),m,0.004); k((-W/2,-0.03,H/2-0.05),(W/2,0,H/2),m,0.004); k((-W/2,-0.03,-H/2),(-W/2+0.05,0,H/2),m,0.004); k((W/2-0.05,-0.03,-H/2),(W/2,0,H/2),m,0.004); a=W/2-0.05
    for P in([(-a,D,-a),(a,D,-a),(a,D,a),(-a,D,a)],[(-a,0,-a),(-a,D,-a),(-a,D,a),(-a,0,a)],[(a,D,-a),(a,0,-a),(a,0,a),(a,D,a)],[(-a,0,-a),(a,0,-a),(a,D,-a),(-a,D,-a)],[(-a,D,a),(a,D,a),(a,0,a),(-a,0,a)]): o.yuz([vek(*p) for p in P],'Kadife_Yesil')
    d=Orgu(221); d.ks((0,-0.045,-a+0.002),(2*a-0.004,0,a-0.002),m,0.006); d.ks((0.03,-0.050,-a+0.03),(2*a-0.034,-0.044,a-0.03),m,0.004); disk(d,(2*a-0.075,-0.05,-0.06),(0,-1,0),[(0.014,0),(0.014,0.02),(0.020,0.022),(0.010,0.03),(0,0.03)],'Pirinc',14); [d.sil((2*a-0.075-0.045*C(q),-0.074,-0.06-0.045*S(q)),(2*a-0.075+0.045*C(q),-0.074,-0.06+0.045*S(q)),0.006,'Pirinc',8) for q in(PI/2,PI/2+2.09,PI/2+4.18)]; [d.sil((-0.01,-0.03,z-0.03),(-0.01,-0.03,z+0.03),0.012,m,10) for z in(-0.11,0.11)]
    c=Orgu(222); disk(c,(0,0,0),(0,-1,0),[(0.042,0),(0.044,0.006),(0.040,0.014),(0.022,0.016),(0.020,0.032),(0,0.034)],'Celik',30); [c.kutu((0.034*S(q),-0.0148,0.034*C(q)),(0.0015,0.001,0.008 if i%5 else 0.012),'Siyah',0,M=np.eye(4)) for i,q in enumerate(np.linspace(0,2*PI,31)[:-1])]; c.kutu((0,-0.0345,0.010),(0.003,0.001,0.016),'Siyah',0); return [('Kasa',o,(0,0,0)),('Kapi',d,(-a+0.002,0,0)),('Kadran',c,(0.0,-0.050,0.03))]
@es('Kure')
def _():
    o=Orgu(223); o.torna((0,0,0),[(0.0,0),(0.12,0),(0.12,0.015),(0.05,0.03),(0.02,0.05),(0.02,0.10),(0.03,0.12),(0.012,0.14),(0.012,0.17)],'A_Maun',22); M=T(0,0,0.35,rx=23); o.torna((0,0,0),[(0.155*S(a),-0.155*C(a)) for a in np.linspace(0,PI,22)],'Dunya',36,M); o.boru([(0.17*S(a),0,0.35-0.17*C(a)) for a in np.linspace(0,PI,18)],0.006,'Pirinc',7); return o
@es('Semsiyelik')
def _():
    o=Orgu(224); o.torna((0,0,0),[(0,0.01),(0.11,0.0),(0.115,0.01),(0.10,0.05),(0.115,0.45),(0.125,0.48),(0.12,0.485),(0.105,0.45),(0.09,0.03),(0,0.03)],'Pirinc',22)
    for x,y,a,b in((0.03,0.02,7,5),(-0.04,-0.01,-9,-4),(0.0,-0.05,2,-10)): M=T(x,y,0.05,rx=a,ry=b); o.torna((0,0,0),[(0.002,0),(0.012,0.10),(0.028,0.50),(0.022,0.62),(0.010,0.63)],'Yun_Siyah',12,M); q=(np.c_[np.array([(0,0,0.6),(0,0,0.80),(0.012,0,0.85),(0.045,0,0.865),(0.072,0,0.84),(0.074,0,0.80)]),np.ones(6)]@M.T)[:,:3]; tup(o,q,[0.008]*6,'A_Orta',8)
    return o
@es('Kuru_Cicek')
def _():
    o=Orgu(225); o.torna((0,0,0),[(0,0.004),(0.05,0),(0.06,0.01),(0.085,0.09),(0.080,0.15),(0.045,0.21),(0.040,0.24),(0.058,0.27),(0.054,0.27),(0.036,0.24),(0.03,0.15),(0,0.12)],'Cini_Vazo',26); g=o.r
    for i in range(15):
        a=g.random()*2*PI; L=g.uniform(0.22,0.42); e=g.uniform(0.03,0.20); Y=bezier([(0,0,0.2),(0.02*C(a),0.02*S(a),0.32),(e*0.7*C(a),e*0.7*S(a),0.24+L*0.8),(e*1.15*C(a),e*1.15*S(a),0.24+L-0.05*(e>0.12))],8); tup(o,Y,np.linspace(0.0022,0.0013,8),'Kuru_Ot',5); p=Y[-1]
        for k in range(3): M=yon(Y[-1]-Y[-2]+g.normal(0,0.006,3),p); r=0.018+0.007*g.random(); o.torna((0,0,0),[(0.003,-0.004),(r*0.75,0.006+0.004*k),(r*(1.1-0.25*k),0.022),(r*(0.8-0.2*k),0.034),(0.0,0.020)],'Kuru_Gul',7,M)
        for k in(3,5): q=Y[k]; b=a+g.normal(0,0.9); d=vek(C(b),S(b),-0.4)*0.05; n=birim(np.cross(d,vek(0,0,1)))*0.012; [o.yuz(f,'Kuru_Ot') for f in([q,q+d*0.5+n,q+d,q+d*0.5-n],[q,q+d*0.5-n,q+d,q+d*0.5+n])]
    return o
@es('Sofra')
def _():
    """bir kisilik sofra takimi"""
    o=Orgu(226); p=lambda r,z:o.torna((0,0,z),[(0,0.002),(r*0.6,0),(r*0.62,0.004),(r,0.018),(r*1.0,0.020),(r*0.62,0.008),(0,0.006)],'Porselen',28); p(0.135,0); p(0.10,0.012); o.torna((0.16,0.12,0),[(0,0),(0.032,0.001),(0.032,0.004),(0.005,0.008),(0.004,0.075),(0.012,0.085),(0.034,0.115),(0.037,0.15),(0.032,0.18)],'Cam',18); o.torna((0.16,0.12,0),[(0.011,0.086),(0.031,0.115),(0.034,0.135),(0,0.135)],'Sarap',16)
    for x,t in((-0.17,0),(-0.195,0),(0.165,1),(0.19,2)): o.kutu((x,-0.04,0.0035),(0.010,0.11,0.0025),'Gumus',0.001); o.kutu((x,0.045,0.0035),(0.016 if t!=1 else 0.018,0.065,0.0022),'Gumus',0.001)
    return o
@es('Somine_Izgara')
def _():
    o=Orgu(227); [tup(o,[(x,-0.16,0.10),(x,-0.155,0.03),(x,0.10,0.10),(x,0.12,0.22)],[0.010]*4,'Demir',7) for x in np.linspace(-0.26,0.26,7)]; [o.sil((-0.28,y,z),(0.28,y,z),0.010,'Demir',7) for y,z in((-0.16,0.10),(0.12,0.22),(0,0.075))]; [o.torna((sg*0.30,-0.19,0),[(0.03,0),(0.02,0.03),(0.014,0.10),(0.018,0.28),(0.012,0.30),(0.028,0.335),(0.022,0.365),(0,0.375)],'Pirinc',14) for sg in(-1,1)]; g=o.r
    for i,(y,z,a,r) in enumerate(((-0.08,0.155,6,0.05),(0.04,0.165,-8,0.055),(-0.02,0.255,14,0.045),(0.0,0.24,-24,0.035))): M=T(0,y,z,rz=a)@T(-0.24,0,0,ry=90); o.torna((0,0,0),[(0,0)]+[(r*(1+0.10*S(k*2.2+i)),k*0.06) for k in range(9)]+[(0,0.48)],'Odun',11,M)
    [o.kutu((0,0,0),(s,s*0.8,s*0.6),'Kor' if g.random()<0.5 else 'Komur',s*0.15,M=T(g.uniform(-0.22,0.22),g.uniform(-0.12,0.08),0.09+g.uniform(0,0.03),rz=g.uniform(0,360),rx=g.uniform(-40,40))) for s in g.uniform(0.03,0.06,34)]; return o
@es('Somine_Aletleri')
def _():
    o=Orgu(228); o.torna((0,0,0),[(0.09,0),(0.09,0.012),(0.03,0.03),(0.010,0.05),(0.010,0.62),(0.022,0.64),(0,0.68)],'Pirinc',16); o.boru([(0.06*C(a),0.06*S(a),0.56) for a in np.linspace(0,2*PI,17)[:-1]],0.005,'Pirinc',6,kapali=True)
    for a in(0.5,2.1,3.7,5.2): p=vek(0.068*C(a),0.068*S(a),0); tup(o,[p+vek(0,0,0.05),p+vek(0,0,0.62)],[0.006]*2,'Demir',8); o.torna(p+vek(0,0,0.60),[(0.008,0),(0.012,0.03),(0.008,0.06),(0,0.068)],'Pirinc',10); o.kutu(p+vek(0,0,0.09),(0.05,0.02,0.09) if a<3 else (0.015,0.015,0.05),'Demir',0.004)
    return o
@es('Kus_Kafesi')
def _():
    o=Orgu(229); m='Pirinc'; r=0.17; o.torna((0,0,0),[(0,0),(r+0.01,0),(r+0.015,0.02),(r,0.035),(0,0.03)],m,24); [o.boru([(r*C(a)*q,r*S(a)*q,z) for q,z in((1,0.03),(1,0.34),(0.92,0.42),(0.66,0.49),(0.3,0.53),(0.02,0.54))],0.0022,m,5) for a in np.linspace(0,2*PI,25)[:-1]]; [o.boru([(r*C(a),r*S(a),z) for a in np.linspace(0,2*PI,25)[:-1]],0.003,m,5,kapali=True) for z in(0.14,0.34)]; o.boru([(0.03*C(a),0,0.57+0.03*S(a)) for a in np.linspace(0,2*PI,13)[:-1]],0.004,m,6,kapali=True); o.sil((-0.1,0,0.2),(0.1,0,0.2),0.005,'A_Orta',7); return o
@es('Bavullar')
def _():
    o=Orgu(230); z=0
    for w,d,h,a,m in((0.72,0.44,0.20,4,'Deri_Kahve'),(0.58,0.38,0.17,-9,'Deri_Siyah'),(0.44,0.30,0.14,12,'Deri_Kahve')):
        M=T(0,0,z,rz=a); kM(o,(0,0,h/2),(w,d,h),m,0.018,M); [kM(o,(x,0,h/2),(0.035,d+0.006,h+0.006),'Deri_Kahve' if m!='Deri_Kahve' else 'Deri_Siyah',0.004,M) for x in(-w*0.3,w*0.3)]; [kM(o,(x,-d/2-0.004,h*0.62),(0.04,0.008,0.035),'Pirinc',0.002,M) for x in(-w*0.3,w*0.3)]; q=(np.c_[np.array([(-0.07,-d/2,h*0.55),(-0.06,-d/2-0.035,h*0.55),(0.06,-d/2-0.035,h*0.55),(0.07,-d/2,h*0.55)]),np.ones(4)]@M.T)[:,:3]; o.boru(list(q),0.008,'Deri_Siyah',7); z+=h+0.004
    return o
@es('Sapka_Kutulari')
def _(): o=Orgu(231); [ (o.torna((x,y,z),[(0,0),(r,0),(r,h*0.72)],mt,28),o.torna((x,y,z+h*0.66),[(r*1.03,0),(r*1.03,h*0.32),(0,h*0.33)],m2,28)) for x,y,z,r,h,mt,m2 in((0,0,0,0.20,0.22,'K_Giyinme','Karton'),(0.01,0.0,0.225,0.16,0.18,'K_Ebeveyn','Kadife_Kirmizi'),(0.38,0.03,0,0.17,0.20,'K_Bebek','Karton'))]; return o
@es('Paravan')
def _():
    o=Orgu(232); x,y,s=-0.75,0,1; w=0.52; H=1.75
    for i in range(3):
        a=math.radians(28*s); M=T(x,y,0,rz=math.degrees(a)); [kM(o,c,b,'A_Koyu',0.004,M) for c,b in(((0.02,0,H/2),(0.04,0.03,H)),((w-0.02,0,H/2),(0.04,0.03,H)),((w/2,0,0.12),(w-0.08,0.03,0.05)),((w/2,0,H-0.03),(w-0.08,0.03,0.06)),((w/2,0,H*0.62),(w-0.08,0.03,0.04)))]; kM(o,(w/2,0,H*0.62/2+0.07),(w-0.08,0.008,H*0.62-0.14),'K_Ebeveyn',0,M); kM(o,(w/2,0,H*0.81),(w-0.08,0.008,H*0.38-0.08),'K_Ebeveyn',0,M); x+=w*C(a); y+=w*S(a); s=-s
    return o
@es('Utu_Masasi')
def _():
    o=Orgu(233); n=14; P=[(-0.55,-0.16),(0.25,-0.16),(0.45,-0.12),(0.58,-0.04),(0.60,0.0),(0.58,0.04),(0.45,0.12),(0.25,0.16),(-0.55,0.16)]; o.yuz([vek(x,y,0.86) for x,y in P],'Keten'); o.yuz([vek(x,y,0.82) for x,y in P[::-1]],'A_Kaba'); [o.yuz([vek(*P[i],0.82),vek(*P[(i+1)%9],0.82),vek(*P[(i+1)%9],0.86),vek(*P[i],0.86)],'Keten') for i in range(9)]
    for sy in(-1,1): kM(o,(0,0,0),(1.05,0.03,0.045),'A_Kaba',0.004,T(0,sy*0.12,0.41,ry=sy*50))
    x=-0.30; o.ks((x-0.09,-0.05,0.862),(x+0.07,0.05,0.875),'Demir',0.004); o.ks((x-0.08,-0.04,0.875),(x+0.04,0.04,0.915),'Demir',0.012); o.boru([(x-0.06,0,0.915),(x-0.06,0,0.965),(x+0.04,0,0.965),(x+0.03,0,0.915)],0.007,'A_Koyu',8); return o
@es('Camasir_Legeni')
def _(): o=Orgu(234); o.torna((0,0,0.32),[(0,0.005),(0.26,0),(0.30,0.22),(0.315,0.23),(0.30,0.235),(0.26,0.02),(0,0.018)],'Celik',28); o.torna((0,0,0.32),[(0.292,0.18),(0,0.18)],'Su',28); [o.kutu((sx*0.18,sy*0.18,0.16),(0.05,0.05,0.32),'A_Kaba',0.005) for sx in(-1,1) for sy in(-1,1)]; o.ks((-0.24,-0.24,0.28),(0.24,0.24,0.32),'A_Kaba',0.005); M=T(0.10,0.0,0.36,rx=0,ry=24); o.kutu((0,0,0.24),(0.02,0.30,0.52),'A_Orta',0.004,M=M); o.kutu((-0.012,0,0.22),(0.008,0.25,0.36),'Celik',0.001,M=M); return o
@es('Anahtar_Askisi')
def _(): o=Orgu(235); o.kutu((0,-0.009,0),(0.34,0.018,0.10),'A_Koyu',0.004); [o.boru([(x,-0.018,-0.015),(x,-0.035,-0.02),(x,-0.04,-0.005)],0.0025,'Pirinc',6) for x in(-0.12,-0.04,0.04,0.12)]; return o
@es('Isik_Dugmesi')
def _(): o=Orgu(236); disk(o,(0,0,0),(0,-1,0),[(0.040,0),(0.038,0.010),(0.024,0.014),(0.022,0.024),(0,0.026)],'Bakalit',22); k=Orgu(237); k.kutu((0,-0.012,0),(0.008,0.026,0.012),'Pirinc',0.002); return [('Dugme',o,(0,0,0)),('Mandal',k,(0,-0.022,0))]
@es('Tahta_Civili')
def _():
    """pencereye/kapiya cakili tahtalar"""
    o=Orgu(238); g=o.r
    for z,a in((0.35,5),(0.80,-7),(1.30,3),(1.72,-4)): M=T(g.normal(0,0.03),-0.02,z,ry=a); o.kutu((0,0,0),(1.65,0.025,0.17),'Z_TahtaKaba',0.004,M=M); [disk(o,(M@np.array([x,-0.013,q,1]))[:3],(0,-1,0),[(0.007,0),(0.005,0.004),(0,0.005)],'DemirPasli',7) for x in(-0.75,0.75) for q in(-0.04,0.04)]
    return o
@es('Palto_1')
def _():
    """duvar askisinda palto ve sapka: karanlikta insan gibi gorunur"""
    o=Orgu(239); n,mk=44,26; G=np.zeros((mk,n+1,3)); H=1.25
    for j in range(mk):
        v=j/(mk-1); rx=0.06+0.17*min(1,(v/0.12))**0.5+0.05*v; ry=0.045+0.05*min(1,v/0.12)+0.045*v
        for i,a in enumerate(np.linspace(0,2*PI,n+1)): f=0.018*v*S(9*a+2*v)+0.010*v*S(17*a); G[j,i]=((rx+f)*C(a),-0.13+(ry+f)*S(a)*(1 if S(a)<0 else 0.75),-0.05-H*v-0.05*max(0,abs(C(a))-0.6)*(v<0.2))
    o.izgara(G[::-1],'Yun_Siyah',uv=np.stack(np.meshgrid(np.linspace(0,4,n+1),np.linspace(0,3,mk)),-1),iki=True)
    for sg in(-1,1): tup(o,[(sg*0.17,-0.13,-0.12),(sg*0.245,-0.14,-0.25),(sg*0.27,-0.155,-0.50),(sg*0.275,-0.17,-0.74)],[0.055,0.066,0.060,0.062],'Yun_Siyah',14); [o.kutu((0.02,-0.255-0.02*q,-0.30-0.22*q),(0.022,0.006,0.022),'Bakalit',0.002) for q in range(3)]
    o.kutu((0,-0.07,-0.02),(0.30,0.012,0.02),'A_Koyu',0.003); o.boru([(0,-0.02,0.05),(0,-0.09,0.03),(0,-0.10,0.07),(0,-0.08,0.09)],0.006,'Pirinc',7); o.torna((0,-0.13,0.03),[(0.155,0),(0.158,0.006),(0.088,0.012),(0.086,0.10),(0.070,0.12),(0.0,0.11)],'Yun_Siyah',26); return o
@es('Palto_2')
def _(): 
    o=E['Palto_1'](); o.mat=[{'Yun_Siyah':'Cuval'}.get(m,m) for m in o.mat]; return o
def carsaf(W,H,t,mat='Keten'):
    o=Orgu(t); n,mk=40,26; g=o.r; f=g.random(6)*6; G=np.zeros((mk,n,3))
    for j in range(mk):
        for i in range(n): u,v=i/(n-1),j/(mk-1); G[j,i]=((u-0.5)*W+0.02*S(v*5+f[0]),(0.05+0.05*v)*S(u*15+f[1]+v*1.2)*v**0.6+0.05*v*S(u*5+f[2]+v*3)-0.0,-H*v-0.05*4*u*(1-u)*(1-v)-0.03*v*S(u*8+f[3]))
    uv=np.stack(np.meshgrid(np.linspace(0,W/0.4,n),np.linspace(H/0.4,0,mk)),-1); o.izgara(G[::-1],mat,uv=uv[::-1]); o.sil((-W/2-0.4,0,-0.0),(W/2+0.4,0,0.0),0.004,'Cuval',6); [o.kutu((x,0,0.0),(0.012,0.02,0.06),'A_Orta',0.002) for x in(-W/2+0.05,0,W/2-0.05)]; return o
@es('Carsaf_1')
def _(): return carsaf(1.5,1.75,240)
@es('Carsaf_2')
def _(): return carsaf(1.1,1.35,241)
@es('Sac_Yuvasi')
def _():
    o=Orgu(242); g=o.r
    for i in range(170): a0=g.random()*2*PI; r=g.uniform(0.28,0.62); z=0.03+0.20*((r-0.28)/0.34)+g.normal(0,0.03); n=14; Y=[(r*(1+0.05*S(k+i))*C(a0+k*0.26),r*(1+0.05*C(k*1.3+i))*S(a0+k*0.26),max(0.006,z+0.03*S(k*0.8+i))) for k in range(n)]; o.boru([vek(*y) for y in Y],g.uniform(0.002,0.006),'Sac' if i%5 else 'Kuru_Ot',3,kap=False)
    o.torna((0,0,0),[(0.56,0.0),(0.44,0.045),(0.2,0.03),(0,0.025)],'Siyah',26); return o
@es('Kagit_Yigini')
def _(): o=Orgu(243); g=o.r; [o.kutu((0,0,0.001+i*0.0016),(0.21,0.297,0.0012),['Kagit','Not_El','Not_Daktilo'][i%3],0,M=T(g.normal(0,0.01),g.normal(0,0.01),0,rz=g.normal(0,9))) for i in range(12)]; return o
for _i in range(3): E[f'Ag_Kose_{_i+1}']=(lambda i=_i: (lambda o:(o.yuz([vek(0,0,0),vek(1,0,0),vek(1,0,-1),vek(0,0,-1)][::-1] if i!=1 else [vek(-.5,0,-.5),vek(.5,0,-.5),vek(.5,0,.5),vek(-.5,0,.5)],f'Ag_{i+1}',uv=[(0,0),(1,0),(1,1),(0,1)]),o)[1])(Orgu(250+i)))
# ---- ortulu mobilya: Blender kumas simulasyonu
def ortu(ad,engel,W,D,h0,t,nx=64,mat='Keten'):
    """engel(o): cisimleri kuran islev; uzerine W x D kumas birakilir"""
    temizle(); e=Orgu(t); engel(e); ob=nesne('engel',e); m=ob.modifiers.new('c','COLLISION'); ob.collision.thickness_outer=0.008; ob.collision.cloth_friction=9; ny=max(8,int(nx*D/W)); V=[(W*(i/nx-0.5),D*(j/ny-0.5),h0) for j in range(ny+1) for i in range(nx+1)]; F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    z=bpy.data.meshes.new('zemin'); z.from_pydata([(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[],[(0,1,2,3)]); zo=bpy.data.objects.new('zemin',z); bpy.context.scene.collection.objects.link(zo); zo.modifiers.new('c','COLLISION'); zo.collision.thickness_outer=0.01; zo.collision.cloth_friction=20
    me=bpy.data.meshes.new('k'); me.from_pydata(V,[],F); k=bpy.data.objects.new('k',me); bpy.context.scene.collection.objects.link(k); c=k.modifiers.new('k','CLOTH'); s=c.settings; s.quality=7; s.mass=0.25; s.tension_stiffness=18; s.compression_stiffness=12; s.shear_stiffness=6; s.bending_stiffness=0.35; s.air_damping=2.0; c.collision_settings.distance_min=0.010; c.collision_settings.collision_quality=3; c.collision_settings.use_self_collision=False; c.point_cache.frame_end=90
    for f in range(1,86): bpy.context.scene.frame_set(f)
    d=k.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.array([v.co for v in d.vertices]); 
    P=P.reshape(ny+1,nx+1,3); o=Orgu(t+1); uv=np.stack(np.meshgrid(np.linspace(0,W/0.4,nx+1),np.linspace(0,D/0.4,ny+1)),-1); o.izgara(P,mat,uv=uv); 
    if o.sinir()[0][2]<-0.2: raise ValueError('kumas dustu')
    return o
def _kut(e,a,b): e.ks(a,b,'A_Koyu',0.03)
@es('Ortulu_Koltuk')
def _(): return ortu('k',lambda e:(_kut(e,(-0.38,-0.36,0.05),(0.38,0.38,0.46)),_kut(e,(-0.38,0.18,0.4),(0.38,0.38,1.08)),_kut(e,(-0.40,-0.34,0.4),(-0.26,0.3,0.68)),_kut(e,(0.26,-0.34,0.4),(0.40,0.3,0.68))),2.35,2.45,1.25,260)
@es('Ortulu_Kanepe')
def _(): return ortu('k',lambda e:(_kut(e,(-1.0,-0.42,0.05),(1.0,0.42,0.46)),_kut(e,(-1.0,0.2,0.4),(1.0,0.42,0.92)),_kut(e,(-1.04,-0.40,0.4),(-0.84,0.4,0.68)),_kut(e,(0.84,-0.40,0.4),(1.04,0.4,0.68))),3.3,2.3,1.1,262,80)
@es('Ortulu_Masa')
def _(): return ortu('k',lambda e:(_kut(e,(-0.60,-0.40,0.72),(0.60,0.40,0.78)),_kut(e,(-0.55,-0.35,0.0),(0.55,0.35,0.72)),e.torna((0.15,0,0.78),[(0.10,0),(0.12,0.1),(0.05,0.24),(0,0.25)],'A_Koyu',14)),2.3,2.1,1.15,264)
@es('Ortulu_Figur')
def _(): return ortu('k',lambda e:(e.torna((0,0,1.42),[(0.09*S(a),0.14-0.125*C(a)) for a in np.linspace(0,PI,12)],'A_Koyu',18),tup(e,[(0,0,1.38),(0,0,1.50)],[0.055]*2,'A_Koyu',12),tup(e,[(-0.20,0,1.34),(0,0.0,1.40),(0.20,0,1.34)],[0.055,0.075,0.055],'A_Koyu',12),tup(e,[(0,0,1.38),(0,0,1.0),(0,0,0.02)],[0.13,0.12,0.16],'A_Koyu',16),[tup(e,[(sg*0.21,0,1.33),(sg*0.24,-0.02,1.05),(sg*0.21,-0.10,0.82)],[0.045,0.04,0.035],'A_Koyu',10) for sg in(-1,1)]),2.9,2.9,1.78,266,84)
# ---- bahce
def agac(t,H,k0):
    o=Orgu(t); g=o.r
    def dal(p,d,L,r,sv):
        n=max(4,int(L/0.35)); Y=[p]; R=[r]; q=p.copy(); d=birim(d)
        for i in range(n): d=birim(d+g.normal(0,0.13+0.03*sv,3)+vek(0,0,0.035 if sv<2 else -0.01)); q=q+d*L/n; Y.append(q.copy()); R.append(r*(1-0.70*(i+1)/n))
        tup(o,Y,R,'B_Kabuk',[12,8,6,4,3][min(sv,4)])
        if sv>=4 or r<0.007: return
        m=[k0,5,5,4][sv]
        for j in range(m): i=int(n*(0.30+0.68*(j+g.random()*0.6)/m)) if sv else int(n*(0.42+0.56*(j+0.5*g.random())/m)); i=min(max(i,1),n); b=birim(np.cross(d,g.normal(0,1,3))); e=birim(d*g.uniform(0.35,0.8)+b*g.uniform(0.6,1.0)+vek(0,0,0.12)); dal(Y[i],e,L*g.uniform(0.42,0.66),R[i]*g.uniform(0.50,0.72),sv+1)
    dal(vek(0,0,-0.2),vek(g.normal(0,0.08),g.normal(0,0.08),1),H*0.62,0.22*H/8,0); [tup(o,[(0,0,0.25),(0.28*C(a),0.28*S(a),0.05),(0.65*C(a+0.2),0.65*S(a+0.2),-0.12)],[0.13,0.09,0.03],'B_Kabuk',8) for a in np.linspace(0,2*PI,6)[:-1]]; return o
@es('Agac_1')
def _(): return agac(281,9.0,7)
@es('Agac_2')
def _(): return agac(285,7.0,6)
@es('Agac_3')
def _(): return agac(290,11.0,8)
@es('Cit')
def _():
    o=Orgu(295); W=3.0; m='DemirPasli'; [o.sil((-W/2,0,z),(W/2,0,z),0.018,m,6) for z in(0.25,1.55)]; [ (o.sil((x,0,0.05),(x,0,1.85),0.011,m,5),o.torna((x,0,1.85),[(0.011,0),(0.026,0.04),(0.0,0.14)],m,5)) for x in np.linspace(-W/2+0.1,W/2-0.1,18)]; o.kutu((-W/2,0,1.05),(0.09,0.09,2.1),m,0.01); return o
@es('Cali')
def _():
    o=Orgu(296); g=o.r
    for i in range(46): a=g.random()*2*PI; e=g.uniform(0.2,1.1); L=g.uniform(0.5,1.1); d=vek(C(a)*S(e),S(a)*S(e),C(e)); Y=[vek(0.08*C(a),0.08*S(a),-0.05)]; [Y.append(Y[-1]+birim(d+g.normal(0,0.35,3))*L/4) for _ in range(4)]; tup(o,Y,np.linspace(0.010,0.002,5),'B_Kabuk',4)
    return o
