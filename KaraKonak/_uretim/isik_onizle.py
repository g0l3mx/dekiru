# -*- coding: utf-8 -*-
"""Unity'deki isigi birebir birimlerle (kandela/luks, EV 5, HDRP ACES) Blender'da onizler. Sabitleri IsikKurucu.cs'den okur.
python isik_onizle.py ev.pkl cikti_klasoru '[{"ad":"salon","odalar":["Salon"],"kam":[[k,h],...],"guc":1,"fener":1}]'"""
import sys,json,re,os,math,time,numpy as np
import sahne_onizle as S
from onizle import *
K=os.path.dirname(U)+'/Assets/'; CS=open(K+'Kod/Editor/IsikKurucu.cs').read(); OY=open(K+'Kod/Oyuncu.cs').read(); YER=json.load(open(K+'Veri/yerlesim.json')); PEN=json.load(open(K+'Veri/pencereler.json'))['pencereler']
def renk(ad): m=re.search(ad+r' = new Color\(([^)]*)\)',CS); return [x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in(float(t.strip(' f')) for t in m.group(1).split(','))]
AKKOR,MUMR,ATESR,AYR=map(renk,('Akkor','MumRengi','AtesRengi','AyRengi'))
LAMBA={}
for s in re.findall(r'((?:case "[^"]+": )+)return new Ayar\(([^)]*)\)',CS):
    v=[float(x.strip(' f')) for x in s[1].split(',')]
    for ad in re.findall(r'case "([^"]+)"',s[0]): LAMBA[ad]=v
LAMBA['_']=[float(x.strip(' f')) for x in re.search(r'default: return new Ayar\(([^)]*)\)',CS).group(1).split(',')]
MUMG=float(re.search(r'float g = ([\d.]+)f \* Mathf.Pow\(adet',CS).group(1)); AYG=float(re.search(r'LightType.Directional, new Vector3\([^)]*\), ([\d.]+)f',CS).group(1)); PG=[float(x) for x in re.search(r'\(ayli \? ([\d.]+)f : ([\d.]+)f\)',CS).groups()]
DISAMB=float(re.search(r'dol.indirectDiffuseLightingMultiplier.Override\(([\d.]+)f',CS).group(1)); GOK=float(re.search(r'gok.multiplier.Override\(([\d.]+)f',CS).group(1)); ICAMB=float(re.search(r'd2.indirectDiffuseLightingMultiplier.Override\(([\d.]+)f',CS).group(1)); BODAMB=float(re.search(r'd3.indirectDiffuseLightingMultiplier.Override\(([\d.]+)f',CS).group(1))
FEN=float(re.search(r'fenerIsik.intensity = ([\d.]+)f; o.fenerIsik.range',OY).group(1)); FENA=float(re.search(r'fenerIsik.spotAngle = ([\d.]+)f',OY).group(1)); EV=float(re.search(r'fixedExposure.Override\(([\d.]+)f',CS).group(1)); KNT=float(re.search(r'renk.contrast.Override\(([-\d.]+)f',CS).group(1))
b3=lambda x,y,z:(x,z,y)          # Unity (x,y,z) -> Blender (x,z,y)
def pencerefalan(l,R):           # HDRP'nin menzil yumusatmasi: (1-(d/R)^4)^2
    l.use_nodes=True; nt=l.node_tree; e=next(n for n in nt.nodes if n.type=='EMISSION'); lp=nt.nodes.new('ShaderNodeLightPath'); 
    def mt(op,a,b=None): 
        n=nt.nodes.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: nt.links.new(v,n.inputs[i])
        return n.outputs[0]
    k=mt('POWER',mt('DIVIDE',lp.outputs['Ray Length'],R),4.0); f=mt('POWER',mt('MAXIMUM',mt('SUBTRACT',1.0,k),0.0),2.0); nt.links.new(f,e.inputs['Strength'])
def nokta(p,cd,R,c,r): o=isik('POINT',b3(*p),cd*4*math.pi,c,r); pencerefalan(o.data,R); return o
def don(q,v):
    x,y,z,w=q; t=np.cross((x,y,z),v)*2; return np.array(v)+w*t+np.cross((x,y,z),t)
