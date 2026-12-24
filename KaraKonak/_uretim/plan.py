# -*- coding: utf-8 -*-
"""KARA KONAK - evin plani. Koordinatlar metre: x=dogu, y=kuzey, z=yukari (Blender duzeni).
Unity karsiligi: (x, z, y). Buradaki her sey hem Blender modelini hem Unity sahnesini besler."""

T_DIS, T_IC = 0.40, 0.20          # dis / ic duvar kalinligi
KAT = {'bodrum': -3.4, 'zemin': 0.0, 'ust': 4.0, 'cati': 7.6}
EV = (0.0, 0.0, 22.5, 17.5)       # dis duvar eksenleri

# ---------------------------------------------------------------- ODALAR
# rect: duvar eksenleri (x0,y0,x1,y1) | z: zemin | h: tavan yuksekligi | stil: malzeme takimi
ODALAR = {
 'Antre':        dict(ad='Antre',            rect=(7.5,0,15,9),       z=0.0,  h=7.3, stil='antre'),
 'Salon':        dict(ad='Salon',            rect=(0,0,7.5,9),        z=0.0,  h=3.6, stil='salon'),
 'Kutuphane':    dict(ad='Kütüphane',        rect=(15,0,22.5,9),      z=0.0,  h=3.6, stil='kutuphane'),
 'ZeminKoridor': dict(ad='Alt Koridor',      rect=(0,9,22.5,11.2),    z=0.0,  h=3.4, stil='koridor'),
 'YemekOdasi':   dict(ad='Yemek Odası',      rect=(0,11.2,7,17.5),    z=0.0,  h=3.5, stil='yemek'),
 'Mutfak':       dict(ad='Mutfak',           rect=(7,11.2,13,17.5),   z=0.0,  h=3.3, stil='mutfak'),
 'HizmetliOdasi':dict(ad='Hizmetli Odası',   rect=(14.6,11.2,18.8,17.5), z=0.0, h=3.2, stil='hizmetli'),
 'Camasirlik':   dict(ad='Çamaşırlık',       rect=(18.8,11.2,22.5,17.5), z=0.0, h=3.2, stil='camasirlik'),
 'UstKoridor':   dict(ad='Üst Koridor',      rect=(0,9,22.5,11.2),    z=4.0,  h=3.3, stil='koridor2'),
 'EbeveynOdasi': dict(ad='Ebeveyn Odası',    rect=(0,3,7.5,9),        z=4.0,  h=3.3, stil='ebeveyn'),
 'GiyinmeOdasi': dict(ad='Giyinme Odası',    rect=(0,0,7.5,3),        z=4.0,  h=3.3, stil='giyinme'),
 'CocukOdasi':   dict(ad='Çocuk Odası',      rect=(15,3,22.5,9),      z=4.0,  h=3.3, stil='cocuk'),
 'BebekOdasi':   dict(ad='Bebek Odası',      rect=(15,0,22.5,3),      z=4.0,  h=3.3, stil='bebek'),
 'Banyo':        dict(ad='Banyo',            rect=(0,11.2,4.4,17.5),  z=4.0,  h=3.2, stil='banyo'),
 'MisafirOdasi': dict(ad='Misafir Odası',    rect=(4.4,11.2,9,17.5),  z=4.0,  h=3.3, stil='misafir'),
 'DikisOdasi':   dict(ad='Dikiş Odası',      rect=(9,11.2,13,17.5),   z=4.0,  h=3.3, stil='dikis'),
 'NineOdasi':    dict(ad='Ninenin Odası',    rect=(14.6,11.2,19.8,17.5), z=4.0, h=3.3, stil='nine'),
 'KazanDairesi': dict(ad='Kazan Dairesi',    rect=(6,11.2,13,17.5),   z=-3.4, h=2.8, stil='bodrum'),
 'Depo':         dict(ad='Depo',             rect=(14.6,11.2,22.5,17.5), z=-3.4, h=2.8, stil='bodrum'),
 'Mahzen':       dict(ad='Mahzen',           rect=(6,9,22.5,11.2),    z=-3.4, h=2.6, stil='mahzen'),
 'GizliOda':     dict(ad='Gizli Oda',        rect=(9,3.5,15,9),       z=-3.4, h=2.8, stil='gizli'),
}
# Ozel geometriler (merdiven bosluklari ve cati) ayrica modellenir
OZEL = {
 'ServisMerdiven': dict(ad='Servis Merdiveni', rect=(13,11.2,14.6,17.5), z=-3.4, h=10.7),
 'CatiMerdiven':   dict(ad='Çatı Merdiveni',   rect=(19.8,11.2,22.5,15.4), z=4.0, h=6.0),
 'CatiArasi':      dict(ad='Çatı Arası',       rect=(8,1.5,22.5,16.0), z=7.6, h=5.0),
}
MAHYA_Y, MAHYA_H, CATI_EGIM = 8.75, 5.0, 0.457   # cati mahyasi (y), yuksekligi ve egimi

