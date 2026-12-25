# -*- coding: utf-8 -*-
"""Malzeme listesi: Blender onizlemesi ve Unity ayni tabloyu (malzemeler.json) okur.
doku: Assets/Dokular altindaki ad (_R renk, _N normal, _M maske). ton: renk carpani (sRGB). p: puruzsuzluk [en az, en cok]. tur: opak | kesme | saydam | cam | isik | kumas"""
import json,os,glob
U=os.path.dirname(os.path.abspath(__file__)); DOKU=os.path.dirname(U)+'/Assets/Dokular'
O={}
def m(ad,doku=None,ton='#ffffff',n=1.0,p=(0,1),tur='opak',**k): O[ad]=dict(doku=doku,ton=ton,n=n,p=list(p),tur=tur,**k)
for f in sorted(glob.glob(DOKU+'/Yuzey/*_R.*')+glob.glob(DOKU+'/Bahce/*_R.*')): a=os.path.basename(f).rsplit('_R',1)[0]; m(a,os.path.relpath(f,DOKU).rsplit('_R',1)[0])
for f in sorted(glob.glob(DOKU+'/Metal/*_R.*')): a=os.path.basename(f).rsplit('_R',1)[0]; m(a,'Metal/'+a)
for f in sorted(glob.glob(DOKU+'/Kumas/*_R.*')): a=os.path.basename(f).rsplit('_R',1)[0]; m(a,'Kumas/'+a,tur='opak',iki=a in('Kadife_Kirmizi','Kadife_Yesil','Keten','Cuval','Yun_Siyah'))
for f in sorted(glob.glob(DOKU+'/Esya/*_M.png')): a=os.path.basename(f).rsplit('_M',1)[0]; m(a,'Esya/'+a)
for f in sorted(glob.glob(DOKU+'/Hali/*_R.*')): a=os.path.basename(f).rsplit('_R',1)[0]; m(a,'Hali/'+a,p=(0.04,0.04))
for f in sorted(glob.glob(DOKU+'/Tablo/*.jpg')): a=os.path.basename(f)[:-4]; m(a,'Tablo/'+a,p=(0.42,0.42) if a[0]=='T' else (0.55,0.55))
m('Alci','Yuzey/T_Siva',ton='#f4efe4'); m('Porselen_Koyu','Esya/Porselen',ton='#2c3b33'); m('Tugla_Is','Yuzey/D_Tugla',ton='#4a4440',p=(0,0.6)); m('D_Dis','Yuzey/Z_TahtaKaba',ton='#6b6760'); m('Cini_Serit','Esya/Cini_Serit',p=(0.72,0.72)); m('Cini_Pano','Esya/Cini_Pano',p=(0.72,0.72)); m('Cini_Kare','Esya/Cini_Kare',p=(0.72,0.72))
m('Cam_Pencere',None,ton='#9fb0ad',tur='cam',alfa=0.10,p=(0.9,0.9)); m('Cam',None,ton='#c8d4d0',tur='cam',alfa=0.12,p=(0.96,0.96)); m('Cam_Koyu',None,ton='#1c2a18',tur='cam',alfa=0.72,p=(0.93,0.93)); m('Cam_Kahve',None,ton='#3a1d0b',tur='cam',alfa=0.75,p=(0.93,0.93)); m('Ayna',None,ton='#d8d8d4',tur='opak',metal=1.0,p=(0.97,0.97))
m('Siyah',None,ton='#050505',p=(0.1,0.1)); m('Ampul',None,ton='#fff1d6',tur='isik',isik='#ffc27a',guc=1.0,p=(0.8,0.8)); m('Kor',None,ton='#2a0d05',tur='isik',isik='#ff4a10',guc=0.6,p=(0.2,0.2)); m('Fildisi',None,ton='#cfc4a4',p=(0.62,0.62)); m('Mum',"Esya/Balmumu"); 
m('Kristal',None,ton='#e4ebe6',tur='cam',alfa=0.30,p=(0.98,0.98)); m('Cam_Buzlu',None,ton='#d9cfb4',tur='cam',alfa=0.78,p=(0.45,0.45)); m('Cam_Cerceve',None,ton='#aeb8b4',tur='cam',alfa=0.05,p=(0.93,0.93)); m('Plak',None,ton='#070707',p=(0.78,0.78)); m('Etiket_Plak',None,ton='#5a1512',p=(0.4,0.4)); m('Bakalit',None,ton='#0b0a0a',p=(0.84,0.84)); m('Kordon','Kumas/Keten',ton='#9a7430',p=(0.1,0.35)); m('Kitaplar','Esya/Kitaplar'); m('Kadran','Esya/Kadran',p=(0.45,0.45)); m('Etiketler','Esya/Etiketler',p=(0.2,0.2)); m('Ayna_Kirli',None,ton='#a9aaa4',metal=1.0,p=(0.93,0.93))
for k in('Not_Mektup','Not_El','Not_Daktilo','Not_Gazete'): m(k,'Esya/'+k,p=(0.15,0.15),iki=True)
for f in sorted(glob.glob(DOKU+'/Cikartma/Ag_*_R.png')): a=os.path.basename(f)[:-6]; m(a,'Cikartma/'+a,tur='saydam',p=(0.1,0.1),iki=True)
m('Tebesir','Cikartma/Tebesir',tur='saydam',p=(0.05,0.05)); m('EmayeKirmizi','Metal/Emaye',ton='#7a1a16'); m('Emaye_Gri','Metal/Emaye',ton='#6a6e68'); m('Ficitahta','Yuzey/A_Kaba',ton='#a08872'); m('Karton','Esya/Kagit',ton='#7d6243'); m('Uyari',None,ton='#a8801c',p=(0.4,0.4)); m('Dunya','Esya/Dunya',p=(0.6,0.6)); m('Cini_Vazo','Esya/Cini_Kare',p=(0.8,0.8)); m('Kuru_Ot',None,ton='#4a3a1e',p=(0.15,0.15),iki=True); m('Kuru_Gul',None,ton='#3a1512',p=(0.15,0.15),iki=True); m('Sarap',None,ton='#260407',tur='cam',alfa=0.9,p=(0.95,0.95)); m('Odun','Bahce/B_Kabuk',ton='#3a332e'); 
for k in('Hayalet_Deri','Hayalet_Goz','Hayalet_Elbise'): m(k,'Karakter/'+k,iki=k=='Hayalet_Elbise')
m('Hayalet_Etek','Karakter/Hayalet_Etek',tur='kesme',iki=True); m('Sac_Kart','Karakter/Sac_Kart',tur='kesme',iki=True); m('Hayalet_Kusak','Karakter/Hayalet_Elbise',ton='#4a3030'); m('Dis','Esya/Kagit',ton='#6e5f3c',p=(0.5,0.75)); m('Tirnak',None,ton='#17120e',p=(0.6,0.6))
for k in('Nine_Deri','Nine_Goz','Porselen_Bebek','Bebek_Goz','Bebek_Sac','Bebek_SacKoyu'): m(k,'Karakter/'+k)
m('Battaniye','Kumas/Battaniye'); m('Yun_Sal','Kumas/Keten',ton='#4a423a'); m('Su_Siyah',None,ton='#050806',tur='cam',alfa=0.93,p=(0.97,0.97)); m('Su',None,ton='#33403a',tur='cam',alfa=0.45,p=(0.97,0.97)); m('Komur','Yuzey/D_Tas',ton='#191919',p=(0.15,0.5)); m('Alev',None,ton='#000000',tur='isik',isik='#ff9a3c',guc=1.0,p=(0,0)); m('Kirmizi_Ip',None,ton='#6a0a0c',p=(0.2,0.2)); m('Sac',None,ton='#0d0b0a',p=(0.5,0.5),iki=True)
for a in('Kadife_Kirmizi','Kadife_Yesil','Keten'): O[a]['iki']=True
for k in list(O):
    if O[k]['tur']=='cam': O[k]['iki']=True
for a,d in json.load(open(U+'/mobilya.json')).items():
    for k,v in d['mal'].items(): O[k]=dict(v,iki=True) if a.startswith(('Lamba','Sarkit','Aplik','Avize')) else v
def unity():
    """Unity'nin okudugu duz liste (Assets/Veri/malzemeler.json)"""
    L=[dict(ad=a,doku=v.get('doku') or '',ton=v.get('ton','#ffffff'),n=v.get('n',1.0),pmin=v['p'][0],pmax=v['p'][1],tur=v.get('tur','opak'),iki=int(bool(v.get('iki'))),metal=v.get('metal',0.0),alfa=v.get('alfa',1.0),isik=v.get('isik',''),guc=v.get('guc',0.0)) for a,v in O.items()]; json.dump(dict(malzemeler=L),open(os.path.dirname(U)+'/Assets/Veri/malzemeler.json','w'),ensure_ascii=False,separators=(',',':'))
if __name__=='__main__': json.dump(O,open(U+'/malzemeler.json','w'),indent=0,ensure_ascii=False); unity(); print(len(O),'malzeme')
