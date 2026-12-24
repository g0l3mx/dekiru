# -*- coding: utf-8 -*-
"""Dosenmis evi Blender'da kurar ve kamera listesinden goruntuler (Unity'deki isiklandirmaya benzer). python sahne_onizle.py ev.pkl cikti_klasoru JSON"""
import sys,json,pickle
from onizle import *
import yerlesim as Y
from mathutils import Matrix,Quaternion
A=os.path.dirname(U)+'/Assets/Modeller/'
def kur(odalar=None,ekstra=True):
    temizle(); parca,CARP,L,N=pickle.load(open(sys.argv[1],'rb')); tut=lambda a:odalar is None or any(a.startswith(o) for o in odalar) or a=='Camlar'
    for a,o in parca.items():
        if o.V and tut(a): nesne(a,o)
    for (a,o,h),l in zip(N,L): 
        ob=nesne(a,o); ob.location=h; ob.rotation_euler=(0,0,-math.radians(l['aci'])*(ACIK.get(l['ad'],0)))
    import ev_yaz
    for i,h in enumerate(Y.HALI):
        if tut(h['oda']): ob=nesne(f'Hali_{i}',ev_yaz.hali(h['ad'],h['en'],h['boy'],i)); ob.location=(h['x'],h['y'],h['z']); ob.rotation_euler=(0,0,math.radians(h['yaw']))
    if odalar is None or 'Bahce' in odalar: nesne('Arazi',ev_yaz.arazi()); nesne('Yol',ev_yaz.yol(-4.6))
    K={}; bul=[]
    for e in Y.ESYA:
        if not tut(e['oda']) or e.get('gizli'): continue
        m=e['m']
        if m not in K:
            n0=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=A+Y.klasor(m)+'/'+m+'.fbx',use_anim=False); yn=[o for o in bpy.data.objects if o not in n0]; bpy.context.view_layer.update(); K[m]=[(o.data,o.matrix_world.copy()) for o in yn if o.type=='MESH']
            for o in yn: bpy.data.objects.remove(o)
        R=Matrix.Translation(e['p'])@Matrix.Rotation(math.radians(e['yaw']),4,'Z')@Matrix.Rotation(math.radians(e['eg'][0]),4,'X')@Matrix.Rotation(math.radians(e['eg'][1]),4,'Y')@Matrix.Diagonal((*e['s'],1))@Matrix.Rotation(math.pi,4,'Z')
        for me,mw in K[m]: o=bpy.data.objects.new(e['id'],me); o.matrix_world=R@mw; bpy.context.scene.collection.objects.link(o)
        E=Y.E_.get(m)
        if E:
            for p in E['alev']:
                if e.get('yanik'): q=Y.bas_nokta(e,p); isik('POINT',(q[0],q[1],q[2]+0.02),MUM,(1,0.55,0.22),0.012)
            for p in E['ampul']:
                if ELEKTRIK and e.get('elektrik'): q=Y.bas_nokta(e,p); isik('POINT',q,ELEKTRIK/len(E['ampul'])**0.6,(1,0.72,0.42),0.03)
        elif ELEKTRIK and e.get('elektrik') and m.startswith(('Lamba','Sarkit','Aplik')): a,b=Y.sinir(m); h=b[2]-a[2]; q=Y.bas_nokta(e,(0,0,a[2]+h*(0.10 if m=='Sarkit' else 0.74 if m!='Lamba_Ayakli' else 0.96))); isik('POINT',q,ELEKTRIK,(1,0.72,0.42),0.03)
    for i in Y.ISIK:
        if tut(i['oda']): isik('POINT',(i['x'],i['y'],i['z']+0.1),i['guc']*0.5,(1,0.42,0.12),0.10)
    malzemeleri_kur()
ACIK={}; MUM=2.6; ELEKTRIK=0
def ay(guc=2.0,yon=(-0.55,0.75,-0.42)): isik('SUN',(0,0,30),guc,(0.55,0.70,1.0),0.02,yon)
def fener(p,h,guc=420,aci=52): isik('SPOT',p,guc,(1,0.94,0.84),0.015,h,aci,0.75)
if __name__=='__main__':
    G=json.loads(sys.argv[3]); G=G if isinstance(G,list) else [G]
    for g in G:
        ACIK.clear(); ACIK.update(g.get('acik',{})); MUM=g.get('mum',2.6); ELEKTRIK=g.get('elektrik',0); kur(g.get('odalar')); ayarla(g.get('w',960),g.get('hh',540),g.get('sp',56),g.get('poz',0.6),g.get('dunya',(0.010,0.016,0.030)),g.get('dg',1.0)); bpy.context.scene.cycles.transparent_max_bounces=16
        if g.get('ay',1): ay(g.get('ay',1)*2.0)
        for i,(k,h) in enumerate(g['kam']):
            kk=kamera(k,h,g.get('lens',18)); f=None
            if g.get('fener',420): v=birim(np.array(h)-np.array(k)); s=birim(np.cross(v,[0,0,1])); fener(tuple(np.array(k)+s*0.18-np.array([0,0,0.22])),h,g.get('fener',420)); f=bpy.context.scene.collection.objects[-1]
            cek(f"{sys.argv[2]}/{g['ad']}{i if len(g['kam'])>1 else ''}.jpg")
            if f and f.type=='LIGHT': bpy.data.objects.remove(f)