# ---------------------------------------------------------------- ACIKLIKLAR
# d: duvar ('x' => x=sabit duvar, 'y' => y=sabit duvar) | k: duvar ekseni | m: acikligin ortasi
# g: genislik | a: alt | u: ust (zemine gore) | tur: kapi / cift / pencere / kemer / bosluk
def K(ad,d,k,m,kat,g=0.95,u=2.15,tur='kapi',**x):
    return dict(ad=ad,d=d,k=k,m=m,z=KAT[kat],g=g,a=0.0,u=u,tur=tur,**x)
def P(ad,d,k,m,kat,g=1.15,a=0.6,u=2.85,**x):
    return dict(ad=ad,d=d,k=k,m=m,z=KAT[kat],g=g,a=a,u=u,tur='pencere',**x)

KAPILAR = [
 K('DisKapi','y',0,11.25,'zemin',g=1.7,u=2.6,tur='cift',stil='dis',kilit='dis'),
 K('Antre_Salon','x',7.5,2.6,'zemin',g=1.6,u=2.4,tur='cift',stil='koyu',ac='-x'),
 K('Antre_Kutuphane','x',15,2.6,'zemin',g=1.6,u=2.4,tur='cift',stil='koyu',ac='+x'),
 K('Salon_Koridor','y',9,5.8,'zemin',stil='koyu',ac='-y'),
 K('Kutuphane_Koridor','y',9,17.4,'zemin',stil='koyu',ac='-y'),
 K('Koridor_Yemek','y',11.2,3.5,'zemin',stil='koyu',ac='+y'),
 K('Yemek_Mutfak','x',7,15.2,'zemin',stil='koyu',ac='-x'),
 K('Koridor_Mutfak','y',11.2,10.0,'zemin',stil='koyu',ac='+y'),
 K('Mutfak_Servis','x',13,16.78,'zemin',g=0.85,u=2.05,stil='sade',ac='-x'),
 K('Koridor_Bodrum','y',11.2,13.8,'zemin',g=0.9,u=2.1,stil='tahta',ac='-y',kilit='bodrum'),
 K('Koridor_Hizmetli','y',11.2,16.7,'zemin',g=0.9,stil='sade',ac='+y'),
 K('Koridor_Camasirlik','y',11.2,20.6,'zemin',g=0.9,stil='sade',ac='+y'),
 K('ArkaKapi','y',17.5,12.05,'zemin',g=0.95,u=2.1,stil='tahta',kilit='civili'),
 K('Servis_UstKoridor','y',11.2,13.8,'ust',g=0.9,u=2.1,stil='sade',ac='-y'),
 K('UstKoridor_Ebeveyn','y',9,5.8,'ust',stil='koyu',ac='-y'),
 K('Ebeveyn_Giyinme','x_y',3,5.6,'ust',stil='koyu',ac='-y'),
 K('UstKoridor_Cocuk','y',9,17.2,'ust',stil='beyaz',ac='-y'),
 K('Cocuk_Bebek','x_y',3,19.6,'ust',g=0.85,u=2.0,stil='beyaz',ac='-y'),
 K('UstKoridor_Banyo','y',11.2,2.4,'ust',stil='beyaz',ac='+y'),
 K('UstKoridor_Misafir','y',11.2,6.7,'ust',stil='koyu',ac='+y'),
 K('Banyo_Misafir','x',4.4,15.8,'ust',g=0.85,stil='beyaz',ac='+x'),
 K('UstKoridor_Dikis','y',11.2,11.0,'ust',stil='koyu',ac='+y'),
 K('UstKoridor_Nine','y',11.2,17.2,'ust',stil='koyu',ac='+y',kilit='nine'),
 K('UstKoridor_Cati','y',11.2,20.45,'ust',g=0.85,u=2.0,stil='tahta',ac='-y',kilit='cati'),
 K('Servis_Kazan','x',13,16.8,'bodrum',g=0.85,u=2.0,stil='tahta',ac='-x'),
 K('Servis_Depo','x',14.6,16.8,'bodrum',g=0.85,u=2.0,stil='tahta',ac='+x'),
 K('Kazan_Mahzen','y',11.2,8.0,'bodrum',g=0.95,u=2.0,stil='tahta',ac='+y'),
 K('Depo_Mahzen','y',11.2,19.2,'bodrum',g=0.95,u=2.0,stil='tahta',ac='+y'),
 K('Mahzen_Gizli','y',9,12.0,'bodrum',g=0.95,u=1.95,stil='gizli',ac='-y',kilit='gizli'),
]
for k in KAPILAR:
    if k['d']=='x_y': k['d']='y'

