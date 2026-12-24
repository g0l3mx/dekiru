# -*- coding: utf-8 -*-
"""Amazon Berkeley Objects (CC BY 4.0) mobilyalarini oyuna hazirlar: sadelestir, doku kucult, FBX.
Kullanim: python abo.py GLB_KLASORU CIKTI(Assets) ad ad ... | liste: abo.json {ad:[id,en_cok_ucgen,doku_px,ton]}"""
import sys,os,json,io
from ortak import *
import bpy
from PIL import Image
def resim_np(im,uz):
    w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1]; I=Image.fromarray((np.clip(a,0,1)*255+0.5).astype(np.uint8),'RGBA'); s=uz/max(w,h)
    if s<1: I=I.resize((max(4,int(w*s)),max(4,int(h*s))),Image.LANCZOS)
    return I
def kaynak(soket):
    """sokete bagli ilk gorsel ve kanal adi"""
    L=list(soket.links)
    while L:
        l=L.pop(0); n=l.from_node
        if n.type=='TEX_IMAGE': return n.image
        for i in n.inputs: L+=list(i.links)
    return None
def eskit(a,k,ad):
    """yillanmis gorunum: kir bulutlari, ince leke, hafif sararma"""
    from doku_ortak import gurultu,yumusak
    if k<=0: return a
    h,w=a.shape[:2]; n=max(h,w); t=sum(map(ord,ad)); b=yumusak(gurultu(n,n/90,1.6,seed=t),-0.5,2.0)[:h,:w,None]; c=yumusak(gurultu(n,n/9,1.9,seed=t+1),0.4,2.4)[:h,:w,None]; e=yumusak(np.abs(gurultu(n,n/30,1.2,seed=t+2)),1.2,2.4)[:h,:w,None]
    return np.clip(a*(1-0.62*k*b)*(1-0.55*k*c)*(1-0.4*k*e)*(1-k*0.10*np.array([0.0,0.35,1.0],np.float32)),0,1)
def isle(ad,yol,asset,encok,uz,ayar):
    temizle(); bpy.ops.import_scene.gltf(filepath=yol); O=[o for o in bpy.data.objects if o.type=='MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in O: 
        o.select_set(True)
    bpy.context.view_layer.objects.active=O[0]; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    if len(O)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; me=o.data; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT'); n0=sum(len(p.vertices)-2 for p in me.polygons)
    if n0>encok: m=o.modifiers.new('d','DECIMATE'); m.ratio=encok/n0; bpy.ops.object.modifier_apply(modifier='d')
    v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); d=ayar.get('don',0); 
    if d: a=math.radians(d); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); v=v@R.T
    s=ayar.get('olcek',1.0); v=v*s; lo,hi=v.min(0),v.max(0); 
    if ayar.get('taban','alt')=='alt': v=v-np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])
    elif ayar['taban']=='ust': v=v-np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]])
    elif ayar['taban']=='arka': v=v-np.array([(lo[0]+hi[0])/2,hi[1],(lo[2]+hi[2])/2])
    me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.update(); B=dict(boyut=[round(float(x),3) for x in hi-lo]); M={}
    if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    for p in me.polygons: p.use_smooth=True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False) if ayar.get('normal') else None; bpy.ops.object.mode_set(mode='OBJECT'); me.set_sharp_from_angle(angle=math.radians(ayar.get('aci',40)))
    KD=asset+'/Dokular/Mobilya'; os.makedirs(KD,exist_ok=True); kul=set(p.material_index for p in me.polygons)
    for i,sl in enumerate(o.material_slots):
        mt=sl.material; yeni=f'{ad}_{i}' if len(kul)>1 else ad
        if mt is None or i not in kul: continue
        b=next((n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None); r=dict(doku=None,ton='#ffffff',n=1.0,p=[0,1],tur='opak')
        if b:
            bc,nr,rg,mtl=[kaynak(b.inputs[k]) for k in('Base Color','Normal','Roughness','Metallic')]; al=b.inputs['Alpha']; alf=al.default_value if not al.links else 1.0; L=lambda c:'#%02x%02x%02x'%tuple(int(255*max(0,min(1,(x*12.92 if x<0.0031308 else 1.055*x**(1/2.4)-0.055)))+0.5) for x in c[:3])
            if bc:
                I=resim_np(bc,uz); a=np.asarray(I,np.float32)/255; ton=np.array(ayar.get('ton',[1,1,1]),np.float32); g=a[...,:3].mean(-1,keepdims=True); a3=np.clip((g+(a[...,:3]-g)*ayar.get('doy',0.9))*ton,0,1); a3=eskit(a3,ayar.get('kir',0.35),ad); kes=a[...,3].min()<0.5 and al.links
                if kes: Image.fromarray((np.dstack([a3,a[...,3]])*255).astype(np.uint8)).save(f'{KD}/{yeni}_R.png'); r['tur']='kesme'
                else: Image.fromarray((a3*255).astype(np.uint8)).save(f'{KD}/{yeni}_R.jpg',quality=88,subsampling=0)
                r['doku']='Mobilya/'+yeni
            else: r['ton']=L([x*t for x,t in zip(b.inputs['Base Color'].default_value,ayar.get('ton',[1,1,1]))]); r['p']=[round(1-b.inputs['Roughness'].default_value,2)]*2; r['metal']=round(b.inputs['Metallic'].default_value,2)
            if nr and r['doku']: resim_np(nr,uz).convert('RGB').save(f'{KD}/{yeni}_N.jpg',quality=85,subsampling=0)
            if rg and r['doku']:
                q=np.asarray(resim_np(rg,uz//2),np.uint8); z=(q//6)*6; Image.fromarray(np.dstack([z[...,2],np.full_like(z[...,0],252),np.full_like(z[...,0],128),255-z[...,1]]),'RGBA').save(f'{KD}/{yeni}_M.png',optimize=True)
            if alf<0.9: r.update(tur='cam',alfa=round(max(0.1,alf*0.5),2),p=[0.95,0.95])
        mt.name=yeni; M[yeni]=r
    o.name=ad; me.name=ad; 
    os.makedirs(asset+'/Modeller/Mobilya',exist_ok=True); fbx(asset+f'/Modeller/Mobilya/{ad}.fbx',[o]); B['ucgen']=sum(len(p.vertices)-2 for p in me.polygons); B['mal']=M; return B
if __name__=='__main__':
    D,A=sys.argv[1:3]; J=json.load(open(U+'/abo.json')); R={}
    for ad in sys.argv[3:]:
        k,e,uz,ay=J[ad]
        try: R[ad]=isle(ad,f'{D}/{k}.glb',A,e,uz,ay); print(ad,k,R[ad]['boyut'],R[ad]['ucgen'],len(R[ad]['mal']),flush=True)
        except Exception as h: print('HATA',ad,k,repr(h)[:200],flush=True)
    json.dump(R,open(f'{D}/sonuc_{sys.argv[3]}.json','w'))
