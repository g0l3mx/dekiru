# -*- coding: utf-8 -*-
"""Elde modellenen esyalar 1: aydinlatma, muzik aletleri, saat, telefon, kitaplar, perdeler, cerceveler. On yuz -Y, taban z=0."""
from ortak import *
E={}
def es(ad):
    def d(f): E[ad]=f; return f
    return d
S,C,PI=math.sin,math.cos,math.pi
def T(x=0,y=0,z=0,rz=0,rx=0,ry=0,s=1.0): return D4(rz=rz,rx=rx,ry=ry,t=(x,y,z),s=s)
def daire(r,n=24,z=0,c=(0,0)): return [vek(c[0]+r*C(2*PI*i/n),c[1]+r*S(2*PI*i/n),z) for i in range(n)]
def tup(o,yol,R,mat,n=14,ic=None):
    """degisken yaricapli boru (R: her noktada yaricap)"""
    Y=np.array(yol,float); m=len(Y); tg=np.gradient(Y,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; up=vek(0,0,1) if abs(tg[0][2])<0.9 else vek(0,1,0); a=birim(np.cross(tg[0],up)); G=[]
    for i in range(m): a=birim(a-tg[i]*(a@tg[i])); b=np.cross(tg[i],a); G.append([Y[i]+(a*C(2*PI*k/n)+b*S(2*PI*k/n))*R[i] for k in range(n+1)])
    G=np.array(G); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Y,axis=0),axis=1))]; sc=olcek(mat); r=np.mean(R); uv=np.stack([np.broadcast_to(np.linspace(0,1,n+1)[None]*max(1,round(2*PI*r/sc[0])) if 2*PI*r>sc[0] else np.linspace(0,2*PI*r/sc[0],n+1)[None],(m,n+1)),np.broadcast_to(L[:,None]/sc[1],(m,n+1))],-1); o.izgara(G,mat,uv=uv,ters=False)
    if ic: o.izgara(G,ic,uv=uv,ters=True)
    return G
def bezier(P,n=16):
    P=np.array(P,float); t=np.linspace(0,1,n)[:,None]; return (1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]
def mum(o,c,h=0.14,r=0.011,alev=True,mat='Mum'):
    c=np.asarray(c,float); g=o.r; o.torna(c,[(r*1.02,0),(r,0.004),(r*0.97,h*0.6),(r*0.94,h*0.96),(r*0.80,h),(r*0.35,h-0.003),(0,h-0.003)],mat,12)
    for _ in range(4): a=g.random()*6.28; L=g.uniform(0.25,0.7)*h; q=c+vek(C(a)*r*0.95,S(a)*r*0.95,0); tup(o,[q+vek(0,0,h*0.99),q+vek(C(a)*0.001,S(a)*0.001,h-L*0.5),q+vek(0,0,h-L)],[0.0018,0.0024,0.0032],mat,6)
    o.sil(c+vek(0,0,h-0.004),c+vek(0.001,0,h+0.009),0.0009,'Siyah',5)
    if alev: ALEV.append(c+vek(0.001,0,h+0.010))
ALEV=[]
def ampul(o,c,s=1.0,yukari=True,mat='Ampul'):
    d=1 if yukari else -1; o.torna(c,[(0.006*s,0),(0.0105*s,0.012*s*d),(0.0135*s,0.024*s*d),(0.012*s,0.036*s*d),(0.006*s,0.052*s*d),(0.0,0.062*s*d)] if d>0 else [(0,-0.062*s),(0.012*s,-0.052*s),(0.0175*s,-0.036*s),(0.0155*s,-0.02*s),(0.008*s,-0.006*s),(0.007*s,0)],mat,10); AMPUL.append(np.asarray(c,float)+vek(0,0,0.03*s*d))
AMPUL=[]
def kol_avize(o,a,R,z0,z1,sark=0.18,mat='Pirinc',r=0.008):
    d=vek(C(a),S(a),0); y=[d*q+vek(0,0,z) for q,z in((0.03,z0),(R*0.25,z0-sark*0.75),(R*0.62,z0-sark),(R*0.92,z1-0.10),(R,z1-0.02))]; Y=[]; 
    for i in range(len(y)-1):
        p0,p1,p2,p3=y[max(i-1,0)],y[i],y[i+1],y[min(i+2,len(y)-1)]
        for t in np.linspace(0,1,6)[:-1]: Y.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    Y.append(y[-1]); tup(o,Y,np.linspace(r*1.25,r*0.8,len(Y)),mat,8); return d*R+vek(0,0,z1)
def damla(o,p,s=1.0): p=np.asarray(p,float); o.torna(p+vek(0,0,-0.052*s),[(0,0),(0.0085*s,0.010*s),(0.0062*s,0.026*s),(0.002*s,0.042*s),(0.0006*s,0.052*s)],'Kristal',6)
def zincir(o,a,b,mat='Pirinc',r=0.0045,hal=0.045):
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); n=max(1,int(L/(hal*0.78))); t=(b-a)/L; u=birim(np.cross(t,vek(0.3,1,0.1))); v=np.cross(t,u)
    for i in range(n): c=a+t*(i+0.5)*L/n; w=u if i%2 else v; o.boru([c+t*C(q)*hal*0.5+w*S(q)*hal*0.27 for q in np.linspace(0,2*PI,11)[:-1]],r,mat,5,kapali=True)