KEMERLER = [
 dict(ad='Antre_Kemer',d='y',k=9,m=12.8,z=0.0,g=2.8,a=0.0,u=2.6,tur='kemer'),
 # ust koridorun antreye bakan acik tarafi (tirabzanli)
 dict(ad='Galeri',d='y',k=9,m=11.25,z=4.0,g=7.3,a=0.0,u=2.85,tur='bosluk'),
]
PENCERELER = [
 P('Salon_B1','x',0,1.95,'zemin'), P('Salon_B2','x',0,7.05,'zemin'),
 P('Salon_G1','y',0,2.3,'zemin'), P('Salon_G2','y',0,5.2,'zemin'),
 P('Kut_G1','y',0,17.4,'zemin'), P('Kut_G2','y',0,20.2,'zemin'), P('Kut_D1','x',22.5,1.9,'zemin'),
 P('Antre_G1','y',0,8.95,'zemin',g=0.8,a=0.5,u=2.6), P('Antre_G2','y',0,13.55,'zemin',g=0.8,a=0.5,u=2.6),
 P('Antre_U1','y',0,9.1,'ust',g=1.1,a=0.35,u=2.75), P('Antre_U2','y',0,11.25,'ust',g=1.3,a=0.35,u=2.75), P('Antre_U3','y',0,13.4,'ust',g=1.1,a=0.35,u=2.75),
 P('Kor_B','x',0,10.1,'zemin',g=1.0,a=0.7,u=2.7), P('Kor_D','x',22.5,10.1,'zemin',g=1.0,a=0.7,u=2.7),
 P('Yem_B1','x',0,13.1,'zemin'), P('Yem_B2','x',0,15.7,'zemin'), P('Yem_K1','y',17.5,2.1,'zemin'), P('Yem_K2','y',17.5,4.9,'zemin'),
 P('Mut_K1','y',17.5,8.5,'zemin',g=1.0,a=1.15,u=2.5), P('Mut_K2','y',17.5,10.1,'zemin',g=1.0,a=1.15,u=2.5),
 P('Hiz_K','y',17.5,16.7,'zemin',g=0.95,a=0.9,u=2.4),
 P('Cam_K','y',17.5,20.7,'zemin',g=0.9,a=1.5,u=2.4),
 P('UKor_B','x',0,10.1,'ust',g=1.0,a=0.6,u=2.6), P('UKor_D','x',22.5,10.1,'ust',g=1.0,a=0.6,u=2.6),
 P('Ebe_B1','x',0,4.3,'ust',g=1.05,a=0.65,u=2.6), P('Ebe_B2','x',0,7.7,'ust',g=1.05,a=0.65,u=2.6),
 P('Giy_G','y',0,2.4,'ust',g=1.05,a=0.65,u=2.6),
 P('Coc_D1','x',22.5,4.5,'ust',g=1.05,a=0.65,u=2.6), P('Coc_D2','x',22.5,7.5,'ust',g=1.05,a=0.65,u=2.6),
 P('Beb_G','y',0,17.6,'ust',g=0.9,a=0.8,u=2.4),
 P('Ban_B','x',0,14.2,'ust',g=0.9,a=1.2,u=2.5),
 P('Mis_K','y',17.5,6.7,'ust',g=1.1,a=0.65,u=2.6),
 P('Dik_K','y',17.5,11.0,'ust',g=1.6,a=0.65,u=2.6),
 P('Nin_K1','y',17.5,16.0,'ust',g=1.05,a=0.65,u=2.6), P('Nin_K2','y',17.5,18.3,'ust',g=1.05,a=0.65,u=2.6),
 P('Kaz_K','y',17.5,9.4,'bodrum',g=0.8,a=2.05,u=2.55,tip='mazgal'),
 P('Dep_K','y',17.5,18.6,'bodrum',g=0.8,a=2.05,u=2.55,tip='mazgal'),
]
ACIKLIKLAR = KAPILAR + KEMERLER + PENCERELER
# yalniz ic duvar yuzeyini delen nisler (gomme kasa)
NISLER = [dict(ad='Kasa_Nis',d='y',k=0,m=18.8,z=0.0,g=0.43,a=1.435,u=1.865,tur='nis')]

