# -*- coding: utf-8 -*-
"""Hazir aynalarin boyali cam yuzeyini gercek ayna malzemesine (Ayna_Kirli) cevirir. python ayna_cam.py"""
import glob,math
from ortak import *
import bpy; from mathutils import Matrix
A=os.path.dirname(U)+'/Assets/Modeller/'
for ad in ('Ayna_1','Ayna_2','Ayna_3'):
    temizle(); f=glob.glob(A+'*/'+ad+'.fbx')[0]; bpy.ops.import_scene.fbx(filepath=f)
    ob=[o for o in bpy.data.objects if o.type=='MESH'][0]; m=ob.data; W=ob.matrix_world.copy(); m.transform(Matrix.Rotation(math.pi,4,'Z')@W); ob.matrix_world=Matrix.Identity(4); m.materials[0].name=ad
    Z={}
    for p in m.polygons:
        if p.normal.y<-0.98: Z.setdefault(round(p.center.y,3),[]).append(p.index)
    k=max(Z,key=lambda k:sum(m.polygons[i].area for i in Z[k])); sec=[i for z in Z if abs(z-k)<0.0012 for i in Z[z]]; al=sum(m.polygons[i].area for i in sec)
    if 'Ayna_Kirli' not in [x.name for x in m.materials]: m.materials.append(malzeme('Ayna_Kirli'))
    j=[x.name for x in m.materials].index('Ayna_Kirli')
    for i in sec: m.polygons[i].material_index=j
    c=[m.vertices[v].co for i in sec for v in m.polygons[i].vertices]; print(ad,'duzlem',k,'alan',round(al,3),'cam x',round(min(v.x for v in c),3),round(max(v.x for v in c),3),'y',round(min(v.z for v in c),3),round(max(v.z for v in c),3)); ob.name=ad; m.name=ad; fbx(f,[ob])
