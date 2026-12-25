# -*- coding: utf-8 -*-
"""Evin dosenmesi. Cikti: Assets/Veri/yerlesim.json (Unity ekseninde). Koordinatlar burada Blender duzeninde: x dogu, y kuzey, z yukari."""
import json,os,math,random
from plan import *
U=os.path.dirname(os.path.abspath(__file__)); A_=os.path.dirname(U)+'/Assets'
E_=json.load(open(U+'/esya.json')); M_=json.load(open(U+'/mobilya.json')); Y_=json.load(open(U+'/yuzeyler.json')); ABO=json.load(open(U+'/abo.json')); ORAN=json.load(open(U+'/sanat_oran.json'))
KR={'Nine_A':((-0.6,-0.75,0),(0.6,0.5,1.3)),'Nine_B':((-0.6,-0.75,0),(0.6,0.5,1.3)),**{f'Bebek_{k}':((-0.2,-0.25,0),(0.2,0.18,0.3)) for k in('1','2','3','Kurdeleli')},**{f'Bebek_{k}':((-0.15,-0.19,0),(0.15,0.13,0.47)) for k in('Ayakta','Ayakta2')}}
def sinir(m):
    if m in E_: return E_[m]['min'],E_[m]['max']
    if m in KR: return KR[m]
    b=M_[m]['boyut']; t=ABO[m][3].get('taban','alt'); return ((-b[0]/2,-b[1]/2,0),(b[0]/2,b[1]/2,b[2])) if t=='alt' else (((-b[0]/2,-b[1]/2,-b[2]),(b[0]/2,b[1]/2,0)) if t=='ust' else ((-b[0]/2,-b[1],-b[2]/2),(b[0]/2,0,b[2]/2)))
def klasor(m): return 'Tablo' if m.startswith('Tablo_') else ('Esya' if m in E_ else ('Karakter' if m in KR else 'Mobilya'))
ESYA=[];ISIK=[];CIK=[];HALI=[];NOKTA=[];oda=None;say={}
def O(ad): global oda; oda=ad
def zemin(): return (ODALAR.get(oda) or OZEL[oda])['z'] if oda!='Bahce' else 0.0
def ick(): return ic(ODALAR[oda]) if oda in ODALAR else None
def bak(x,y,tx,ty): return math.degrees(math.atan2(tx-x,-(ty-y)))
def Y(m,x,y,z=0.0,yaw=0.0,s=1.0,id=None,carp=None,eg=(0,0),**k):
    """serbest yerlestirme; z oda zeminine gore. carp: None=otomatik, 0 yok, 1 kutu"""
    a,b=sinir(m); s=(s,s,s) if not isinstance(s,(tuple,list)) else tuple(s); n=say[m]=say.get(m,0)+1; id=id or f'{m}_{oda}_{n}'
    if carp is None: carp=1 if (b[0]-a[0])*s[0]*(b[1]-a[1])*s[1]>0.05 and (b[2]-a[2])*s[2]>0.30 and z<1.2 and not m.startswith(('Perde','Tablo','Palto','Avize','Aplik','Ag_','Carsaf','Zincir','Sofra','Kuru','Lamba_M','Ayna')) else 0
    e=dict(id=id,m=m,k=klasor(m),oda=oda,p=[x,y,zemin()+z],yaw=yaw,eg=list(eg),s=list(s),carp=carp,**k); ESYA.append(e); return e
YON=dict(K=0,G=180,B=90,D=-90)
def D(m,kenar,u,z=0.0,pay=0.01,ek=0.0,s=1.0,**k):
    """sirti duvara: u duvar boyunca dunya koordinati"""
    a,b=sinir(m); x0,y0,x1,y1=ick(); sy=s[1] if isinstance(s,(tuple,list)) else s; t=b[1]*sy+pay; x,y=dict(K=(u,y1-t),G=(u,y0+t),B=(x0+t,u),D=(x1-t,u))[kenar]; return Y(m,x,y,z,YON[kenar]+ek,s,**k)
def T(m,kenar,u,z,pay=0.004,**k): return D('Tablo_'+m,kenar,u,z,pay,carp=0,**k)
def ust(e,sira=0,enaz=0.0):
    """esyanin ust yuzey yuksekligi (oda zeminine gore); sira: yukaridan kacinci"""
    L=[r for r in Y_[e['m']] if r[5]>=enaz]; L=sorted(L,key=lambda r:-r[0]); return e['p'][2]-zemin()+L[sira][0]*e['s'][2]
def U_(e,m,dx=0.0,dy=0.0,sira=0,yaw=0.0,enaz=0.02,dz=0.0,**k):
    """e'nin ustune koy: dx saga, dy one dogru yerel kaydirma (dy<0 on)"""
    a=math.radians(e['yaw']); x=e['p'][0]+dx*math.cos(a)-dy*math.sin(a); y=e['p'][1]+dx*math.sin(a)+dy*math.cos(a); lo,_=sinir(m); k.setdefault('carp',0); r=Y(m,x,y,ust(e,sira,enaz)-(lo[2] if m not in('Komur',) else 0)*(k.get('s',1) if not isinstance(k.get('s',1),(tuple,list)) else k['s'][2])+dz,e['yaw']+yaw,**k); r['ust']=e['id']; return r
def H_(ad,x,y,L,yaw=0,oran=None,z=0.0): HALI.append(dict(ad=ad,x=x,y=y,z=zemin()+z,en=L,boy=L*(oran or ORAN[ad]),yaw=yaw,oda=oda))
def C(ad,x,y,z,yon,en,boy=None,don=0,guc=1.0):
    """cikartma (decal): yon: K G B D duvar, Z zemin, T tavan"""
    CIK.append(dict(ad=ad,x=x,y=y,z=zemin()+z,yon=yon,en=en,boy=boy or en,don=don,guc=guc,oda=oda))