def avize(R,kat,zinc,kr=True,tohum=1):
    o=Orgu(tohum); z=-zinc; o.torna((0,0,0),[(0.0,-0.075),(0.02,-0.07),(0.045,-0.045),(0.085,-0.02),(0.095,-0.004),(0.095,0)],'Pirinc',20); zincir(o,(0,0,-0.07),(0,0,z)); g=[(0.012,0),(0.03,-0.02),(0.022,-0.05),(0.05,-0.09),(0.062,-0.14),(0.04,-0.20),(0.02,-0.26),(0.028,-0.30),(0.055,-0.34),(0.075,-0.40),(0.06,-0.47),(0.03,-0.52),(0.02,-0.55),(0.034,-0.58),(0.02,-0.62),(0,-0.635)]; k=R/0.55; o.torna((0,0,z),[(r*k**0.5,q*k**0.5) for r,q in g][::-1],'Pirinc',18); M=[]; q=k**0.5
    for j,(n,Rj,zk) in enumerate(kat):
        uc=[]
        for i in range(n):
            a=2*PI*(i+0.5*(j%2))/n; p=kol_avize(o,a,Rj,z-0.36*q+zk,z-0.30*q+zk,0.16*q); o.torna(p,[(0.0,-0.022),(0.012,-0.020),(0.020,-0.006),(0.048,0.004),(0.050,0.008),(0.020,0.010),(0.015,0.016),(0.015,0.030)],'Pirinc',14); mum(o,p+vek(0,0,0.028),0.085,0.0105,False,'Fildisi'); ampul(o,p+vek(0,0,0.112),0.95); uc.append(p)
            if kr:
                for w in range(6): b=2*PI*w/6; damla(o,p+vek(C(b)*0.046,S(b)*0.046,0.004),0.9)
        if kr:
            for i in range(n):
                p0,p1=uc[i],uc[(i+1)%n]; ic=vek(0,0,z-0.09*q)
                for (a_,b_,sk) in((p0,p1,0.16*q),(p0,ic,0.10*q)):
                    m=max(6,int(np.linalg.norm(b_-a_)/0.032))
                    for t in np.linspace(0.04,0.96,m): c=a_+(b_-a_)*t-vek(0,0,4*sk*t*(1-t)); o.torna(c,[(0,-0.0085),(0.0082,0),(0,0.0085)],'Kristal',5)
    if kr:
        for w in range(14): b=2*PI*w/14; damla(o,(C(b)*0.072*q,S(b)*0.072*q,z-0.41*q),1.3)
        damla(o,(0,0,z-0.632*q),2.0)
    return o
@es('Avize_Buyuk')
def _(): return avize(0.85,[(12,0.85,0.0),(6,0.46,0.34)],1.35)
@es('Avize_Kucuk')
def _(): return avize(0.42,[(6,0.42,0.0)],0.30,tohum=2)
@es('Avize_Sade')
def _(): return avize(0.36,[(5,0.36,0.0)],0.35,False,3)
@es('Aplik_Antika')
def _():
    o=Orgu(4); o.torna((0,0,0),[(0,-0.022),(0.018,-0.021),(0.034,-0.012),(0.048,-0.010),(0.058,0)],'Pirinc',20,T(rx=90,s=(1,1,1)))
    for sg in(-1,1):
        Y=bezier([(sg*0.01,-0.02,0),(sg*0.05,-0.10,-0.10),(sg*0.13,-0.13,-0.09),(sg*0.11,-0.12,0.03)],12); tup(o,Y,np.linspace(0.007,0.006,12),'Pirinc',8); p=Y[-1]; o.torna(p,[(0,-0.012),(0.014,-0.008),(0.030,0.002),(0.032,0.006),(0.014,0.010),(0.013,0.022)],'Pirinc',14); ampul(o,p+vek(0,0,0.02),1.15); o.torna(p+vek(0,0,0.006),[(0.028,0),(0.038,0.018),(0.044,0.045),(0.040,0.075),(0.050,0.100),(0.058,0.112)],'Cam_Buzlu',18)
    return o
def samdan(n,h,tohum):
    o=Orgu(tohum); o.torna((0,0,0),[(0.075,0),(0.078,0.006),(0.070,0.014),(0.035,0.022),(0.018,0.035),(0.013,0.06),(0.022,0.075),(0.022,0.082),(0.011,0.10),(0.010,h*0.55),(0.020,h*0.60),(0.011,h*0.66),(0.010,h-0.03),(0.016,h-0.02),(0.026,h-0.006),(0.027,h),(0.012,h),(0.011,h+0.02)],'Gumus',18); mum(o,(0,0,h),0.15)
    for i in range(n): a=2*PI*i/n+(PI/2 if n==2 else 0.3)-(PI/2 if n==2 else 0); d=vek(C(a),S(a),0); y=bezier([d*0.01+vek(0,0,h*0.60),d*0.07+vek(0,0,h*0.48),d*0.14+vek(0,0,h*0.60),d*0.13+vek(0,0,h*0.90)],12); tup(o,y,[0.005]*12,'Gumus',7); p=y[-1]; o.torna(p,[(0.004,-0.012),(0.022,0),(0.024,0.004),(0.011,0.006),(0.010,0.02)],'Gumus',14); mum(o,p+vek(0,0,0.004),0.12+0.03*o.r.random())
    return o
@es('Samdan_5')
def _(): return samdan(4,0.36,5)
@es('Samdan_3')
def _(): return samdan(2,0.32,6)
@es('Mumluk')
def _():
    o=Orgu(7); o.torna((0,0,0),[(0.0,0.002),(0.060,0),(0.078,0.012),(0.080,0.014),(0.074,0.013),(0.058,0.004),(0.018,0.005),(0.014,0.012),(0.013,0.034),(0.016,0.036)],'Pirinc',20); o.boru([(0.075+0.022+0.022*C(a),0,0.018+0.018*S(a)) for a in np.linspace(0,2*PI,12)[:-1]],0.003,'Pirinc',6,kapali=True); mum(o,(0,0,0.012),0.11,0.0115); return o
for _k,(_n,_t) in enumerate(((3,8),(5,9),(1,10))):
    def _f(n=_n,t=_t):
        o=Orgu(t); g=o.r
        for i in range(n): a=2*PI*i/max(n,1)+g.random(); d=0 if n==1 else 0.035+0.03*g.random(); r=0.016+0.012*g.random(); h=0.05+0.12*g.random(); c=(C(a)*d,S(a)*d,0); mum(o,c,h,r); o.torna(c,[(r*2.1,0),(r*1.8,0.003),(r*1.2,0.006),(r,0.012)],'Mum',12)
        return o
    E[f'Mum_{_k+1}']=_f
