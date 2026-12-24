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
m('Siyah',None,ton='#050505',p=(0.1,0.1)); m('Ampul',None,ton='#fff1d6',tur='isik',isik='#ffc27a',guc=1.0,p=(0.8,0.8)); m('Kor',None,ton='#2a0d05',tur='isik',isik='#ff4a10',guc=0.6,p=(0.2,0.2)); m('Fildisi',None,ton='#cfc4a4',p=(0.62,0.62)); m('Mum',"Esya/Balmumu"); m('Kitap_1',None,ton='#3a1512',p=(0.35,0.35))
if __name__=='__main__': json.dump(O,open(U+'/malzemeler.json','w'),indent=0,ensure_ascii=False); print(len(O),'malzeme')