def CD(ad,kenar,u,z,en,boy=None,don=0,guc=1.0): x0,y0,x1,y1=ick(); x,y=dict(K=(u,y1),G=(u,y0),B=(x0,u),D=(x1,u))[kenar]; C(ad,x,y,z,kenar,en,boy,don,guc)
def L_(tur,x,y,z,guc,oda_=None,**k): ISIK.append(dict(tur=tur,x=x,y=y,z=zemin()+z,guc=guc,oda=oda_ or oda,**k))
def perde(m,kenar,u,**k): return D(m,kenar,u,0,0.0,carp=0,**k)
R=random.Random(1987)
# ================================================================= ANTRE
O('Antre'); Y('Avize_Buyuk',11.25,4.3,7.3,0,id='avize_antre',carp=0,elektrik=1); H_('Hali_Antre',11.25,3.5,5.4,90)
k=D('Konsol_1','D',5.6,s=(1.25,1.1,1.08),id='konsol_antre'); D('Ayna_Buyuk','D',5.6,1.92,id='ayna_antre'); U_(k,'Samdan_5',0.45,0,yanik=1); U_(k,'El_Feneri',-0.10,-0.05,yaw=70,id='fener',tur='fener'); U_(k,'Kagit_El',-0.42,-0.04,yaw=12,id='not_fener',tur='not')
D('Saat_Ayakli','B',4.1,id='saat_antre'); D('Sandalye_1','B',1.0); D('Palto_1','D',0.62,1.72,id='palto_antre'); D('Palto_2','D',1.28,1.72); D('Semsiyelik','G',12.7); s=D('Sehpa_Ayakli','D',4.25); U_(s,'Kuru_Cicek'); D('Sandalye_1','D',7.1); D('Radyator','D',8.2); s=D('Sehpa_Ayakli','G',9.85,s=(0.9,0.9,1.0)); U_(s,'Mum_1',yanik=1); D('Bavullar','G',14.35,0,0.05)
T('T28','B',8.05,3.62); T('T02','B',5.55,2.62); T('T03','B',6.72,3.05); T('T09','K',9.95,3.22); T('T01','D',5.6,4.25); T('T04','D',7.6,2.45); T('T26','D',3.95,4.3); T('T07','B',1.0,2.35); T('T21','D',2.6,3.85); T('T22','B',2.6,3.85)
Y('Kova',9.9,8.35); Y('Kasa_Buyuk',9.98,7.6,0,8,s=0.8)
C('Leke_Su1',9.3,2.2,7.3,'T',2.6); C('Leke_Su2',13.2,6.4,7.3,'T',2.2); CD('Leke_Akinti','D',6.8,5.6,1.2,2.6); CD('Catlak','B',2.4,5.7,2.4,2.4); C('Leke_Kan2',11.0,7.9,0,'Z',0.9,guc=0.6); C('Leke_Su2',11.3,0.9,0,'Z',1.6)
# ================================================================= SALON
O('Salon'); H_('Hali_Salon',3.5,4.5,4.7,90); Y('Avize_Kucuk',3.6,4.5,3.6,0,carp=0,elektrik=1); kn=Y('Kanepe_Deri',5.2,4.5,0,-90); s=Y('Sehpa_2',3.65,4.5,0,5); U_(s,'Kitap_Acik',0.1,0.05,yaw=30); U_(s,'Mum_3',-0.18,0.12,yanik=1); U_(s,'Pil',0.2,-0.22,yaw=20,id='pil_salon',tur='pil')
Y('Berjer_1',2.35,2.75,0,bak(2.35,2.75,3.0,4.4)); Y('Ortulu_Koltuk',2.05,6.55,0,bak(2.05,6.55,3.6,5.0),s=0.92); p=D('Piyano','K',3.2,id='piyano'); Y('Piyano_Taburesi',3.2,7.72,0,10); U_(p,'Samdan_3',0.45,0.12,yanik=1); U_(p,'Saat_Somine',-0.05,0.14); T('T19','K',3.2,2.25)
g=Y('Masa_2',0.72,8.42,0,45,s=(1.1,1.35,1)); U_(g,'Gramofon',id='gramofon',tur='gramofon'); U_(g,'Kagit_Mektup',0.26,-0.16,yaw=-20,id='not_kasa',tur='not')
D('Dolap_3','D',4.75); T('T16','D',4.7,2.2); k=D('Konsol_2','D',6.5); U_(k,'Lamba_2',id='lamba_salon',elektrik=1); T('T24','D',6.5,2.2); Y('Lamba_Ayakli',6.95,8.45,0,-35,elektrik=1); Y('Ortulu_Kanepe',3.75,1.05,0,180,s=0.9); s=Y('Sehpa_Ayakli',0.62,0.62); U_(s,'Kuru_Cicek'); s=Y('Sehpa_1',1.3,3.05,0,60); U_(s,'Kitap_Yigini')
for ke,u in(('B',1.95),('B',7.05),('G',2.3),('G',5.2)): perde('Perde_Salon',ke,u)
Y('Somine_Izgara',0.42,4.5,0.034,90,carp=0); Y('Somine_Aletleri',0.85,5.62,0); mz=1.09
Y('Saat_Somine',0.62,4.5,mz,90,carp=0); Y('Samdan_3',0.62,3.95,mz,90,carp=0,yanik=1); Y('Mum_1',0.62,5.05,mz,90,carp=0,yanik=1); Y('Tablo_T05',0.526,4.5,2.15,90,carp=0); L_('ates',0.62,4.5,0.35,110,id='ates_salon')
C('Leke_Is',0.52,4.5,1.0,'B',1.3,1.2); C('Leke_Su1',5.6,7.4,3.6,'T',2.0); CD('Leke_Kuf','K',6.7,2.9,1.5); CD('Leke_Akinti','G',3.75,2.6,0.9,1.6); C('Tirnak',5.75,8.88,1.35,'K',0.7,0.9)
# ================================================================= KUTUPHANE
O('Kutuphane'); H_('Hali_Kutuphane',18.9,5.0,4.4,0); Y('Avize_Kucuk',18.9,5.0,3.6,30,carp=0,elektrik=1)
for i,u in enumerate((15.75,18.85,20.06,21.27)): D(f'Kitaplik_{i%3+1}','K',u)
for i,u in enumerate((4.22,5.43,6.64,7.85)): D(f'Kitaplik_{(i+1)%3+1}','B',u)
for i,u in enumerate((6.85,8.06)): D(f'Kitaplik_{(i+2)%3+1}','D',u)
D('Kitaplik_2','D',3.5); Y('Merdiven_Seyyar',19.9,7.72,0.06,0,eg=(-13,0),carp=0)
m=Y('Masa_Calisma',19.5,2.75,0,0,s=(1.6,1.45,1.02),id='masa_kutuphane'); Y('Sandalye_Buro',19.62,1.86,0,165); U_(m,'Lamba_Masa',0.58,0.16,yaw=160,id='lamba_kutuphane',elektrik=1); U_(m,'Kagit_Yigini',-0.45,0.05,yaw=8); U_(m,'Kagit_Gazete',-0.02,-0.12,yaw=-10,id='not_gazete',tur='not'); U_(m,'Mumluk',0.32,0.2,yanik=1); U_(m,'Kitap_Yigini',-0.62,0.18,yaw=40); U_(m,'Pil',0.38,-0.22,yaw=60,id='pil_kutuphane',tur='pil')
Y('Kure',21.6,2.95,0,20); Y('Koltuk_1',20.35,6.35,0,bak(20.35,6.35,21.9,5.1)); Y('Berjer_2',20.4,4.05,0,bak(20.4,4.05,21.9,5.1)); s=Y('Sehpa_1',19.85,5.2,0,90); U_(s,'Kitap_Acik',yaw=70)
D('Kasa_Duvar','G',18.8,1.65,pay=-0.302,id='kasa',tur='kasa',carp=0); D('Tablo_F01','G',18.8,1.66,pay=0.112,carp=0,id='tablo_kasa',tur='tablo'); T('T11','G',15.95,2.1); T('T06','B',1.0,2.1)
for ke,u in(('G',17.4),('G',20.2),('D',1.9)): perde('Perde_Yesil',ke,u)
Y('Somine_Izgara',22.08,5.1,0.034,-90,carp=0); Y('Somine_Aletleri',21.62,6.16,0); Y('Samdan_3',21.88,4.55,mz,-90,carp=0,yanik=1); Y('Mum_2',21.88,5.6,mz,-90,carp=0); Y('Saat_Somine',21.88,5.1,mz,-90,carp=0); Y('Tablo_T17',21.974,5.1,2.05,-90,carp=0)
C('Leke_Su2',16.8,7.2,3.6,'T',2.2); CD('Leke_Kuf','G',21.6,2.9,1.4); Y('Kitap_Yigini',16.05,3.95,0,20,carp=0); Y('Kitap_Yigini',21.35,7.6,0,70,carp=0); Y('Civi',17.0,8.74,0.02,30,id='civi_kutuphane',tur='civi',carp=0,x_=1)
# ================================================================= ZEMIN KORIDOR
O('ZeminKoridor')
for x in(2.2,6.1,10.0,16.4,20.3): H_('Yolluk_1',x,10.1,3.5,0)
for x in(3.5,8.2,18.6): Y('Avize_Sade',x,10.1,3.4,x*40,carp=0,elektrik=1)
k=D('Konsol_1','K',6.9); U_(k,'Telefon',0.12,0,id='telefon',tur='telefon'); U_(k,'Mumluk',-0.36,0,yanik=1); D('Ayna_3','K',6.9,1.75); D('Sandalye_3','K',1.55); D('Radyator','K',2.35,0,0.02); D('Radyator','G',19.9,0,0.02); D('Sandalye_3','G',9.8); s=D('Sehpa_Ayakli','G',7.4); U_(s,'Vazo_1'); U_(s,'Kuru_Cicek',dz=0.0) if False else None; k=D('Konsol_2','K',18.65); U_(k,'Kuru_Cicek',0.15); U_(k,'Mum_2',-0.25,yanik=1); D('Sandalye_3','G',21.5)
for ke,u in(('G',1.4),('G',4.4),('G',8.6),('G',15.6),('G',18.7),('G',21.0),('K',2.35),('K',8.4),('K',12.4),('K',15.2),('K',19.6)): D('Aplik_Antika',ke,u,1.95,elektrik=1)
T('T08','G',2.9,1.95); T('T10','G',7.5,1.95); T('T12','K',5.35,1.95); T('T25','K',12.95-0.9,2.5) if False else None; T('T20','K',18.65,1.95); T('T18','G',19.85,2.0); T('F03','G',9.8,1.75); T('F04','G',10.35,1.75); T('F07','K',1.5,1.8); T('F08','K',15.75,1.75)
for ke,u in(('B',10.1),('D',10.1)): perde('Perde_Yatak',ke,u,s=(0.86,1,1.06))
C('Leke_Su1',7.0,10.0,3.4,'T',1.8); C('Leke_Su2',19.5,10.2,3.4,'T',1.6); CD('Leke_Kuf','K',21.75,2.7,1.2); CD('El_Izi','G',16.25,1.35,0.24); CD('El_Izi','G',16.0,1.05,0.24,don=25); C('Leke_Kan1',13.8,10.6,0,'Z',1.1,guc=0.7); CD('Catlak','G',3.7,2.6,1.6)
Y('Pil',20.6,9.35,0.0,40,id='pil_koridor',tur='pil',carp=0)
# ================================================================= YEMEK ODASI
O('YemekOdasi'); H_('Hali_Yemek',3.45,14.4,4.3,0); Y('Avize_Kucuk',3.45,14.4,3.5,10,carp=0,elektrik=1); m=Y('Yemek_Masasi',3.45,14.4,0,0,s=(1.72,1.08,1.0),id='masa_yemek'); U_(m,'Samdan_5',0,0,yanik=1); U_(m,'Kuru_Cicek',0.62,0)
for i,x in enumerate((-0.85,0,0.85)):
    for s_ in(-1,1): U_(m,'Sofra',x,s_*0.36,yaw=0 if s_<0 else 180); Y('Sandalye_1',3.45+x+R.uniform(-.04,.04),14.4+s_*(0.88+R.uniform(0,.12)),0,(180 if s_<0 else 0)+R.uniform(-9,9),id=f'sandalye_yemek_{i}{(s_+1)//2}')