@es('Gaz_Lambasi')
def _():
    o=Orgu(11); o.torna((0,0,0),[(0.065,0),(0.067,0.008),(0.045,0.018),(0.022,0.035),(0.018,0.06),(0.030,0.075),(0.062,0.095),(0.070,0.125),(0.055,0.155),(0.026,0.165),(0.026,0.185),(0.034,0.190),(0.034,0.205),(0.020,0.212)],'Pirinc',22); o.torna((0,0,0.20),[(0.030,0),(0.032,0.01),(0.043,0.05),(0.040,0.08),(0.026,0.12),(0.023,0.22)],'Cam',18); o.sil((0.03,0,0.198),(0.052,0,0.198),0.002,'Pirinc',6); o.torna((0.056,0,0.198),[(0,-0.003),(0.008,-0.002),(0.008,0.002),(0,0.003)],'Pirinc',10,T(ry=90)); ALEV.append(vek(0,0,0.222)); return o
@es('Fener')
def _():
    o=Orgu(12); o.torna((0,0,0),[(0.0,0.0),(0.072,0),(0.075,0.01),(0.075,0.045),(0.05,0.055),(0.045,0.065)],'DemirPasli',20); o.torna((0,0,0.065),[(0.040,0),(0.052,0.04),(0.052,0.09),(0.038,0.135)],'Cam',18); o.torna((0,0,0.20),[(0.044,0),(0.050,0.012),(0.034,0.03),(0.030,0.055),(0.040,0.06),(0.020,0.075),(0,0.078)],'DemirPasli',18)
    for sg in(-1,1): o.boru([(sg*0.062,0,0.03),(sg*0.070,0,0.10),(sg*0.062,0,0.18),(sg*0.040,0,0.235)],0.004,'DemirPasli',6)
    o.boru([(0.062*C(a),0,0.20+0.12*S(a)) for a in np.linspace(0,PI,12)],0.0025,'DemirPasli',6); ALEV.append(vek(0,0,0.085)); return o
# ---- saat
@es('Saat_Ayakli')
def _():
    o=Orgu(20); m='A_Maun'; k=o.ks; W,D=0.52,0.28
    k((-W/2,-D/2,0),(W/2,D/2,0.12),m,0.008); k((-W/2+0.02,-D/2+0.015,0.12),(W/2-0.02,D/2,0.44),m,0.006); k((-W/2-0.012,-D/2-0.012,0.44),(W/2+0.012,D/2,0.475),m,0.01); w=0.19
    for sg in(-1,1): k((sg*w-0.035,-D/2+0.04,0.475),(sg*w+0.035,D/2,1.62),m,0.006); o.torna((sg*(w+0.052),-D/2+0.055,0.48),[(0.016,0),(0.016,0.03),(0.011,0.04),(0.012,1.08),(0.016,1.10),(0.016,1.13)],'Pirinc' if 0 else m,12)
    k((-w,D/2-0.015,0.475),(w,D/2,1.62),'A_Koyu',0.0); k((-w,-D/2+0.04,0.475),(w,-D/2+0.06,0.52),m,0.003); k((-w,-D/2+0.04,1.56),(w,-D/2+0.06,1.62),m,0.003); o.yuz([vek(-w+0.03,-D/2+0.05,0.52),vek(w-0.03,-D/2+0.05,0.52),vek(w-0.03,-D/2+0.05,1.56),vek(-w+0.03,-D/2+0.05,1.56)],'Cam'); k((-W/2-0.012,-D/2-0.012,1.62),(W/2+0.012,D/2,1.66),m,0.01); k((-W/2+0.01,-D/2+0.03,1.66),(W/2-0.01,D/2,2.12),m,0.006); y=-D/2+0.028; c=vek(0,y,1.89)
    for P in((-W/2+0.01,-W/2+0.06,1.66,2.12),(W/2-0.06,W/2-0.01,1.66,2.12),(-W/2+0.06,W/2-0.06,1.66,1.69),(-W/2+0.06,W/2-0.06,2.09,2.12)): k((P[0],-D/2,P[2]),(P[1],-D/2+0.03,P[3]),m,0.005)
    k((-W/2-0.02,-D/2-0.02,2.12),(W/2+0.02,D/2,2.15),m,0.008); o.supur([(0,0),(0.05,0),(0.05,0.03),(0,0.04)],[(-W/2,-D/2+0.03,2.15),(-W/2+0.06,-D/2+0.03,2.23),(-0.09,-D/2+0.03,2.27),(-0.05,-D/2+0.03,2.33)],m,(0,-1,0),uc=True); o.supur([(0,0),(0.05,0),(0.05,0.03),(0,0.04)],[(0.05,-D/2+0.03,2.33),(0.09,-D/2+0.03,2.27),(W/2-0.06,-D/2+0.03,2.23),(W/2,-D/2+0.03,2.15)],m,(0,-1,0),uc=True); o.torna((0,-D/2+0.02,2.15),[(0.03,0),(0.035,0.03),(0.018,0.06),(0.030,0.10),(0.034,0.13),(0.02,0.17),(0,0.20)],m,14)
    M=T(0,y,1.89,rx=90); q=daire(0.172,40); o.yuz([vek(p[0],y-0.0005,1.89+p[1]) for p in q],'Kadran',uv=[(0.5+p[0]/0.172*0.49,0.5+p[1]/0.172*0.49) for p in q]); o.boru([(0.178*C(a),y-0.004,1.89+0.178*S(a)) for a in np.linspace(0,2*PI,37)[:-1]],0.006,'Pirinc',8,kapali=True)
    for x in(-0.07,0.07): zincir(o,(x,0.02,1.58),(x,0.02,1.16+x),r=0.0016,hal=0.022); o.torna((x,0.02,0.94+x),[(0.0,0),(0.026,0.004),(0.028,0.01),(0.028,0.19),(0.026,0.196),(0.004,0.205),(0.003,0.22)],'Pirinc',16)
    s=Orgu(21); s.ks((-0.008,-0.003,-0.72),(0.008,0.003,0),'Pirinc',0.001); s.torna((0,0,-0.74),[(0,-0.012),(0.05,-0.010),(0.075,-0.002),(0.078,0.002),(0.05,0.010),(0,0.012)],'Pirinc',28,T(rx=90))
    def ibre(L,w): i=Orgu(22); i.yuz([vek(-w,0,-L*0.18),vek(w,0,-L*0.18),vek(w*0.6,0,L*0.7),vek(0,0,L),vek(-w*0.6,0,L*0.7)],'Siyah'); i.torna((0,0,0),[(0,-0.004),(0.010,-0.003),(0.010,0.003)],'Siyah',10,T(rx=90)); return i
    return [('Govde',o,(0,0,0)),('Sarkac',s,(0,-0.01,1.55)),('Akrep',ibre(0.095,0.008),(0,y-0.007,1.89)),('Yelkovan',ibre(0.145,0.006),(0,y-0.010,1.89))]