def isiklar(tut,guc,simsek=0):
    M={m['ad']:m for m in YER['modeller']}; n=0
    for e in YER['esyalar']:
        m=M.get(e['model'])
        if not m or not tut(e['oda']) or e['gizli']: continue
        el=e['elektrik'] and len(m['ampul'])>2; ya=e['yanik'] and len(m['alev'])>2
        if not(el or ya) or (el and not guc): continue
        P=np.array(m['ampul'] if el else m['alev']).reshape(-1,3); t=P.mean(0); q=(e['qx'],e['qy'],e['qz'],e['qw']); s=np.array((e['sx'],e['sy'],e['sz'])); o0=np.array((e['x'],e['y'],e['z'])); yer=lambda p:o0+don(q,np.array(p)*s)
        if el: a=LAMBA.get(e['model'],LAMBA['_']); p=yer(t)-np.array((0,0.05 if e['model'].startswith(('Avize','Sarkit')) else 0,0)); nokta(p,a[0],a[1],AKKOR,0.05)
        else: g=11 if e['model'] in('Fener','Gaz_Lambasi') else MUMG*len(P)**0.6; nokta(yer((t[0],P[:,1].max()+0.05,t[2])),g,7 if e['model']=='Fener' else 5.5,MUMR,0.02)
        n+=1
    for i in YER['isiklar']:
        if tut(i['oda']): a=i['tur']=='ates'; nokta((i['x']+(0.14 if a else 0),i['y']+(0.12 if a else 0),i['z']),i['guc'],9 if a else 5,ATESR,0.12)
    for w in PEN:
        if not tut(w['oda']) or tut('Bahce'): continue
        ic=np.array((w['nx'],0,w['nz']),float); kc=w['boy']<0.7; su=w['nz']>0.5 and w['y']<2.5 and 7.6<w['x']<14.9; ay=w['nx']>0.5 or w['nz']>0.5; yk=math.radians(14 if su else 52 if kc else 38); sp=math.radians(-20 if w['nx']>0.5 else -24 if w['nz']>0.5 else 12); uz=2.4 if kc else 4.6
        y=ic*math.cos(yk)+np.array((0,-math.sin(yk),0)); y=np.array((y[0]*math.cos(sp)+y[2]*math.sin(sp),y[1],-y[0]*math.sin(sp)+y[2]*math.cos(sp))); o0=np.array((w['x'],w['y'],w['z'])); p=o0-y*uz; g=PG[0 if ay else 1]*(0.3 if kc else 1)*(0.55 if su else 1)*(1+simsek*7)
        yr=2*math.degrees(math.atan2(math.hypot(w['en'],w['boy'])/2+0.12,uz)); o=isik('SPOT',b3(*p),g*4*math.pi,AYR,0.05,b3(*(p+y)),min(70,max(20,yr)),0.25); pencerefalan(o.data,17)
    if simsek and not tut('Bahce'):
        for r in YER['odalar']:
            W=[w for w in PEN if w['oda']==r['ad'] and tut(r['ad'])]
            if W: w=W[0]; ox=(r['x0']+r['x1'])/2; oz=(r['z0']+r['z1'])/2; wx=w['x']+w['nx']*0.6; wz=w['z']+w['nz']*0.6; nokta((wx+(ox-wx)*0.25,w['y'],wz+(oz-wz)*0.25),26*7*simsek,11,[x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in(0.62,0.75,1)],0.3); n+=1
    return n
def fener(k,h,gi):
    k=np.array(k,float); h=np.array(h,float); v=(h-k)/np.linalg.norm(h-k); sag=np.cross(v,(0,0,1)); sag/=np.linalg.norm(sag); yk=np.cross(sag,v); dg=bpy.context.evaluated_depsgraph_get(); r=bpy.context.scene.ray_cast(dg,Vector(k),Vector(v)); uz=(r[1]-Vector(k)).length if r[0] else 12.0
    kis=0.13+0.87*min(1,max(0,(uz-0.5)/6)); p=k+sag*0.16-yk*0.13+v*0.12; o=isik('SPOT',tuple(p),FEN*kis*4*math.pi,(1,0.79,0.51),0.02,tuple(p+v),FENA,0.8); pencerefalan(o.data,32); L=[o]
    if not gi and uz<11: o=isik('POINT',tuple(k+v*max(0.3,uz-0.55)),FEN*kis*0.0042*min(1,max(0,1.3-uz/11))*(1+uz*0.18)*4*math.pi,(1,0.71,0.42),0.3); pencerefalan(o.data,5); L.append(o)
    return L
