# -*- coding: utf-8 -*-
"""Blender Cycles onizlemesi: evi ve esyalari oyundaki isiklarla goruntuler (Unity ekran goruntusu DEGILDIR)."""
import sys,json,os,math,pickle
from ortak import *
import bpy
from mathutils import Vector
def srgb2lin(h): h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return [x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c]
def malzemeleri_kur():
    M=json.load(open(U+'/malzemeler.json')); im={}
    def resim(p,renk=True):
        if p not in im: im[p]=bpy.data.images.load(p); im[p].colorspace_settings.name='sRGB' if renk else 'Non-Color'
        return im[p]
    for mt in bpy.data.materials:
        d=M.get(mt.name.split('.')[0]); nt=mt.node_tree; nt.nodes.clear(); L=nt.links; o=nt.nodes.new('ShaderNodeOutputMaterial'); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0],o.inputs[0])
        if d is None: 
            if not mt.name.startswith('Isaret'): print('malzeme yok:',mt.name)
            b.inputs['Base Color'].default_value=(0.5,0.1,0.5,1); continue
        t=srgb2lin(d['ton'])+[1]; b.inputs['Base Color'].default_value=t; b.inputs['Roughness'].default_value=max(0.03,1-sum(d['p'])/2); b.inputs['Metallic'].default_value=d.get('metal',0.0) or 0.0; k=d['doku']
        if k:
            f=next((x for x in(f'{DOKU}/{k}_R.jpg',f'{DOKU}/{k}_R.png',f'{DOKU}/{k}.jpg',f'{DOKU}/{k}.png') if os.path.exists(x)),None)
            if f:
                n=nt.nodes.new('ShaderNodeTexImage'); n.image=resim(f); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L.new(n.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=t; L.new(mx.outputs[2],b.inputs['Base Color'])
                if d['tur'] in('kesme','saydam'): L.new(n.outputs[1],b.inputs['Alpha'])
            if os.path.exists(f'{DOKU}/{k}_N.jpg'): n=nt.nodes.new('ShaderNodeTexImage'); n.image=resim(f'{DOKU}/{k}_N.jpg',False); q=nt.nodes.new('ShaderNodeNormalMap'); q.inputs[0].default_value=d['n']; L.new(n.outputs[0],q.inputs[1]); L.new(q.outputs[0],b.inputs['Normal'])
            if os.path.exists(f'{DOKU}/{k}_M.png'):
                n=nt.nodes.new('ShaderNodeTexImage'); n.image=resim(f'{DOKU}/{k}_M.png',False); n.image.alpha_mode='CHANNEL_PACKED'; r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=0; r.inputs[2].default_value=1; r.inputs[3].default_value=1-d['p'][0]; r.inputs[4].default_value=1-d['p'][1]; L.new(n.outputs[1],r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness']); s=nt.nodes.new('ShaderNodeSeparateColor'); L.new(n.outputs[0],s.inputs[0]); L.new(s.outputs[0],b.inputs['Metallic'])
        if d['tur']=='cam': b.inputs['Alpha'].default_value=d['alfa']; b.inputs['Roughness'].default_value=0.06
        if d['tur']=='isik': b.inputs['Emission Color'].default_value=srgb2lin(d['isik'])+[1]; b.inputs['Emission Strength'].default_value=d['guc']*60
def isik(tip,p,w,renk=(1,1,1),r=0.05,hedef=None,aci=60,yum=0.4):
    l=bpy.data.lights.new('l',tip); l.energy=w; l.color=renk
    if tip in('POINT','SPOT'): l.shadow_soft_size=r
    if tip=='SPOT': l.spot_size=math.radians(aci); l.spot_blend=yum
    if tip=='AREA': l.shape='RECTANGLE'; l.size,l.size_y=r
    if tip=='SUN': l.angle=0.01
    o=bpy.data.objects.new('l',l); o.location=p; bpy.context.scene.collection.objects.link(o)
    if hedef is not None: o.rotation_euler=(Vector(hedef)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return o
def kamera(p,h,lens=20):
    c=bpy.data.cameras.new('k'); c.lens=lens; c.sensor_width=36; o=bpy.data.objects.new('k',c); o.location=p; o.rotation_euler=(Vector(h)-Vector(p)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; return o
def ayarla(w=960,h=540,sp=48,pozlama=0.0,dunya=(0.02,0.03,0.05),dg=0.3):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=sp; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=3; s.cycles.glossy_bounces=3; s.cycles.transparent_max_bounces=12; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False; s.cycles.sample_clamp_indirect=6; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=pozlama; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=90
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(*dunya,1); W.node_tree.nodes['Background'].inputs[1].default_value=dg
def cek(yol): bpy.context.scene.render.filepath=yol; bpy.ops.render.render(write_still=True)