for s_ in(-1,1): U_(m,'Sofra',s_*1.10,0,yaw=90*s_); Y('Sandalye_1',3.45+s_*1.78,14.4,0,(-90 if s_>0 else 90)+R.uniform(-6,6),id=f'sandalye_yemek_u{(s_+1)//2}')
b=D('Bufe','G',5.75,s=(1.15,1.05,1.12)); U_(b,'Vazo_1',-0.5); U_(b,'Samdan_3',0.3,yanik=0); T('T27','G',5.75,2.25); b=D('Bufe','G',1.55,s=(1.15,1.05,1.12)); U_(b,'Kavanozlar',0.4); U_(b,'Mum_1',-0.35,yanik=1); T('T14','G',1.55,2.15); D('Dolap_1','D',12.6,id='dolap_yemek',sakla=1); T('T23','D',13.95,2.0); D('Radyator','B',14.4,0,0.02); D('Saat_Ayakli','K',3.5); 
for ke,u in(('B',13.1),('B',15.7),('K',2.1),('K',4.9)): perde('Perde_Yesil',ke,u,s=(0.93,1,1))
C('Leke_Kan1',4.5,14.9,0.0,'Z',1.4,guc=0.8); C('Leke_Su1',5.3,16.0,3.5,'T',1.9); CD('Leke_Kuf','D',16.6,2.8,1.3)
# ================================================================= MUTFAK
O('Mutfak'); oc=D('Ocak','D',13.95,id='ocak'); D('Tezgah_Evye','K',8.75,id='evye'); t=D('Tezgah_Duz','K',10.35); m=Y('Mutfak_Masasi',9.55,14.05,0,0,id='masa_mutfak'); Y('Sarkit',9.55,14.05,3.3,0,carp=0,elektrik=1); Y('Sandalye_4',9.2,13.2,0,172); Y('Sandalye_4',10.3,14.95,0,-12); t2=D('Tezgah_Duz','B',12.9); D('Mutfak_Rafi','B',12.9,1.72); D('Mutfak_Rafi','B',14.1,1.72) if False else None; D('Raf_1','D',12.05)
U_(oc,'Tencere_Buyuk',-0.28,-0.32,sira=1,enaz=0.05); U_(oc,'Caydanlik',0.30,-0.34,sira=1,enaz=0.05,yaw=30); U_(t,'Tencere_Kucuk',-0.2,-0.28); U_(t,'Kavanoz_1',0.35,-0.2); U_(t2,'Kavanoz_2',0.35,-0.2); U_(t2,'Kavanoz_1',0.15,-0.18); U_(t2,'Tava_1',-0.25,-0.3,yaw=20)
U_(m,'Bicak',0.45,-0.1,yaw=25); U_(m,'Mum_2',-0.05,0.12,yanik=1); U_(m,'Kagit_El',-0.42,-0.18,yaw=-15,id='not_mutfak',tur='not'); U_(m,'Pil',0.72,0.2,yaw=70,id='pil_mutfak',tur='pil'); U_(m,'Tencere_Kucuk',0.05,-0.28)
D('Anahtar_Askisi','G',8.75,1.55,id='aski'); Y('Anahtar_Bodrum',8.70,11.355,1.46,0,eg=(90,0),id='anahtar_bodrum',tur='anahtar',carp=0); Y('Cuval',7.44,16.95,0,20); Y('Cuval',7.62,16.25,0,-20,s=0.9); Y('Kasa_Tahta',12.45,15.6,0,80); D('Tahta_Civili','K',12.05,0.0,0.04,id='tahta_arka'); D('Radyator','G',11.6,0,0.02); Y('Kova',12.5,12.78)
C('Leke_Kan2',10.4,13.9,0.80,'Z',0.5,guc=0.9); C('Leke_Kan1',10.9,12.9,0,'Z',1.2,guc=0.6); C('Leke_Su2',8.2,12.4,3.3,'T',2.0); CD('Leke_Is','D',13.95,2.5,1.8,1.2); CD('Leke_Kuf','B',16.6,2.6,1.4)
# ================================================================= HIZMETLI
O('HizmetliOdasi'); H_('Hali_Cati',16.3,14.2,2.4,90); D('Karyola_Demir','D',15.9); k=D('Komodin_2','D',14.55); U_(k,'Gaz_Lambasi',-0.12,yanik=1); U_(k,'Kagit_Mektup',0.15,-0.08,yaw=20,id='not_hizmetli',tur='not'); D('Dolap_1','B',13.1,id='dolap_hizmetli',sakla=1); D('Sifonyer','B',15.2,s=0.95); Y('Sandalye_4',15.15,16.5,0,140); T('F09','D',14.5,1.75); T('F10','B',15.2,1.75); perde('Perde_Keten','K',16.7,s=(0.8,1,0.96)); Y('Sarkit',16.7,14.2,3.2,0,carp=0,elektrik=1); D('Sandik','K',18.05,id='sandik_hizmetli'); Y('Civi',15.1,15.15,1.26,10,id='civi_hizmetli',tur='civi',carp=0)
C('Leke_Su1',15.8,12.6,3.2,'T',1.7); CD('Yazi_Uyuma','B',14.2,2.35,1.5,0.6)
# ================================================================= CAMASIRLIK
O('Camasirlik'); Y('Camasir_Legeni',19.6,16.4,0,20); Y('Utu_Masasi',21.75,12.7,0,90); Y('Carsaf_1',20.6,13.75,2.62,0,id='carsaf_1'); Y('Carsaf_2',20.45,15.15,2.62,0,id='carsaf_2'); Y('Carsaf_1',20.7,14.45,2.62,180,id='carsaf_3'); D('Raf_Depo','D',15.6); D('Radyator','D',13.9,0,0.02); t=D('Tezgah_Duz','B',12.5); U_(t,'Kavanoz_2',0.3,-0.2); U_(t,'Mum_1',-0.3,-0.25,yanik=1); D('Tezgah_Evye','K',21.0,s=(0.95,1,1)); Y('Kova',19.35,15.3); Y('Sarkit',20.6,12.9,3.2,0,carp=0,elektrik=1); Y('Kasa_Tahta',19.25,13.6,0,85)
C('Leke_Su2',20.5,14.6,0,'Z',2.2); C('Leke_Su1',20.4,15.5,3.2,'T',2.0); CD('Leke_Kuf','D',16.7,2.4,1.5); CD('Leke_Akinti','K',19.7,2.2,0.9,1.9)
# ================================================================= UST KORIDOR
O('UstKoridor')
for x in(2.0,5.0,8.6,11.6,17.0,20.2): H_('Yolluk_2',x,10.25,2.75,0)
for x in(3.6,18.7): Y('Avize_Sade',x,10.1,3.3,x*35,carp=0,elektrik=1)
for ke,u in(('K',1.0),('K',4.5),('K',8.9),('K',12.5),('K',15.4),('K',18.8),('G',2.3),('G',15.75),('G',19.4)): D('Aplik_Antika',ke,u,1.95,elektrik=1)
D('Sandalye_2','G',3.6); k=D('Konsol_1','G',19.4); U_(k,'Vazo_1',0.3); U_(k,'Mum_1',-0.25,yanik=1); D('Ayna_1','G',20.6,1.7); k=D('Konsol_2','K',8.9); U_(k,'Lamba_4',id='lamba_ustkor',elektrik=1); D('Radyator','G',21.3,0,0.02); D('Sandalye_2','K',15.3); s=D('Sehpa_Ayakli','K',12.45); U_(s,'Kuru_Cicek'); U_(s,'Pil',0.15,-0.15,id='pil_ust',tur='pil')
T('T13','G',4.55,1.95); T('T15','G',1.3,1.95); T('T06','K',5.35,1.95) if False else None; T('F11','K',5.4,1.75); T('F12','K',5.4,1.35); T('T12','K',18.75-0.0,2.0) if False else None; T('F05','K',19.3,1.7); T('F06','G',16.2,1.75); T('T08','K',3.7,2.0) if False else None
for ke,u in(('B',10.1),('D',10.1)): perde('Perde_Yatak',ke,u,s=(0.86,1,1.02))
C('Leke_Su1',16.4,10.0,3.3,'T',2.0); CD('El_Izi','K',16.2,1.2,0.24,don=-15); CD('Tirnak','K',19.75,1.3,0.6,0.8); CD('Leke_Akinti','K',14.75,2.3,0.6,1.7); CD('Catlak','G',5.0,2.7,1.3)
# ================================================================= EBEVEYN
O('EbeveynOdasi'); H_('Hali_Ebeveyn',2.5,5.7,3.7,0); D('Karyola_Kapitone','G',2.45,id='yatak_ebeveyn'); a=D('Komodin_1','G',1.05); b=D('Komodin_1','G',3.85); U_(a,'Lamba_3',id='lamba_ebeveyn',elektrik=1); U_(b,'Lamba_3',elektrik=1); U_(b,'Pil',0.18,-0.12,id='pil_ebeveyn',tur='pil'); U_(a,'Kagit_Daktilo',0.12,-0.14,yaw=12,id='not_doktor',tur='not'); D('Dolap_1','D',4.9,id='dolap_ebeveyn',sakla=1); s=D('Sifonyer','D',7.3); U_(s,'Ayna_3',0,0.1,dz=0.36+0.36) if False else None; U_(s,'Muzik_Kutusu',0.2,id='muzik_kutusu',tur='muzik'); D('Ayna_1','D',7.3,1.85); k=D('Konsol_2','K',2.6); U_(k,'Samdan_3',yanik=0); T('T14','K',2.6,2.05) if False else T('T05','K',2.6,1.98,s=0.8); Y('Berjer_2',1.05,7.0,0,bak(1.05,7.0,3.2,6.6)); T('T13','G',2.45,2.35,s=0.85); D('Radyator','B',4.35,0,0.02); Y('Avize_Kucuk',3.6,6.1,3.3,0,s=0.85,carp=0,elektrik=1); Y('Paravan',6.715,3.45,0,-170,s=0.9)
for u in(4.3,7.7): perde('Perde_Yatak','B',u)
C('Leke_Su2',1.6,8.2,3.3,'T',1.8); CD('Leke_Kuf','G',0.7,2.6,1.2); CD('Leke_Kan2','D',6.2,1.4,0.5,guc=0.7)
# ================================================================= GIYINME
O('GiyinmeOdasi'); H_('Hali_Giyinme',3.4,1.6,2.3,0); D('Dolap_1','G',4.55,id='dolap_giyinme',sakla=1); D('Dolap_1','G',6.2,id='dolap_giyinme2'); D('Ayna_Buyuk','B',1.55,1.15,id='ayna_giyinme'); Y('Manken_1',1.15,0.75,0,150,id='manken_g1'); Y('Manken_2',6.75,2.3,0,40,id='manken_g2',s=0.98); D('Sapka_Kutulari','K',3.4); Y('Puf_1',3.5,1.55,0,15); D('Raf_1','K',2.1); Y('Sapka_Kutulari',2.15,2.62,1.905,0,s=0.75,carp=0); D('Dolap_2','K',1.2); perde('Perde_Keten','G',2.4,s=(0.8,1,1)); Y('Avize_Sade',3.6,1.6,3.3,0,s=0.85,carp=0,elektrik=1); D('Palto_2','K',4.3,1.7); D('Kadife_','K',4) if False else None
C('Leke_Su1',5.0,1.4,3.3,'T',1.5); CD('Yazi_Bakma','B',1.55,2.35,1.3,0.55)
# ================================================================= COCUK
O('CocukOdasi'); H_('Hali_Cocuk',18.7,6.0,3.2,0); D('Ranza','B',4.55,id='ranza'); Y('Sallanan_At',20.0,6.25,0,-55,id='sallanan_at',tur='at',s=0.85); D('Bebek_Evi','K',20.7,0,0.02,id='bebek_evi'); Y('Kup_Bloklar',18.2,5.1,0,20,carp=0); Y('Kup_Bloklar',18.55,5.35,0,-50,carp=0); Y('Top',18.6,7.2,0,0,id='top',tur='top',carp=0); k=D('Masa_1','B',6.05); U_(k,'Lamba_2',id='lamba_cocuk',elektrik=1); U_(k,'Kagit_El',0.0,-0.13,yaw=30,id='not_cocuk',tur='not') if False else None; m=Y('Masa_2',21.6,3.75,0,0); U_(m,'Kagit_El',0.05,0,yaw=15,id='not_cocuk',tur='not'); U_(m,'Mum_3',-0.2,0.08,yanik=1); D('Sandik','B',7.6,id='sandik_cocuk'); D('Raf_3','G',16.9); b=ESYA[-1]; U_(b,'Bebek_2',0.35,0,id='bebek_c1'); U_(b,'Bebek_3',-0.3,0,yaw=12,id='bebek_c2'); U_(b,'Pil',0.0,-0.1,sira=1,id='pil_cocuk',tur='pil'); Y('Bebek_1',18.3,6.35,0,-35,id='bebek_c3',carp=0); T('F05','G',18.4,1.7); T('F06','B',6.6,1.7); D('Radyator','D',6.0,0,0.02); Y('Avize_Sade',18.8,6.0,3.3,20,carp=0,elektrik=1)
for u in(4.5,7.5): perde('Perde_Keten','D',u)
C('Leke_Su2',16.6,7.6,3.3,'T',1.9); CD('El_Izi','K',18.7,0.9,0.16); CD('El_Izi','K',18.95,1.0,0.16,don=20); CD('El_Izi','K',19.2,1.15,0.16,don=-12); CD('El_Izi','K',19.42,1.38,0.16,don=8); CD('El_Izi','K',19.6,1.75,0.16); CD('El_Izi','K',19.7,2.2,0.16,don=-20); CD('El_Izi','K',19.75,2.7,0.16,don=15); C('El_Izi',19.7,8.5,3.3,'T',0.16); C('El_Izi',19.5,8.1,3.3,'T',0.16,don=30)
# ================================================================= BEBEK (oyuncak bebekler)
O('BebekOdasi'); D('Besik','B',1.5,0,0.05,id='besik'); D('Raf_1','D',0.75); r1=ESYA[-1]; D('Raf_1','D',2.35); r2=ESYA[-1]; D('Raf_3','G',19.6); r3=ESYA[-1]; D('Raf_3','K',17.6); r4=ESYA[-1]; n=0; B_=['1','2','3','1','2','Ayakta','2','1','3']
for r in(r1,r2):
    for sr in(1,2,3,4): n+=1; U_(r,'Bebek_'+B_[n%5],R.uniform(-.06,.06),-0.02,sira=sr,yaw=R.uniform(-12,12),s=0.82,id=f'bebek_{n}',enaz=0.05)