# ---------------------------------------------------------------- HDRP renk islemi (Color.hlsl)
A1=np.array([[0.4397010,0.3829780,0.1773350],[0.0897923,0.8134230,0.0967616],[0.0175440,0.1115440,0.8707040]]); A2=np.array([[1.4514393161,-0.2365107469,-0.2149285693],[-0.0765537734,1.1762296998,-0.0996759264],[0.0083161484,-0.0060324498,0.9977163014]]); A3=np.array([[0.6624541811,0.1340042065,0.1561876870],[0.2722287168,0.6740817658,0.0536895174],[-0.0055746495,0.0040607335,1.0103391003]])
CAT=np.array([[0.98722400,-0.00611327,0.0159533],[-0.00759836,1.00186000,0.00533002],[0.00307257,-0.00509595,1.08168000]]); X7=np.array([[3.2409699419,-1.5373831776,-0.4986107603],[-0.9692436363,1.8759675015,0.0415550574],[0.0556300797,-0.2039769589,1.0569715142]]); YY=np.array((0.272229,0.674082,0.0536895))
def hdrp(c,vin=0.27):
    ac=np.maximum(c@A1.T,1e-7); lg=(np.log2(ac)+9.72)/17.52; lg=(lg-0.4135884)*(1+KNT/100)+0.4135884; ac=2**(lg*17.52-9.72)
    lin=ac@np.linalg.inv(A1).T; l=lin@np.array((0.2126729,0.7151522,0.0721750)); lin=np.maximum(l[...,None]+(lin-l[...,None])*0.90,0); ac=lin@A1.T
    cg=np.maximum(ac@A2.T,0); cg=(cg@YY)[...,None]*0.04+cg*0.96; p=(cg*(cg+0.0245786)-0.000090537)/(cg*(0.983729*cg+0.4329510)+0.238081); p=np.maximum(p,0)
    xyz=p@A3.T; s=xyz.sum(-1,keepdims=True)+1e-9; Yb=np.maximum(xyz[...,1:2],0)**0.9811; xy=xyz/s; xyz=np.concatenate([Yb/np.maximum(xy[...,1:2],1e-6)*xy[...,0:1],Yb,Yb/np.maximum(xy[...,1:2],1e-6)*xy[...,2:3]],-1); p=xyz@np.linalg.inv(A3).T; p=(p@YY)[...,None]*0.07+p*0.93
    o=np.clip(((p@A3.T)@CAT.T)@X7.T,0,1); h,w=o.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; d2=((xx/w-0.5)*vin*3)**2+((yy/h-0.5)*vin*3)**2; o=o*np.clip(1-d2,0,1)[...,None]**(0.42*5); return np.where(o<=0.0031308,o*12.92,1.055*np.maximum(o,1e-9)**(1/2.4)-0.055)
def oku(p): im=bpy.data.images.load(p); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[::-1,:,:3].astype(float)
def cekim(yol,amb):
    s=bpy.context.scene; vl=s.view_layers[0]; vl.use_pass_ambient_occlusion=True; vl.use_pass_diffuse_color=True; s.use_nodes=True; nt=s.node_tree; nt.nodes.clear(); r=nt.nodes.new('CompositorNodeRLayers'); f=nt.nodes.new('CompositorNodeOutputFile'); d='/tmp/kk_%d'%os.getpid(); os.makedirs(d,exist_ok=True); f.base_path=d; f.format.file_format='OPEN_EXR'; f.format.color_depth='32'; f.file_slots.clear()
    for a in('Image','AO','DiffCol'): f.file_slots.new(a); nt.links.new(r.outputs[a],f.inputs[a])
    s.render.image_settings.file_format='PNG'; s.render.filepath=d+'/bos.png'; bpy.ops.render.render(write_still=False)
    I,A,D=(oku(f'{d}/{a}{s.frame_current:04d}.exr') for a in('Image','AO','DiffCol')); from scipy.ndimage import gaussian_filter as G; A=np.dstack([G(A[...,0],3)]*3)
    L=I+D*A*np.array(amb); e=L/(1.2*2**EV); b=sum(np.dstack([G(np.minimum(e[...,k],40),q) for k in range(3)]) for q in(4,12,36))/3; e=e*0.9+b*0.10
    o=hdrp(e); from PIL import Image; Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(yol,quality=92); print(os.path.basename(yol),'ort. parlaklik %.3f  medyan %.3f  siyah(<8) %%%.0f'%(o.mean(),np.median(o),100*(o.max(-1)<8/255).mean()),flush=True)
def hayalet(p,yaw,klip,kare):
    n0=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=K+'Modeller/Karakter/Hayalet.fbx'); yn=[o for o in bpy.data.objects if o not in n0]; arm=next(o for o in yn if o.type=='ARMATURE'); a=next(x for x in bpy.data.actions if x.name=='Iskelet|Iskelet|'+klip); arm.animation_data_create(); arm.animation_data.action=a
    if getattr(a,'slots',None): arm.animation_data.action_slot=a.slots[0]
    bpy.context.scene.frame_set(kare); e=bpy.data.objects.new('hayalet',None); bpy.context.scene.collection.objects.link(e); e.location=p; e.rotation_euler=(0,0,math.radians(yaw)+math.pi); bpy.context.view_layer.update()
    for o in yn:
        if o.parent is None: o.parent=e
    malzemeleri_kur()