@es('Saat_Somine')
def _():
    o=Orgu(23); m='A_Siyah'; o.ks((-0.20,-0.08,0),(0.20,0.08,0.035),m,0.008); G=[(x,z) for x,z in((-0.17,0.035),(0.17,0.035),(0.16,0.10),(0.115,0.18),(0.09,0.25),(0.05,0.29),(0,0.302),(-0.05,0.29),(-0.09,0.25),(-0.115,0.18),(-0.16,0.10))]
    o.yuz([vek(x,-0.065,z) for x,z in G],m); o.yuz([vek(x,0.065,z) for x,z in G[::-1]],m); n=len(G); [o.yuz([vek(G[i][0],-0.065,G[i][1]),vek(G[i][0],0.065,G[i][1]),vek(G[(i+1)%n][0],0.065,G[(i+1)%n][1]),vek(G[(i+1)%n][0],-0.065,G[(i+1)%n][1])],m) for i in range(n)]
    q=daire(0.07,28); o.yuz([vek(p[0],-0.067,0.185+p[1]) for p in q],'Kadran',uv=[(0.5+p[0]/0.07*0.49,0.5+p[1]/0.07*0.49) for p in q]); o.boru([(0.073*C(a),-0.069,0.185+0.073*S(a)) for a in np.linspace(0,2*PI,25)[:-1]],0.004,'Pirinc',7,kapali=True); o.yuz([vek(-0.003,-0.0685,0.185),vek(0.003,-0.0685,0.185),vek(0.012,-0.0685,0.24)],'Siyah'); o.yuz([vek(-0.003,-0.0685,0.187),vek(0.0,-0.0685,0.182),vek(0.038,-0.0685,0.196)],'Siyah'); return o