for r in(r3,r4):
    for dx in(-0.42,0.0,0.42): n+=1; U_(r,'Bebek_'+B_[(n*2)%5],dx,-0.02,yaw=R.uniform(-15,15),id=f'bebek_{n}',s=0.95)
Y('Sandalye_3',20.9,1.55,0,bak(20.9,1.55,18.9,1.6),id='bebek_tahti'); U_(ESYA[-1],'Bebek_Kurdeleli',0,0.02,sira=-1 if False else 0,id='bebek_kurdele',tur='kurdele'); Y('Bebek_Ayakta',18.55,0.6,0,30,id='bebek_ayakta',carp=0); Y('Bebek_Ayakta2',18.4,2.55,0,-200,id='bebek_ayakta2',carp=0); Y('Sallanan_Sandalye',16.75,2.05,0,bak(16.75,2.05,19,1.2),s=0.85,id='sandalye_bebek'); Y('Mum_1',20.1,2.05,0,0,carp=0,yanik=1); Y('Mum_2',20.15,0.95,0,0,carp=0,yanik=1); perde('Perde_Keten','G',17.6,s=(0.72,1,0.98)); Y('Avize_Sade',18.8,1.55,3.3,20,s=0.8,carp=0,elektrik=1); Y('Kup_Bloklar',17.7,1.2,0,70,carp=0)
CD('Leke_Kuf','D',1.55,2.9,1.2); C('Leke_Su1',16.4,1.3,3.3,'T',1.5)
# ================================================================= BANYO
O('Banyo'); Y('Kuvet',1.45,16.75,0,0,id='kuvet',tur='kuvet'); D('Lavabo','B',12.55,id='lavabo'); D('Ayna_Buyuk','B',12.55,1.80,s=0.74,id='ayna_banyo'); D('Klozet','D',13.0); D('Dolap_2','D',14.35,s=1.1); D('Radyator','B',15.55,0,0.02); Y('Kova',3.7,16.8); Y('Mum_1',3.05,16.95,0,0,carp=0,yanik=1); Y('Mum_2',2.7,17.05,0,0,carp=0,yanik=1); Y('Sarkit',2.2,14.3,3.2,0,carp=0,elektrik=1,s=0.8); Y('Civi',1.0,12.4,0.845,30,id='civi_banyo',tur='civi',carp=0) if False else U_([e for e in ESYA if e['id']=='lavabo'][0],'Civi',0.2,-0.40,sira=1,yaw=20,id='civi_banyo',tur='civi')
C('Leke_Su2',1.6,15.7,0,'Z',2.0); CD('Leke_Akinti','K',1.5,2.0,1.6,2.2); CD('Leke_Kuf','B',16.6,2.4,1.7); C('Leke_Kuf',2.4,15.5,3.2,'T',2.3); C('Leke_Kan1',2.5,15.6,0,'Z',1.0,guc=0.8); CD('El_Izi','D',16.75,1.2,0.23,don=10)
# ================================================================= MISAFIR
O('MisafirOdasi'); H_('Hali_Misafir',6.6,14.3,2.7,90); D('Karyola_Demir','D',14.4,id='yatak_misafir'); k=D('Komodin_2','D',13.05); U_(k,'Lamba_3',elektrik=1); D('Dolap_1','B',13.0,id='dolap_misafir',sakla=1); Y('Koltuk_3',5.37,16.62,0,bak(5.37,16.62,7,14.5)); s=D('Sifonyer','D',16.35,s=0.9); U_(s,'Kuru_Cicek'); perde('Perde_Yatak','K',6.7); T('T20','D',14.4,2.2); T('F09','B',14.2,1.8); Y('Avize_Sade',6.7,14.2,3.3,50,carp=0,elektrik=1); D('Radyator','B',14.6,0,0.02); k=D('Masa_1','G',5.1); U_(k,'Kagit_Mektup',yaw=10,id='not_misafir',tur='not'); U_(k,'Mum_3',-0.17,0.1,yanik=1)
C('Leke_Su1',7.6,16.3,3.3,'T',1.6); CD('Leke_Akinti','K',5.3,2.2,0.8,1.8)
# ================================================================= DIKIS
O('DikisOdasi'); H_('Hali_Cati',11.0,14.2,2.6,90); D('Dikis_Makinesi','K',11.0,0,0.42,id='dikis'); Y('Sandalye_4',11.05,16.0,0,178); Y('Manken_1',10.05,13.35,0,bak(10.05,13.35,11,11.5),id='manken_1',tur='manken'); Y('Manken_2',12.15,14.3,0,bak(12.15,14.3,11,11.5),id='manken_2',tur='manken'); Y('Manken_3',10.1,15.35,0,bak(10.1,15.35,11,12),id='manken_3',tur='manken'); m=D('Masa_Calisma','B',14.35,s=(1.3,1.1,1)); U_(m,'Kumas_Toplari',-0.05,0.05); U_(m,'Makaralar',0.45,-0.16,yaw=30); U_(m,'Kagit_El',0.3,-0.18,yaw=-12,id='not_dikis',tur='not') ; D('Dolap_1','D',12.55,id='dolap_dikis',sakla=1); r=D('Raf_1','D',15.6); U_(r,'Kumas_Toplari',0,-0.02,sira=2,s=0.72); U_(r,'Sapka_Kutulari',-0.12,0.0,sira=0,s=0.8); U_(r,'Pil',0.1,-0.08,sira=3,id='pil_dikis',tur='pil'); perde('Perde_Keten','K',11.0,s=(1.12,1,1)); Y('Sarkit',11.0,14.3,3.3,0,carp=0,elektrik=1); T('F07','B',12.7,1.8); D('Bank','G',12.35) if False else None
C('Leke_Su2',11.8,16.4,3.3,'T',1.6); CD('Yazi_Igne','B',15.8,1.75,1.7,0.7); 
# ================================================================= NINE
O('NineOdasi'); H_('Hali_Nine',16.7,14.4,3.2,90); D('Karyola_3','D',14.55,s=0.93,id='yatak_nine'); k=D('Komodin_1','D',13.0); U_(k,'Gaz_Lambasi',0.1,yanik=1); U_(k,'Kagit_Mektup',-0.14,-0.06,yaw=20) if False else None; Y('Sallanan_Sandalye',16.3,15.35,0,bak(16.3,15.35,17.0,11.3),id='sandalye_nine',tur='nine'); Y('Nine_A',16.3,15.35,0,bak(16.3,15.35,17.0,11.3),id='nine_a',carp=0); Y('Nine_B',16.3,15.35,0,bak(16.3,15.35,17.0,11.3),id='nine_b',carp=0,gizli=1); s=Y('Sehpa_Ayakli',15.45,15.0,0,10); U_(s,'Gunluk',0.06,-0.08,yaw=20,id='gunluk',tur='gunluk'); U_(s,'Mum_3',-0.12,0.1,yanik=1); D('Sandik','B',12.6,id='sandik_nine'); T('F02','B',12.6,1.7); T('F01','B',13.75,1.85) if False else T('F10','B',13.6,1.75); D('Dolap_4','B',13.95,s=1.05); U_(ESYA[-1],'Mum_1',0.1,yanik=1); U_(ESYA[-2],'Muzik_Kutusu',-0.22) if False else None; Y('Avize_Sade',17.2,14.0,3.3,0,carp=0,elektrik=1); D('Radyator','K',17.15,0,0.02)
for u in(16.0,18.3): perde('Perde_Keten','K',u)
C('Leke_Su1',18.4,12.4,3.3,'T',1.7); CD('Leke_Kuf','D',16.5,2.5,1.4); C('Leke_Su2',16.2,15.2,0,'Z',1.3)
# ================================================================= BODRUM
O('KazanDairesi'); Y('Kazan',8.5,15.75,0,0,id='kazan',tur='kazan'); Y('Komur',11.72,12.5,0,20,s=(0.95,0.9,1)); D('Kurek','D',13.35,0,0.12,eg=(0,0)); D('Pano','D',14.75,1.05,id='pano',tur='pano'); 
for i,y in enumerate((11.75,12.05)): Y('Boru_Duz',7.62,y,2.42,0,carp=0); Y('Boru_Duz',10.62,y,2.42,0,carp=0)
for x in(6.45,6.75): Y('Boru_Duz',x,12.9,2.30,90,carp=0); Y('Boru_Duz',x,15.4,2.30,90,carp=0)
Y('Fici',6.6,12.1); Y('Kasa_Buyuk',12.45,15.9,0,5); Y('Kasa_Buyuk',12.45,15.88,0.62,25,s=0.8,carp=0); Y('Kova',10.6,14.6); Y('Fener',10.3,16.95,0,0,carp=0,yanik=1); Y('Sarkit',10.6,13.9,2.8,0,carp=0,elektrik=1,s=0.7); L_('kor',8.5-0.6,14.98,0.55,18,id='kor_kazan'); m=Y('Kasa_Tahta',10.9,16.95,0,0); U_(m,'Kagit_El',yaw=20,id='not_kazan',tur='not',enaz=0.02); U_(m,'Pil',0.12,0.1,id='pil_kazan',tur='pil',enaz=0.02); D('Raf_Depo','B',13.9)
C('Leke_Is',8.5,17.28,1.6,'K',2.4,2.0); C('Leke_Su2',10.6,13.4,0,'Z',2.3); CD('Leke_Kuf','K',11.6,2.1,1.8); CD('Leke_Akinti','B',12.4,1.7,1.0,2.0); CD('Catlak','D',12.2,1.9,1.8)
O('Depo'); r1=D('Raf_Depo','D',13.0); r2=D('Raf_Depo','D',14.65,id='raf_sigorta'); D('Raf_Depo','K',16.6); D('Dolap_1','K',20.55,id='dolap_depo',sakla=1); D('Raf_Depo','B',12.6); U_(r2,'Sigorta',0.02,-0.26,sira=3,enaz=0.02,id='sigorta',tur='sigorta',s=1.6); Y('Fici',15.15,14.5); Y('Fici',15.1,15.25,0,40); Y('Fici',15.9,14.85,0,80); Y('Kasa_Buyuk',21.75,11.72,0,8); Y('Kasa_Buyuk',21.75,11.72,0.62,-12,s=0.85,carp=0); Y('Kasa_Buyuk',21.0,11.75,0,-4); Y('Kasa_Buyuk',18.65,15.15,0,30); Y('Kasa_Buyuk',18.1,14.4,0,5); Y('Kasa_Tahta',18.2,14.4,0.62,30,carp=0); Y('Cuval',19.0,14.45,0,60); Y('Cuval',17.25,11.85,0,10); Y('Cuval',16.45,11.8,0,-40); Y('Merdiven_Seyyar',22.05,16.4,0.02,-90,eg=(-12,0),carp=0); D('Sandik','K',18.7); Y('Fener',18.6,15.15,0.62,0,carp=0,yanik=1); Y('Sarkit',18.6,13.2,2.8,0,carp=0,elektrik=1,s=0.7); Y('Civi',15.2,15.25,0.89,40,id='civi_depo',tur='civi',carp=0); Y('Bavullar',16.9,17.0,0,170) if False else None
C('Leke_Su2',18.0,16.0,0,'Z',2.0); CD('Leke_Kuf','D',16.2,1.9,1.6); CD('Tirnak','B',15.9,1.2,0.7,0.9)
O('Mahzen')
for x in(15.2,16.05,16.9,17.75,20.9,21.75): D('Fici_Yatik','G',x,0,0.05,id='fici_tebesir' if x==16.9 else None)
for u in(10.0,11.45,15.3,16.75): D('Sarap_Rafi','K',u)
Y('Fici',6.55,9.6); Y('Fici',7.38,9.68,0,50); Y('Kasa_Buyuk',10.2,9.5,0,6); Y('Fener',10.2,9.5,0.62,0,carp=0,yanik=1); Y('Fener',18.6,9.35,0,0,carp=0,yanik=1); Y('Zincir',13.4,9.3,2.55,0); Y('Zincir',14.2,10.8,2.55,40); Y('Sarkit',9.0,10.1,2.6,0,carp=0,elektrik=1,s=0.6); Y('Sarkit',14.2,10.1,2.6,0,carp=0,elektrik=1,s=0.6); Y('Sarkit',19.2,10.1,2.6,0,carp=0,elektrik=1,s=0.6); Y('Pil',10.35,9.62,0.62,30,id='pil_mahzen',tur='pil',carp=0)
C('Leke_Su2',12.4,10.2,0,'Z',1.8); C('Leke_Kan1',12.0,9.7,0,'Z',1.1,guc=0.8); CD('Leke_Akinti','G',13.3,1.5,0.8,1.9); CD('Leke_Kuf','K',13.2,1.8,1.6); CD('El_Izi','G',11.25,1.25,0.23); CD('El_Izi','G',12.72,1.05,0.23,don=30)
O('GizliOda'); Y('Yer_Cemberi',12.0,6.1,0.002,0,id='cember',carp=0); Y('Baglama_Kazigi',12.0,6.1,0,0,id='kazik'); su=D('Tas_Sunak','G',12.0,0,0.25,id='sunak',tur='sunak'); U_(su,'Mum_1',-0.72,0.1,yanik=1); U_(su,'Mum_2',0.72,0.1,yanik=1); U_(su,'Samdan_3',0,0.25,yanik=1); U_(su,'Kagit_Mektup',0.38,-0.2,yaw=-14,id='not_gizli',tur='not')
for i in range(9): a=2*math.pi*(i+0.5)/9; Y(f'Mum_{i%3+1}',12+1.78*math.cos(a),6.1+1.78*math.sin(a)*0.98,0,i*40,carp=0,yanik=1)
for x,y in((9.6,4.1),(14.4,4.1),(9.6,8.4),(14.4,8.4),(10.8,3.95),(13.2,3.95)): Y('Zincir',x,y,2.72,x*30)
Y('Bebek_3',10.2,4.2,0,140,id='bebek_gizli',carp=0); Y('Bebek_1',13.9,4.15,0,-150,id='bebek_gizli2',carp=0); T('F01','B',6.1,1.6,s=0.9); T('F03','D',5.4,1.55); T('F04','D',5.95,1.65); T('F08','D',6.5,1.5); T('F11','D',7.05,1.6); D('Besik','B',7.9,0,0.05,s=0.9)
C('Leke_Kan1',12.0,6.1,0.004,'Z',2.0,guc=0.9); CD('Tirnak','K',10.4,1.3,0.9,1.0); CD('Tirnak','K',13.7,1.25,0.8,0.9); CD('Yazi_Uyuma','G',12.0,1.75,2.2,0.85); CD('Leke_Akinti','B',4.6,1.6,1.1,2.1); CD('Leke_Akinti','D',8.0,1.6,1.1,2.1); CD('El_Izi','K',11.2,1.2,0.23); CD('El_Izi','K',12.75,1.3,0.23,don=20)
# ================================================================= SERVIS + CATI
O('ServisMerdiven'); Y('Sarkit',13.8,16.8,3.4+3.2,0,carp=0,elektrik=1,s=0.6); Y('Sarkit',13.8,11.75,3.4+4+3.1,0,carp=0,elektrik=1,s=0.6); Y('Mum_1',14.3,17.1,3.4,0,carp=0,yanik=1); Y('Mum_2',13.3,17.1,0,0,carp=0,yanik=1)
O('CatiMerdiven'); Y('Sarkit',21.6,14.8,5.0,0,carp=0,elektrik=1,s=0.5) if False else None; Y('Fener',20.05,15.05,1.8,0,carp=0,yanik=1)
O('CatiArasi'); H_('Hali_Cati',15.6,8.2,3.6,8); Y('Sac_Yuvasi',9.5,6.2,0,0,id='sac_yuvasi',tur='sac'); Y('Ortulu_Figur',13.6,6.4,0,bak(13.6,6.4,19,10),id='ortulu_1',tur='ortulu'); Y('Ortulu_Koltuk',17.0,5.3,0,bak(17,5.3,16,9)); Y('Ortulu_Masa',18.3,12.6,0,12); Y('Ortulu_Kanepe',12.7,11.2,0,bak(12.7,11.2,14,8)) if False else Y('Ortulu_Kanepe',14.2,12.3,0,8); Y('Sandik',20.8,8.9,0,-80,id='sandik_cati1'); Y('Sandik',16.7,3.6,0,170,id='sandik_cati2'); Y('Sandik',10.9,3.7,0,185,id='sandik_cati3'); Y('Bavullar',19.6,5.2,0,200); Y('Bavullar',12.2,3.9,0,165); Y('Kus_Kafesi',18.9,6.6,0,0); Y('Kasa_Buyuk',21.2,6.0,0,10); Y('Kasa_Buyuk',21.15,5.3,0,-6); Y('Kasa_Buyuk',21.2,5.65,0.62,20,s=0.85,carp=0); Y('Kasa_Buyuk',10.2,11.0,0,15); Y('Kasa_Buyuk',9.6,10.4,0,40); Y('Manken_2',11.6,9.9,0,bak(11.6,9.9,18,9),id='manken_cati',tur='manken'); Y('Manken_3',16.1,11.2,0,bak(16.1,11.2,19,11),id='manken_cati2',tur='manken'); Y('Sallanan_Sandalye',12.3,7.6,0,bak(12.3,7.6,20,9),id='sandalye_cati'); Y('Paravan',15.4,4.3,0,185); Y('Ayna_Buyuk',18.6,3.55,1.02,180,eg=(9,0),id='ayna_cati'); Y('Sapka_Kutulari',18.2,11.3,0,30,carp=0); Y('Bebek_Evi',20.4,3.7,0,170,s=0.9); Y('Bebek_Ayakta',13.4,8.4,0,60,id='bebek_cati',carp=0); Y('Fener',20.6,8.9,0.5,0,carp=0,yanik=1); Y('Mum_1',10.3,5.6,0,0,carp=0,yanik=1); Y('Mum_2',9.0,7.0,0,30,carp=0,yanik=1); Y('Sarkit',15.05,8.75,4.55,0,carp=0,elektrik=1,s=0.7); Y('Merdiven_Seyyar',11.55,11.55,0.02,0,eg=(-10,0),carp=0); Y('Kitap_Yigini',17.6,9.7,0,10,carp=0); Y('Civi',20.75,8.75,0.5,20,id='civi_cati',tur='civi',carp=0); Y('Pil',16.75,3.72,0.5,0,id='pil_cati',tur='pil',carp=0); Y('Besik',8.9,9.0,0,80,s=0.9); Y('Tablo_T23',14.6,2.55,0.62,180,eg=(12,0),carp=0) if False else None
C('Leke_Kan2',10.4,6.6,0,'Z',1.1,guc=0.7); C('Leke_Su2',17.2,8.0,0,'Z',2.0)
# ================================================================= ag ve kose oruntuleri
KOSE={'Antre':[],'Salon':['KB','GB'],'Kutuphane':['GD','GB'],'ZeminKoridor':['KB','GD'],'YemekOdasi':['KD','GB'],'Mutfak':['GD','KB'],'HizmetliOdasi':['KB','GD'],'Camasirlik':['KB','GB','GD'],'UstKoridor':['KD','GB'],'EbeveynOdasi':['KB'],'GiyinmeOdasi':['GB','KD'],'CocukOdasi':['KD','GB'],'BebekOdasi':['KB','GD'],'MisafirOdasi':['KB','GD'],'DikisOdasi':['KD','GB'],'NineOdasi':['KB','GD','GB'],'KazanDairesi':['KB','GD','KD'],'Depo':['KD','GB','GD'],'Mahzen':['KB','KD','GB'],'GizliOda':['KB','KD','GB','GD']}
for o_,L in KOSE.items():
    O(o_); x0,y0,x1,y1=ick(); h=ODALAR[o_]['h']
    for i,k in enumerate(L): x=x0+0.01 if k[1]=='B' else x1-0.01; y=y0+0.01 if k[0]=='G' else y1-0.01; Y('Ag_Kose_1' if i%2==0 else 'Ag_Kose_3',x,y,h-0.03,{'GB':45,'KB':-45,'GD':135,'KD':225}[k],s=0.75+0.3*R.random(),carp=0)