# ---------------------------------------------------------------- MERDIVENLER
# yon: cikis yonu | bas: ilk basamagin on kenari | en: (sol,sag) kenarlar | r: basamak yuk. | t: basamak eni | n: basamak sayisi
MERDIVEN = {
 'Ana1':   dict(yon='+y', bas=4.68, en=(7.6,9.3),  z0=0.0,   r=4.0/23, t=0.28, n=10),
 'Ana2':   dict(yon='+x', bas=9.3,  en=(7.2,8.9),  z0=10*4.0/23, r=4.0/23, t=0.28, n=13),
 'Servis': dict(yon='-y', bas=16.3, en=(13.1,14.5), z0=0.0,  r=4.0/23, t=0.20, n=23),
 'Bodrum': dict(yon='-y', bas=16.32, en=(13.1,14.5), z0=-3.4, r=3.4/19, t=0.24, n=19),
 'Cati1':  dict(yon='+y', bas=12.1, en=(19.9,20.95), z0=4.0, r=0.2, t=0.25, n=9),
 'Cati2':  dict(yon='-y', bas=14.1, en=(21.1,22.3), z0=5.8, r=0.2, t=0.25, n=9),
}
SAHANLIK = {  # dikdortgen, ust kot
 'AnaSahanlik': ((7.6,7.2,9.3,8.9), 10*4.0/23),
 'AnaUst':      ((12.66,7.2,14.9,8.9), 4.0),
 'ServisAlt':   ((13.1,16.3,14.5,17.3), 0.0),
 'ServisUst':   ((13.1,11.3,14.5,11.9), 4.0),
 'BodrumUst':   ((13.1,11.3,14.5,12.0), 0.0),
 'BodrumAlt':   ((13.1,16.32,14.5,17.3), -3.4),
 'CatiAra':     ((19.9,14.1,22.3,15.2), 5.8),
 'CatiUst':     ((19.9,11.3,22.3,12.1), 7.6),
}

def ic(oda):
    """Odanin ic yuzey dikdortgeni"""
    x0,y0,x1,y1=oda['rect']; e=EV
    f=lambda v,dis: T_DIS/2 if dis else T_IC/2
    return (x0+f(x0,abs(x0-e[0])<1e-6), y0+f(y0,abs(y0-e[1])<1e-6), x1-f(x1,abs(x1-e[2])<1e-6), y1-f(y1,abs(y1-e[3])<1e-6))

def kenar_acikliklari(oda, kenar):
    """kenar: G(guney) K(kuzey) B(bati) D(dogu). Donen: (u0,u1,v0,v1,aciklik) - u: ic yuzey boyunca, v: oda zeminine gore"""
    x0,y0,x1,y1=oda['rect']; ix0,iy0,ix1,iy1=ic(oda); out=[]
    d,k,lo,hi=dict(G=('y',y0,ix0,ix1),K=('y',y1,ix0,ix1),B=('x',x0,iy0,iy1),D=('x',x1,iy0,iy1))[kenar]
    for a in ACIKLIKLAR+NISLER:
        if a['d']!=d or abs(a['k']-k)>1e-6: continue
        if not (lo<a['m']<hi): continue
        v0=a['z']+a['a']-oda['z']; v1=a['z']+a['u']-oda['z']
        if v1<=0.01 or v0>=oda['h']-0.01: continue
        u0=max(a['m']-a['g']/2,lo)-lo; u1=min(a['m']+a['g']/2,hi)-lo
        out.append((u0,u1,max(v0,0),min(v1,oda['h']),a))
    return sorted(out,key=lambda o:o[0])

if __name__=='__main__':
    for n,o in ODALAR.items():
        r=ic(o); print(f"{n:14s} {r[2]-r[0]:.2f} x {r[3]-r[1]:.2f} m  h={o['h']}  ", {k:[a[4]['ad'] for a in kenar_acikliklari(o,k)] for k in 'GKBD'})
    # her kapi iki odaya acilmali
    say={}
    for n,o in {**ODALAR,**OZEL}.items():
        for k in 'GKBD':
            for a in kenar_acikliklari(o,k): say.setdefault(a[4]['ad'],[]).append(n)
    for a in ACIKLIKLAR: 
        s=say.get(a['ad'],[]); 
        if (a['tur'] in('kapi','cift') and len(s)!=2 and a['ad'] not in('DisKapi','ArkaKapi')) or not s: print('DIKKAT',a['ad'],s)