# ---- muzik
@es('Gramofon')
def _():
    o=Orgu(30); m='A_Maun'; o.ks((-0.20,-0.20,0),(0.20,0.20,0.03),m,0.008); o.ks((-0.185,-0.185,0.03),(0.185,0.185,0.15),m,0.004); o.ks((-0.20,-0.20,0.15),(0.20,0.20,0.172),m,0.008)
    for sg in(-1,1): o.ks((sg*0.15-0.012,-0.19,0.03),(sg*0.15+0.012,-0.183,0.15),'Pirinc',0.002)
    o.boru([(0.185,0,0.09),(0.26,0,0.09),(0.26,0,0.03)],0.006,'Celik',8); o.sil((0.26,0,0.03),(0.31,0,0.03),0.011,'A_Siyah',10); Y=np.array([(0.0,0.175,0.10),(0,0.215,0.20),(0,0.225,0.32),(0,0.18,0.44),(0,0.08,0.52),(0,-0.05,0.565),(0,-0.17,0.585)]); t=np.linspace(0,1,7); q=np.linspace(0,1,30); from scipy.interpolate import CubicSpline; Y=CubicSpline(t,Y)(q); R=0.016+0.012*q+0.23*np.clip((q-0.35)/0.65,0,1)**2.6; tg=np.gradient(Y,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; n=48; G=[]
    for i in range(30): a=vek(1,0,0); b=np.cross(tg[i],a); fl=0.055*np.clip((q[i]-0.45)/0.55,0,1)**1.5; G.append([Y[i]+(a*C(2*PI*k/n)+b*S(2*PI*k/n))*R[i]*(1+fl*(abs(C(4*2*PI*k/n))*2-1.2)) for k in range(n+1)])
    G=np.array(G); uv=np.stack([np.broadcast_to(np.linspace(0,3,n+1)[None],(30,n+1)),np.broadcast_to(q[:,None]*2,(30,n+1))],-1); o.izgara(G,'Pirinc',uv=uv); o.izgara(G,'Pirinc',uv=uv,ters=True); o.boru([(0.0,0.17,0.17),(0.12,0.13,0.24),(0.12,0.02,0.222),(0.075,-0.03,0.205)],0.007,'Gumus',8); o.torna((0.075,-0.035,0.188),[(0,0),(0.022,0.002),(0.024,0.012),(0.012,0.02),(0,0.022)],'Gumus',14); o.torna((0,-0.01,0.172),[(0.155,0),(0.155,0.010),(0.150,0.013),(0,0.013)],'Yun_Siyah',32)
    p=Orgu(31); p.torna((0,0,0),[(0.0,0),(0.145,0),(0.146,0.0015),(0.144,0.003),(0.050,0.0032)],'Plak',48); p.torna((0,0,0.0033),[(0.050,0),(0,0.0002)],'Etiket_Plak',24); p.sil((0,0,0),(0,0,0.012),0.003,'Celik',8); return [('Govde',o,(0,0,0)),('Plak',p,(0,-0.01,0.186))]
@es('Piyano')
def _():
    o=Orgu(33); m='A_Siyah'; W=1.50; k=o.ks
    k((-W/2+0.03,-0.02,0.10),(W/2-0.03,0.30,1.22),m,0.004); k((-W/2,-0.04,1.22),(W/2,0.32,1.26),m,0.01); k((-W/2+0.03,-0.03,0.02),(W/2-0.03,0.30,0.12),m,0.006)
    for sg in(-1,1):
        x=sg*(W/2-0.03); k((x-0.03,-0.02,0),(x+0.03,0.31,1.22),m,0.006); k((x-0.035,-0.33,0.56),(x+0.035,0.0,0.72),m,0.012); o.torna((x,-0.27,0.03),[(0.028,0),(0.030,0.02),(0.020,0.04),(0.026,0.10),(0.035,0.22),(0.030,0.34),(0.022,0.44),(0.034,0.47),(0.034,0.53)],m,16); k((x-0.05,-0.34,0),(x+0.05,0.0,0.035),m,0.008)
    k((-W/2+0.06,-0.31,0.58),(W/2-0.06,0.0,0.63),m,0.004); c=Orgu(34); d_=0.0235; n=52; x0=-n*d_/2
    for i in range(n): dz=-0.006 if i in(11,12,33) else 0; o.ks((x0+i*d_+0.0005,-0.292,0.632+dz),(x0+(i+1)*d_-0.0005,-0.145,0.655+dz),'Fildisi',0.001)
    for i in range(n-1):
        if (i+5)%7 in(0,1,3,4,5): x=x0+(i+1)*d_; o.ks((x-0.006,-0.245,0.655),(x+0.006,-0.145,0.667),'A_Siyah',0.002)
    k((-W/2+0.06,-0.145,0.63),(W/2-0.06,-0.02,0.74),m,0.01); 
    for sg in(-1,0,1): # on panolar
        xa,xb=sg*0.47-0.215,sg*0.47+0.215; o.supur([(0,0),(0.010,0.004),(0.010,0.018),(0,0.024)],[(xa,-0.021,0.80),(xa,-0.021,1.16),(xb,-0.021,1.16),(xb,-0.021,0.80)],m,(0,-1,0),kapali=True)
    o.supur([(0,0),(0.010,0.004),(0.010,0.018),(0,0.024)],[(-0.62,-0.021,0.17),(-0.62,-0.021,0.52),(0.62,-0.021,0.52),(0.62,-0.021,0.17)],m,(0,-1,0),kapali=True); k((-0.30,-0.075,0.79),(0.30,-0.05,0.80),m,0.003); M=T(0,-0.035,0.80,rx=-12); o.kutu((0,0,0.12),(0.60,0.010,0.22),m,0.004,M=M)
    for x in(-0.12,0,0.12): o.sil((x,-0.02,0.06),(x,-0.12,0.05),0.008,'Pirinc',8); o.kutu((x,-0.135,0.048),(0.035,0.05,0.008),'Pirinc',0.003)
    for sg in(-1,1): o.boru([(sg*0.52,-0.02,1.02),(sg*0.52,-0.09,1.00),(sg*0.52,-0.12,1.03)],0.006,'Pirinc',8); o.torna((sg*0.52,-0.12,1.03),[(0.02,0),(0.022,0.004),(0.009,0.006),(0.009,0.02)],'Pirinc',12); mum(o,(sg*0.52,-0.12,1.034),0.09,0.010,False)
    return o
@es('Piyano_Taburesi')
def _():
    o=Orgu(35); o.torna((0,0,0.46),[(0.0,0.0),(0.17,0),(0.178,0.012),(0.178,0.05),(0.165,0.075),(0.10,0.088),(0,0.092)],'Kadife_Kirmizi',28); o.torna((0,0,0.18),[(0.03,0),(0.055,0.03),(0.03,0.07),(0.022,0.12),(0.022,0.28)],'A_Siyah',16)
    for i in range(3): a=2*PI*i/3+0.5; d=vek(C(a),S(a),0); tup(o,bezier([d*0.03+vek(0,0,0.22),d*0.14+vek(0,0,0.24),d*0.17+vek(0,0,0.10),d*0.22+vek(0,0,0.012)],10),np.linspace(0.024,0.014,10),'A_Siyah',10)
    return o
@es('Telefon')
def _():
    o=Orgu(36); m='Bakalit'; P=[(0.0,0.0),(0.10,0.0),(0.105,0.008),(0.10,0.02),(0.075,0.05),(0.055,0.085),(0.05,0.10),(0,0.10)]; o.torna((0,0,0),P[::1],m,4,T(rz=45,s=(1.32,1.12,1))); M=T(0,-0.0650,0.0515,rx=61); o.torna((0,0,0),[(0.0,0.006),(0.018,0.006),(0.020,0.0065),(0.046,0.0065),(0.048,0.0)][::-1],'Fildisi',28,M); o.torna((0,0,0.0068),[(0.043,0),(0.043,0.002),(0.018,0.002)],m,28,M)
    for i in range(10): a=math.radians(60+i*30); o.torna((0.031*C(a),0.031*S(a),0.0092),[(0.0062,0),(0,0.0002)],'Fildisi',10,M)
    for sg in(-1,1): o.boru([(sg*0.045,0,0.09),(sg*0.055,0,0.112),(sg*0.055,-0.03,0.128)],0.006,m,7); o.boru([(sg*0.045,0,0.09),(sg*0.055,0,0.112),(sg*0.055,0.03,0.128)],0.006,m,7)
    h=Orgu(37); tup(h,bezier([(-0.085,0,0.0),(-0.05,0,0.032),(0.05,0,0.032),(0.085,0,0.0)],14),[0.013]*14,m,10)
    for sg in(-1,1): h.torna((sg*0.090,0,-0.034),[(0,0),(0.026,0.002),(0.030,0.010),(0.024,0.026),(0.012,0.040),(0,0.042)],m,18,T())
    g=[(0.10+0.012*C(t*2.6),0.05+0.03*t/16+0.0*t,0.010+0.012*S(t*2.6)) for t in np.linspace(0,30,110)]; o.boru([(0.10+0.02*S(i*0.02),0.02+0.0022*i,0.012) for i in range(0,60,6)],0.003,'Lastik',6); return [('Govde',o,(0,0,0)),('Ahize',h,(0,0,0.130))]
@es('Muzik_Kutusu')
def _():
    o=Orgu(38); m='A_Maun'; o.ks((-0.09,-0.065,0),(0.09,0.065,0.07),m,0.004); o.ks((-0.095,-0.07,0),(0.095,0.07,0.010),m,0.003); o.kutu((0,0,0.045),(0.186,0.02,0.004),'Pirinc',0.001,M=T(0,0.066,0.07,rx=-75)); o.kutu((0,0,0.055),(0.18,0.012,0.115),m,0.003,M=T(0,0.066,0.068,rx=-18)); o.kutu((0,-0.0065,0.055),(0.15,0.001,0.09),'Ayna',0,M=T(0,0.066,0.068,rx=-18)); o.kutu((0,0,0.0705),(0.165,0.115,0.002),'Kadife_Kirmizi',0.0005)
    b=Orgu(39); b.torna((0,0,0),[(0.018,0),(0.018,0.004),(0.003,0.005),(0.0025,0.02)],'Pirinc',14); b.torna((0,0,0.02),[(0.002,0),(0.004,0.012),(0.030,0.022),(0.034,0.024),(0.008,0.034),(0.006,0.044),(0.008,0.052),(0.003,0.058),(0.006,0.064),(0.0065,0.070),(0,0.076)],'Porselen',14); [tup(b,bezier([(sg*0.006,0,0.070),(sg*0.022,0,0.074),(sg*0.020,0,0.094),(sg*0.004,0,0.104)],8),[0.0018]*8,'Porselen',6) for sg in(-1,1)]; return [('Govde',o,(0,0,0)),('Balerin',b,(0,0,0.071))]
# ---- kitap
def kitap(o,x,y,z,w,d,h,egik=0.0,yat=False,M=None):
    """sirti -Y'ye bakan kitap; doku atlasi: 32 sutun x 2 satir (58 sirt)"""
    i=int(o.r.integers(58)); u0,v0=(i%32)/32,1-(i//32+1)*0.5; u1,v1=u0+1/32,v0+0.5; e=0.003; ku=lambda a,b:(u0+e+(u1-u0-2*e)*a,v0+0.01+0.48*b); q=np.eye(4); q[:3,3]=(x,y,z); q=q@D4(ry=egik); q=q if M is None else M@q
    def f(P,uv): P=(np.c_[np.array(P,float),np.ones(len(P))]@q.T)[:,:3]; o.ekle(P,[list(range(len(P)))],uv,'Kitaplar')
    b=min(0.006,w*0.25); f([(b*0.4,-b,0),(w-b*0.4,-b,0),(w-b*0.4,-b,h),(b*0.4,-b,h)],[ku(0.1,0),ku(0.9,0),ku(0.9,1),ku(0.1,1)]); K=ku(0.5,0.5); k2=ku(0.55,0.56)
    for P in([(0,0,0),(b*0.4,-b,0),(b*0.4,-b,h),(0,0,h)],[(w-b*0.4,-b,0),(w,0,0),(w,0,h),(w-b*0.4,-b,h)]): f(P,[ku(0,0),ku(0.1,0),ku(0.1,1),ku(0,1)])
    kp=[ku(0.02,0.36),ku(0.98,0.36),ku(0.98,0.40),ku(0.02,0.40)]; f([(0,d,0),(0,0,0),(0,0,h),(0,d,h)],kp); f([(w,0,0),(w,d,0),(w,d,h),(w,0,h)],kp); p=0.004; sy=[(0.83,0.02),(0.98,0.02),(0.98,0.06),(0.83,0.06)]
    if M is not None: f([(p*0.6,d-p,p),(w-p*0.6,d-p,p),(w-p*0.6,0,p),(p*0.6,0,p)],sy); f([(0,d,0),(p*0.6,d,0),(p*0.6,0,0),(0,0,0)],kp); f([(w-p*0.6,d,0),(w,d,0),(w,0,0),(w-p*0.6,0,0)],kp); f([(p*0.6,0,0),(p*0.6,d,0),(p*0.6,d,h),(p*0.6,0,h)],kp); f([(w-p*0.6,d,0),(w-p*0.6,0,0),(w-p*0.6,0,h),(w-p*0.6,d,h)],kp)
    f([(p*0.6,0,h-p),(w-p*0.6,0,h-p),(w-p*0.6,d-p,h-p),(p*0.6,d-p,h-p)],sy); f([(w-p*0.6,d-p,0),(p*0.6,d-p,0),(p*0.6,d-p,h),(w-p*0.6,d-p,h)],sy); f([(0,0,h),(p*0.6,0,h),(p*0.6,d,h),(0,d,h)],kp); f([(w-p*0.6,0,h),(w,0,h),(w,d,h),(w-p*0.6,d,h)],kp); f([(0,-b,h),(w,-b,h),(w,0,h),(0,0,h)],kp)
def raf_doldur(o,x0,x1,y,z,h,d=0.20,dol=0.92):
    x=x0; g=o.r
    while x<x1-0.02:
        if g.random()>dol: x+=g.uniform(0.04,0.16); continue
        n=int(g.integers(2,9)); hh=h*g.uniform(0.66,0.93); ww=g.uniform(0.022,0.05)
        if g.random()<0.10 and x+0.2<x1:
            zz=z
            for _ in range(int(g.integers(2,5))): t=g.uniform(0.025,0.045); M=np.eye(4); M[:3,3]=(x+0.19,y,zz); kitap(o,0,0,0,t,0.15,0.18,M=M@D4(ry=-90)@D4(rz=0)); zz+=t
            x+=0.21; continue
        for _ in range(n):
            w=ww*g.uniform(0.85,1.15)
            if x+w>x1: x=x1; break
            kitap(o,x,y+g.uniform(0,0.02),z,w,d*g.uniform(0.75,0.95),hh*g.uniform(0.96,1.0)); x+=w+0.0008
        if g.random()<0.4 and x+0.09<x1: kitap(o,x+0.002,y+0.01,z+0.0005,ww,d*0.85,hh*0.95,egik=-g.uniform(8,16)); x+=ww+0.065
def kitaplik(t,W=1.20,H=2.62,alt=0.80):
    o=Orgu(t); m='A_Koyu'; D=0.34; k=o.ks; k((-W/2,-D,0),(W/2,0,0.10),m,0.006); k((-W/2,-D-0.02,0.10),(W/2,0,0.13),m,0.006)
    for x in(-W/2,W/2-0.035): k((x,-D+0.02,0.13),(x+0.035,0,H-0.12),m,0.004)
    k((-W/2+0.035,-0.012,0.13),(W/2-0.035,0,H-0.12),m,0.0); k((-W/2-0.0,-D-0.015,alt),(W/2,0,alt+0.035),m,0.008); k((-W/2+0.035,-D+0.02,0.13),(W/2-0.035,-D+0.06,alt),m,0.002)
    for sg in(-1,1): # alt dolap kapaklari
        xa,xb=(-W/2+0.045,-0.005) if sg<0 else (0.005,W/2-0.045); k((xa,-D+0.0,0.145),(xb,-D+0.02,alt-0.01),m,0.004); o.supur([(0,0),(0.012,0.006),(0.012,0.020),(0,0.030)],[(xa+0.06,-D,0.21),(xa+0.06,-D,alt-0.07),(xb-0.06,-D,alt-0.07),(xb-0.06,-D,0.21)],m,(0,-1,0),kapali=True); o.torna((-sg*-0.035 if 0 else sg*0.035,-D,0.47),[(0.012,0),(0.007,0.010),(0.013,0.020),(0,0.028)],'Pirinc',12,T(rx=90))
    n=5; hs=(H-0.12-alt-0.035)/n
    for i in range(n):
        z=alt+0.035+i*hs
        if i: k((-W/2+0.035,-D+0.03,z-0.022),(W/2-0.035,-0.012,z),m,0.003)
        raf_doldur(o,-W/2+0.045,W/2-0.045,-D+0.055,z,hs-0.03,0.22)
    k((-W/2-0.0,-D-0.0,H-0.12),(W/2,0,H-0.05),m,0.004); o.supur([(0,0),(0.02,0.01),(0.045,0.04),(0.06,0.055),(0.06,0.07),(0,0.07)],[(-W/2,-D,H-0.05),(W/2,-D,H-0.05)],m,(0,-1,0),uc=True); k((-W/2,-D,H-0.05),(W/2,0,H+0.02),m,0.0); return o
for _i in range(3): E[f'Kitaplik_{_i+1}']=(lambda t=_i: kitaplik(40+t))
@es('Kitap_Yigini')
def _():
    o=Orgu(45); z=0
    for i in range(6): t=o.r.uniform(0.022,0.045); M=np.eye(4); M=D4(rz=o.r.uniform(-22,22)); M[:3,3]=(0,0,z); kitap(o,0,0,0,t,0.15,0.21,M=M@np.block([[np.array([[0,0,-1],[0,1,0],[1,0,0]]).T.astype(float),np.array([[-0.10],[-0.07],[0]])],[np.zeros((1,3)),np.ones((1,1))]])@D4()); z+=t
    return o
@es('Kitap_Acik')
def _():
    o=Orgu(46); x=np.linspace(-0.155,0.155,25); z=0.004+0.022*np.abs(S(1)*0+np.sqrt(np.clip(np.abs(x)/0.155,0,1))*(1-0.75*(np.abs(x)/0.155)))*1.6; G=np.array([[(a,b,c) for a,c in zip(x,z)] for b in np.linspace(-0.11,0.11,2)]); uv=np.stack(np.meshgrid(np.linspace(0,2,25),[0,1]),-1).astype(float); uv[...,0]=np.where(uv[...,0]<=1,uv[...,0],2-uv[...,0]); o.izgara(G,'Not_El',uv=uv); o.ks((-0.162,-0.116,0),(0.162,0.116,0.004),'Deri_Kahve',0.001); return o
# ---- perde ve cerceve
def perde(H,W,mat,t,acik=0.42,kirp=True):
    """iki kanat toplanmis perde + kornis; pencere ekseni x=0, duvar y=0, zemin z=0"""
    o=Orgu(t); g=o.r; o.sil((-W/2-0.22,-0.09,H),(W/2+0.22,-0.09,H),0.016,'Pirinc',12); [o.torna((sg*(W/2+0.22),-0.09,H),[(0.016,0),(0.022,0.01),(0.034,0.035),(0.026,0.06),(0,0.075)],'Pirinc',14,T(ry=90*sg)) for sg in(-1,1)]
    for sg in(-1,1): o.boru([(sg*(W/2+0.12),0,H-0.02),(sg*(W/2+0.12),-0.06,H-0.03),(sg*(W/2+0.12),-0.09,H-0.018)],0.008,'Pirinc',8)
    for sg in(-1,1):
        n,mk=70,30; u=np.linspace(0,1,n); v=np.linspace(0,1,mk); w0=W*acik+0.16; G=np.zeros((mk,n,3)); f=9; ph=g.random()*6
        for j,b in enumerate(v):
            z=H-0.03-b*(H-0.05); bag=np.exp(-((b-0.62)/0.16)**2)*0.34 if kirp else 0; w=w0*(1-bag); x=sg*(W/2+0.17-u*w); gen=0.022+0.030*min(1,b*2.5); y=-0.09-gen*np.sin(2*PI*f*u+ph+0.7*np.sin(b*3))-0.012*np.sin(2*PI*2.3*u+b*4+ph)-0.01*b*np.sin(17*u); G[j]=np.stack([x+0.01*np.sin(b*7+u*5),y,np.full(n,z)+0.004*np.sin(2*PI*f*u)],-1)
        L=np.linspace(0,w0*1.9,n)/0.4; uv=np.stack([np.broadcast_to(L[None],(mk,n)),np.broadcast_to((1-v)[:,None]*H/0.4,(mk,n))],-1); o.izgara(G,mat,uv=uv,ters=sg>0,iki=False)
        for i in range(9): x=sg*(W/2+0.15-w0*0.93*i/8); o.boru([(x,-0.09+0.024*C(a),H-0.004+0.024*S(a)) for a in np.linspace(0,2*PI,11)[:-1]],0.0025,'Pirinc',5,kapali=True)
        if kirp: x=sg*(W/2+0.17-w0*0.33); z=H-0.03-0.62*(H-0.05); o.boru([(x+w0*0.36*C(a),-0.095+0.075*S(a),z+0.02*C(a)) for a in np.linspace(0,2*PI,17)[:-1]],0.010,'Kordon',7,kapali=True)
    return o
for _ad,_a in {'Perde_Salon':(3.05,1.30,'Kadife_Kirmizi',50),'Perde_Yesil':(3.05,1.30,'Kadife_Yesil',51),'Perde_Yatak':(2.75,1.20,'Kadife_Kirmizi',52),'Perde_Keten':(2.75,1.20,'Keten',53)}.items(): E[_ad]=(lambda a=_a: perde(*a))
def cerceve(ad,oran,en,mod,t):
    """tablo: duvara asili, arka y=0, merkez (0,0)"""
    o=Orgu(t); w=en; h=en/oran; P={'altin':([(0,0),(0.030,0),(0.046,0.010),(0.050,0.022),(0.040,0.034),(0.030,0.040),(0.034,0.052),(0.028,0.066),(0.014,0.080),(0.010,0.092),(0,0.092)],'Altin'),'koyu':([(0,0),(0.024,0),(0.030,0.008),(0.030,0.026),(0.018,0.036),(0.014,0.052),(0.008,0.060),(0,0.060)],'A_Siyah'),'ince':([(0,0),(0.016,0),(0.019,0.005),(0.019,0.018),(0.010,0.026),(0,0.026)],'A_Koyu'),'maun':([(0,0),(0.026,0),(0.034,0.012),(0.030,0.030),(0.016,0.046),(0.012,0.060),(0,0.064)],'A_Maun')}[mod]; pr,mt=P; g=pr[-1][1]; pr=[(a,g-b) for a,b in pr][::-1]
    o.supur(pr,[(-w/2,0,-h/2),(-w/2,0,h/2),(w/2,0,h/2),(w/2,0,-h/2)],mt,(0,-1,0),kapali=True)
    if mod=='altin':
        for sx in(-1,1):
            for sz in(-1,1): o.torna((sx*(w/2+g*0.45),-0.040,sz*(h/2+g*0.45)),[(0.055,-0.0),(0.045,0.010),(0.030,0.012),(0.022,0.022),(0,0.026)],'Altin',8,T(rx=90) if 0 else np.block([[np.array([[1,0,0],[0,0,-1],[0,1,0]],float),np.array([[sx*(w/2+g*0.45)],[-0.040],[sz*(h/2+g*0.45)]])],[np.zeros((1,3)),np.ones((1,1))]])) if 0 else None
    o.yuz([vek(-w/2,-0.010,-h/2),vek(w/2,-0.010,-h/2),vek(w/2,-0.010,h/2),vek(-w/2,-0.010,h/2)],ad,uv=[(0,0),(1,0),(1,1),(0,1)])
    if ad[0]=='F': o.yuz([vek(-w/2,-0.013,-h/2),vek(w/2,-0.013,-h/2),vek(w/2,-0.013,h/2),vek(-w/2,-0.013,h/2)],'Cam_Cerceve')
    o.yuz([vek(w/2+g*0.8,-0.001,-h/2-g*0.8),vek(-w/2-g*0.8,-0.001,-h/2-g*0.8),vek(-w/2-g*0.8,-0.001,h/2+g*0.8),vek(w/2+g*0.8,-0.001,h/2+g*0.8)],'A_Kaba'); return o
OR=json.load(open(U+'/sanat_oran.json')); EN={'T01':0.95,'T02':0.95,'T05':1.0,'T14':0.9,'T16':1.35,'T19':1.1,'T21':1.5,'T22':1.35,'T24':1.3,'T27':0.95,'T28':1.7,'F01':0.62,'F02':0.30,'F09':0.42}
for _a in OR:
    if _a[0] in 'TF' and _a[1].isdigit(): _k=_a[:3]; _w=EN.get(_k,0.72 if _a[0]=='T' else 0.26); _m=('altin' if int(_a[1:3])%3!=0 else 'koyu') if _a[0]=='T' else ('maun' if _k=='F01' else ['ince','koyu'][int(_a[1:3])%2]); E['Tablo_'+_k]=(lambda a=_a,w=_w,m=_m: cerceve(a,OR[a],w,m,sum(map(ord,a))))
@es('Ayna_Buyuk')
def _():
    o=Orgu(60); w,h=0.95,1.55; pr=[(0,0.10),(0.012,0.088),(0.020,0.07),(0.045,0.055),(0.055,0.035),(0.045,0.012),(0.025,0),(0,0)]; o.supur(pr,[(-w/2,0,-h/2),(-w/2,0,h/2),(w/2,0,h/2),(w/2,0,-h/2)],'Altin',(0,-1,0),kapali=True); o.yuz([vek(-w/2,-0.012,-h/2),vek(w/2,-0.012,-h/2),vek(w/2,-0.012,h/2),vek(-w/2,-0.012,h/2)],'Ayna_Kirli',uv=[(0,0),(1,0),(1,1),(0,1)]); o.torna((0,-0.03,h/2+0.10),[(0.10,-0.01),(0.09,0.01),(0.06,0.015),(0.045,0.03),(0,0.035)],'Altin',10,np.block([[np.array([[1.6,0,0],[0,0,-1],[0,1,0]],float),np.array([[0],[-0.03],[h/2+0.09]])],[np.zeros((1,3)),np.ones((1,1))]])) if 0 else None; return o