O('CatiArasi')
for x,z in((11,3.4),(15.05,3.5),(19.1,3.4)):
    for a in(20,110,200,290): Y('Ag_Kose_1',x,8.75,z,a+R.uniform(-15,15),s=0.8+0.5*R.random(),carp=0)
# ================================================================= BAHCE
O('Bahce'); GZ=-1.45
import numpy as np
def arazi(x,y):
    """bahce yuksekligi (Blender z)"""
    x=np.asarray(x,float); y=np.asarray(y,float); d=np.maximum(np.maximum(-x,x-22.5),np.maximum(-y,y-17.5)); d=np.maximum(d,0); h=GZ-0.05+0.10*np.sin(x*0.31+1.7)*np.cos(y*0.27)+0.05*np.sin(x*0.83+y*0.6); t=np.clip((d-26)/34,0,1); h+=t*t*(3-2*t)*(9+3.5*np.sin(x*0.071)+3*np.cos(y*0.083+1)); yol=np.exp(-((x-11.25-0.9*np.sin(np.minimum(y,0)*0.16))/1.5)**2)*(y<-1.0); h=h*(1-yol)+yol*(GZ-0.10); e=np.clip((1.2-d)/1.2,0,1); return h*(1-e)+GZ*e
KAPIY=-19.0
for i in range(17):
    x=11.25+(i-8)*3.04
    if i!=8: Y('Cit',x,KAPIY,float(arazi(x,KAPIY))-0.05,0,carp=1,golge=1)