def dunya(ic):
    s=bpy.context.scene; W=s.world; nt=W.node_tree; bg=nt.nodes['Background']; t=nt.nodes.new('ShaderNodeTexEnvironment'); t.image=bpy.data.images.load(K+'Dokular/Gokyuzu/Firtina_Gecesi.hdr'); nt.links.new(t.outputs[0],bg.inputs[0]); a=np.array(t.image.pixels[:]).reshape(-1,4)[:,:3]; ort=a.reshape(1024,2048,3); yk=np.cos((np.arange(1024)+0.5)/1024*math.pi-math.pi/2)[:,None,None]; o=(ort*yk).sum((0,1))/(yk.sum()*2048)
    if ic: lp=nt.nodes.new('ShaderNodeLightPath'); m=nt.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=GOK; nt.links.new(lp.outputs['Is Camera Ray'],m.inputs[0]); nt.links.new(m.outputs[0],bg.inputs[1])
    else: lp=nt.nodes.new('ShaderNodeLightPath'); m=nt.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; m.inputs[1].default_value=GOK*(1-DISAMB); m.inputs[2].default_value=GOK*DISAMB; nt.links.new(lp.outputs['Is Camera Ray'],m.inputs[0]); nt.links.new(m.outputs[0],bg.inputs[1])
    return o*GOK
if __name__=='__main__':
    for g in json.loads(sys.argv[3]):
        t0=time.time(); S.ACIK.clear(); S.ACIK.update(g.get('acik',{})); S.MUM=0; S.ELEKTRIK=0; od=g['odalar']; S.kur(od)
        for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
        if g.get('hayalet'): hayalet(*g['hayalet'])
        ayarla(g.get('w',960),g.get('hh',540),g.get('sp',40),0,(0,0,0),1); s=bpy.context.scene; s.cycles.max_bounces=8; s.cycles.diffuse_bounces=0; s.cycles.glossy_bounces=1; dis='Bahce' in od; ort=dunya(not dis); s.world.light_settings.distance=0.9; s.view_settings.view_transform='Raw'
        n=isiklar(lambda a:a in od,g.get('guc',0),g.get('simsek',0))
        LI={e['id'] for e in YER['esyalar'] if e['elektrik'] or e['yanik']}
        for o in bpy.data.objects:
            if o.name.rsplit('.',1)[0] in LI or o.name in LI: o.visible_shadow=False
        for m in bpy.data.materials:
            for x in (m.node_tree.nodes if m.node_tree else []):
                if x.type=='BSDF_PRINCIPLED' and m.name.startswith(('Ampul','Alev')): x.inputs['Emission Strength'].default_value=130*(0.0 if m.name.startswith('Ampul') and not g.get('guc') else 1)
        for m in list(bpy.data.materials):          # yanan abajurlar (MalzemeKurucu'daki 30 nit ile ayni)
            f=f"{K}Dokular/Mobilya/{m.name.split('.')[0]}_E.jpg"
            if not g.get('guc') or not os.path.exists(f): continue
            nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f); x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(1,0.604,0.274,1); nt.links.new(t.outputs[0],x.inputs[6]); nt.links.new(x.outputs[2],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=30
        if dis: isik('SUN',(0,0,30),AYG*(1+10*g.get('simsek',0)),AYR,0.02,(0,0,0)); o=bpy.context.scene.collection.objects[-1]; o.data.energy=AYG*(1+10*g.get('simsek',0)); o.rotation_euler=Vector((0.72,0.46,-0.52)).to_track_quat('-Z','Y').to_euler() if not g.get('simsek') else Vector((0.1,0.8,-0.6)).to_track_quat('-Z','Y').to_euler()
        amb=np.zeros(3) if dis else ort*(BODAMB if od[0] in('KazanDairesi','Depo','Mahzen','GizliOda') else ICAMB); print(g['ad'],'isik',n,'kurulum %.0f sn'%(time.time()-t0),'cevre',np.round(amb,3),flush=True)
        for i,(k,h) in enumerate(g['kam']):
            kamera(k,h,g.get('lens',29.9)); f=fener(k,h,g.get('gi',0)) if g.get('fener',1) else []
            cekim(f"{sys.argv[2]}/{g['ad']}{i if len(g['kam'])>1 else ''}.jpg",amb)
            for o in f: bpy.data.objects.remove(o)