for s_,yw in((-1,90),(1,-90)):
    for i in range(16): y=KAPIY+1.52+i*3.04; x=11.25+s_*25.9; Y('Cit',x,y,float(arazi(x,y))-0.05,yw,carp=1)
for i in range(17): x=11.25+(i-8)*3.04; Y('Cit',x,KAPIY+48.7,float(arazi(x,KAPIY+48.7))-0.05,180,carp=1)
AG=[(3.2,-9.5,3,1.0),(19.8,-10.5,3,0.95),(-6,-6,2,1.25),(29,-5,2,1.2),(-9,4,3,0.9),(31.5,6,1,1.15),(-8,14,1,1.1),(30,17,3,0.85),(5,25.5,2,1.2),(17,26,3,0.8),(-3.5,-15,1,1.0),(26.5,-14.5,1,1.05)]+[(11.25+38*math.cos(a)+R.uniform(-4,4),6+36*math.sin(a)+R.uniform(-4,4),R.choice((1,2,3,3)),R.uniform(0.8,1.25)) for a in [i*2*math.pi/26 for i in range(26)]]
for i,(x,y,t,s_) in enumerate(AG): Y(f'Agac_{t}',x,y,float(arazi(x,y)),R.uniform(0,360),s=s_,carp=2 if i<12 else 0,golge=1 if i<12 else 0)
for i in range(46):
    x,y=R.uniform(-13,36),R.uniform(-17.5,27)
    if -1.6<x<24.1 and -5.0<y<19.0 or abs(x-11.25)<2.4 and y<0: continue
    Y('Cali',x,y,float(arazi(x,y)),R.uniform(0,360),s=R.uniform(0.7,1.3),carp=0)
Y('Fener',9.95,-1.4,0.0,0,carp=0,yanik=1,id='fener_sundurma')
# ================================================================= HER OYUNDA DEGISEN YERLER
# Oyun, "hedef" esyayi bu noktalardan birine tasir (Degisim.cs). ad: Metinler.Yer anahtari. Pil ve civiler ayni kat grubunda karisir
def BU(oda_,m,n=0): return [e for e in ESYA if e['oda']==oda_ and e['m']==m][n]
def N_(hedef,ad,e,m,dx=0.0,dy=0.0,sira=0,yaw=0.0,enaz=0.02,dz=0.0,s=1.0):
    """hedef esyayi e'nin ustune koyan nokta (U_ gibi, ama esya eklemez)"""
    global oda
    oda=e['oda']; a=math.radians(e['yaw']); lo,_=sinir(m); z=ust(e,sira,enaz)-lo[2]*s+dz; NOKTA.append(dict(hedef=hedef,ad=ad,m=m,oda=oda,p=[e['p'][0]+dx*math.cos(a)-dy*math.sin(a),e['p'][1]+dx*math.sin(a)+dy*math.cos(a),zemin()+z],yaw=e['yaw']+yaw,eg=(0,0),s=[s]*3,ust=e['id'],yerel=(dx,dy),sira=sira,enaz=enaz))
def NS(hedef,ad,m,x,y,z=0.0,yaw=0.0,s=1.0): NOKTA.append(dict(hedef=hedef,ad=ad,m=m,oda=oda,p=[x,y,zemin()+z],yaw=yaw,eg=(0,0),s=[s]*3,ust='',yerel=None))
def NE(hedef,ad,id_): e=next(e for e in ESYA if e['id']==id_); NOKTA.append(dict(hedef=hedef,ad=ad,m=e['m'],oda=e['oda'],p=list(e['p']),yaw=e['yaw'],eg=e['eg'],s=e['s'],ust=e.get('ust',''),yerel=None,asil=True,esya=id_))
AB='anahtar_bodrum'; NE(AB,'bodrum_mutfak',AB)
N_(AB,'bodrum_hizmetli',BU('HizmetliOdasi','Sifonyer'),'Anahtar_Bodrum',0.12,-0.06,yaw=35); N_(AB,'bodrum_camasirlik',BU('Camasirlik','Tezgah_Duz'),'Anahtar_Bodrum',-0.02,-0.42,yaw=-20); N_(AB,'bodrum_yemek',BU('YemekOdasi','Bufe'),'Anahtar_Bodrum',-0.14,-0.10,yaw=25); N_(AB,'bodrum_salon',BU('Salon','Piyano'),'Anahtar_Bodrum',-0.46,0.10,yaw=-30)
oda='Kutuphane'; NS(AB,'bodrum_kutuphane','Anahtar_Bodrum',21.80,4.83,1.09+0.008,yaw=-70)
SG='sigorta'; NE(SG,'sigorta_depo',SG); N_(SG,'sigorta_sandik',BU('Depo','Sandik'),'Sigorta',0.20,0.0,s=1.6); N_(SG,'sigorta_mahzen',BU('Mahzen','Fici',1),'Sigorta',0.04,-0.06,sira=1,s=1.6); N_(SG,'sigorta_kazan',BU('KazanDairesi','Raf_Depo'),'Sigorta',0.12,-0.24,sira=5,s=1.6)
SY='sac_yuvasi'; oda='CatiArasi'; NE(SY,'yuva_bati',SY); NS(SY,'yuva_guney','Sac_Yuvasi',13.7,4.35,yaw=70); NS(SY,'yuva_kuzey','Sac_Yuvasi',12.4,13.6,yaw=140); NS(SY,'yuva_orta','Sac_Yuvasi',16.0,8.1,yaw=200)
# --- piller
[NE('pil_zemin','',i) for i in('pil_salon','pil_kutuphane','pil_koridor','pil_mutfak')]; [NE('pil_ust','',i) for i in('pil_ust','pil_ebeveyn','pil_cocuk','pil_dikis')]; [NE('pil_bodrum','',i) for i in('pil_kazan','pil_mahzen')]; NE('pil_cati','','pil_cati')
P_='Pil'; N_('pil_zemin','',BU('YemekOdasi','Bufe',1),P_,0.02,-0.10,yaw=50); N_('pil_zemin','',BU('Camasirlik','Tezgah_Duz'),P_,0.05,-0.22,yaw=80); N_('pil_zemin','',BU('HizmetliOdasi','Komodin_2'),P_,0.02,-0.12,yaw=-35); N_('pil_zemin','',BU('Salon','Dolap_3'),P_,0.35,-0.05,yaw=15); N_('pil_zemin','',BU('Antre','Konsol_1'),P_,0.22,0.03,yaw=-60); N_('pil_zemin','',BU('Mutfak','Tezgah_Duz',0),P_,0.05,-0.35,yaw=30)
N_('pil_ust','',BU('EbeveynOdasi','Konsol_2'),P_,0.28,-0.05,yaw=20); N_('pil_ust','',BU('MisafirOdasi','Sifonyer'),P_,-0.25,-0.05,yaw=-15); N_('pil_ust','',BU('MisafirOdasi','Komodin_2'),P_,0.20,-0.10,yaw=60); N_('pil_ust','',BU('NineOdasi','Dolap_4'),P_,-0.20,-0.04,yaw=40); N_('pil_ust','',BU('UstKoridor','Konsol_2'),P_,0.28,-0.05,yaw=-25); N_('pil_ust','',BU('GiyinmeOdasi','Puf_1'),P_,0.03,0.02,yaw=70); N_('pil_ust','',BU('CocukOdasi','Masa_1'),P_,-0.19,-0.16,yaw=10)
N_('pil_bodrum','',BU('Depo','Kasa_Buyuk',2),P_,0.05,0.04,yaw=35); N_('pil_bodrum','',BU('Depo','Fici',2),P_,0.06,0.05,sira=1,yaw=-50); N_('pil_bodrum','',BU('KazanDairesi','Fici'),P_,-0.05,0.04,sira=1,yaw=20)
N_('pil_cati','',BU('CatiArasi','Kasa_Buyuk',3),P_,0.04,-0.05,yaw=60); N_('pil_cati','',BU('CatiArasi','Sandik',2),P_,0.15,0.0,yaw=-20); N_('pil_cati','',BU('CatiArasi','Kasa_Buyuk',2),P_,-0.08,-0.05,yaw=25)
# --- demir civiler
CV='Civi'; [NE('civi_zemin','',i) for i in('civi_kutuphane','civi_hizmetli')]; NE('civi_ust','','civi_banyo'); NE('civi_bodrum','','civi_depo'); NE('civi_cati','','civi_cati')
N_('civi_zemin','',BU('Mutfak','Tezgah_Duz',0),CV,0.42,-0.42,yaw=40); N_('civi_zemin','',BU('Antre','Bavullar'),CV,-0.05,0.02,yaw=-30); N_('civi_zemin','',BU('Camasirlik','Tezgah_Duz'),CV,-0.05,-0.12,yaw=75); N_('civi_zemin','',BU('Salon','Dolap_3'),CV,-0.42,-0.05,yaw=-10); N_('civi_zemin','',BU('YemekOdasi','Bufe'),CV,0.56,-0.02,yaw=15)
N_('civi_ust','',BU('DikisOdasi','Masa_Calisma'),CV,-0.36,-0.23,yaw=20); N_('civi_ust','',BU('MisafirOdasi','Masa_1'),CV,0.12,-0.14,yaw=-40); N_('civi_ust','',BU('CocukOdasi','Sandik'),CV,-0.15,0.0,yaw=12); N_('civi_ust','',BU('EbeveynOdasi','Sifonyer'),CV,-0.25,-0.05,yaw=30)
N_('civi_bodrum','',BU('KazanDairesi','Kasa_Buyuk',1),CV,0.03,-0.02,yaw=-20); N_('civi_bodrum','',BU('Mahzen','Fici',0),CV,0.02,0.03,sira=1,yaw=65)
N_('civi_cati','',BU('CatiArasi','Kasa_Buyuk',4),CV,-0.03,0.05,yaw=-45); N_('civi_cati','',BU('CatiArasi','Sandik',1),CV,-0.20,0.0,yaw=5)
# ================================================================= CIKTI
def kuat(yaw,eg):
    """Blender (yaw z, sonra yerel x egimi, yerel y egimi) -> Unity kuaterniyonu (x,y,z,w)"""
    def q(a,ax): h=math.radians(a)/2; return (math.cos(h),*(math.sin(h)*c for c in ax))
    def m(a,b): w1,x1,y1,z1=a; w2,x2,y2,z2=b; return (w1*w2-x1*x2-y1*y2-z1*z2,w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2)
    w,x,y,z=m(m(q(yaw,(0,0,1)),q(eg[0],(1,0,0))),q(eg[1],(0,1,0))); return [round(-x,5),round(-z,5),round(-y,5),round(w,5)]
def bas_nokta(e,p): 
    """esyanin yerel noktasi -> dunya (Blender)"""
    a=math.radians(e['yaw']); x,y,z=(p[i]*e['s'][i] for i in range(3)); return (e['p'][0]+x*math.cos(a)-y*math.sin(a),e['p'][1]+x*math.sin(a)+y*math.cos(a),e['p'][2]+z)
r4=lambda v:round(float(v),4)
def yaz():
    Q=[]
    for e in ESYA:
        a,b=sinir(e['m']); c=[(a[i]+b[i])/2 for i in range(3)]; bo=[b[i]-a[i] for i in range(3)]
        Q.append(dict(id=e['id'],model=e['m'],klasor=e['k'],oda=e['oda'],x=r4(e['p'][0]),y=r4(e['p'][2]),z=r4(e['p'][1]),qx=(q:=kuat(e['yaw'],e['eg']))[0],qy=q[1],qz=q[2],qw=q[3],sx=r4(e['s'][0]),sy=r4(e['s'][2]),sz=r4(e['s'][1]),carp=e['carp'],tur=e.get('tur',''),yanik=e.get('yanik',0),elektrik=e.get('elektrik',0),sakla=e.get('sakla',0),gizli=e.get('gizli',0),golge=e.get('golge',1),mx=r4(c[0]),my=r4(c[2]),mz=r4(c[1]),bx=r4(bo[0]),by=r4(bo[2]),bz=r4(bo[1])))
    mb={m:dict(alev=[[p[0],p[2],p[1]] for p in v['alev']],ampul=[[p[0],p[2],p[1]] for p in v['ampul']]) for m,v in E_.items() if v['alev'] or v['ampul']}
    for m in M_:
        if m.startswith(('Lamba','Sarkit','Aplik','Avize_ABO')): a,b=sinir(m); h=b[2]-a[2]; mb[m]=dict(alev=[],ampul=[[0,round(a[2]+h*(0.10 if m=='Sarkit' else 0.96 if m=='Lamba_Ayakli' else 0.615 if m=='Lamba_Masa' else 0.74),3),0 if m!='Lamba_Ayakli' else 0.0]])
    OD=[]
    for ad,o in list(ODALAR.items())+list(OZEL.items()): r=ic(o) if ad in ODALAR else o['rect']; OD.append(dict(ad=ad,isim=o['ad'],x0=r[0],z0=r[1],x1=r[2],z1=r[3],y0=o['z'],y1=o['z']+o['h'],stil=o.get('stil','cati')))
    yo=dict(K=(0,0,1),G=(0,0,-1),B=(-1,0,0),D=(1,0,0),Z=(0,-1,0),T=(0,1,0))
    NK=[dict(hedef=n['hedef'],ad=n['ad'],esya=n.get('esya',''),oda=n['oda'],x=r4(n['p'][0]),y=r4(n['p'][2]),z=r4(n['p'][1]),qx=(q:=kuat(n['yaw'],n['eg']))[0],qy=q[1],qz=q[2],qw=q[3]) for n in NOKTA]
    J=dict(odalar=OD,esyalar=Q,noktalar=NK,modeller=[dict(ad=k,alev=[c for p in v['alev'] for c in p],ampul=[c for p in v['ampul'] for c in p]) for k,v in mb.items()],isiklar=[dict(tur=i['tur'],id=i.get('id',''),oda=i['oda'],x=r4(i['x']),y=r4(i['z']),z=r4(i['y']),guc=i['guc']) for i in ISIK],cikartmalar=[dict(ad=c['ad'],oda=c['oda'],x=r4(c['x']),y=r4(c['z']),z=r4(c['y']),nx=yo[c['yon']][0],ny=yo[c['yon']][1],nz=yo[c['yon']][2],en=c['en'],boy=c['boy'],don=c['don'],guc=c['guc']) for c in CIK],halilar=[dict(ad=h['ad'],oda=h['oda'],x=r4(h['x']),y=r4(h['z']),z=r4(h['y']),en=r4(h['en']),boy=r4(h['boy']),don=-h['yaw']) for h in HALI])
    os.makedirs(A_+'/Veri',exist_ok=True); json.dump(J,open(A_+'/Veri/yerlesim.json','w'),ensure_ascii=False,separators=(',',':')); print(len(Q),'esya',len(CIK),'cikartma',len(HALI),'hali',len({q['model'] for q in Q}),'farkli model',len(NK),'degisen nokta')
if __name__=='__main__': yaz()
