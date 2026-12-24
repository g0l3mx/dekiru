# -*- coding: utf-8 -*-
"""Her modelin ust yuzeyleri (masa ustu, raf): yuzeyler.json {ad:[[z,x0,x1,y0,y1,alan,bosluk],...]}  (Blender ekseni, on -y)"""
import sys,json,glob,os,multiprocessing as mp
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Assets/Modeller/'
def f(p):
    import bpy,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p,use_anim=False); V=[];T=[];n=0
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        me=o.data; me.calc_loop_triangles(); w=np.array(o.matrix_world); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@w[:3,:3].T+w[:3,3]; v[:,:2]*=-1; t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); V.append(v); T.append(t.reshape(-1,3)+n); n+=len(v)
    V=np.concatenate(V); T=np.concatenate(T); a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; N=np.cross(b-a,c-a); al=np.linalg.norm(N,axis=1)/2; nz=np.abs(N[:,2])/(2*al+1e-12); ok=(nz>0.985)&(al>1e-6); z=(a+b+c)[:,2]/3; B=BVHTree.FromPolygons([tuple(q) for q in V],T.tolist()); R=[]; kal=ok.copy(); S=np.argsort(-al)
    H={}
    for i in np.nonzero(ok)[0]: H.setdefault(int(round(z[i]/0.008)),[]).append(i)
    ks=sorted(H,key=lambda k:-sum(al[H[k]])); kul=set()
    for k in ks:
        if k in kul: continue
        I=[i for q in(k-1,k,k+1) for i in H.get(q,[])]; kul|={k-1,k,k+1}; A_=al[I].sum()
        if A_<0.012: continue
        zz=float(np.average(z[I],weights=al[I])); P=V[T[I]].reshape(-1,3); lo,hi=np.percentile(P,2,0),np.percentile(P,98,0); m=(lo+hi)/2; r=np.random.default_rng(0); bo=[]
        for _ in range(24):
            j=r.choice(I,p=al[I]/A_); u=r.dirichlet([1,1,1]); q=u@V[T[j]]; h=B.ray_cast(Vector((q[0],q[1],zz+0.012)),Vector((0,0,1))); bo.append(9.0 if h[0] is None else h[3])
        bs=float(np.median(bo))
        if bs>0.07: R.append([round(zz,3),*(round(float(x),3) for x in(lo[0],hi[0],lo[1],hi[1])),round(float(A_),3),round(min(bs,9),2)])
    return os.path.basename(p)[:-4],sorted(R,key=lambda r:-r[0])
if __name__=='__main__':
    P=glob.glob(A+'Esya/*.fbx')+glob.glob(A+'Mobilya/*.fbx')
    with mp.Pool(4,maxtasksperchild=30) as po: J=dict(po.map(f,P,chunksize=5))
    json.dump(J,open(os.path.dirname(os.path.abspath(__file__))+'/yuzeyler.json','w'))
    for k in sys.argv[1:]: print(k,[(r[0],r[1],r[2],r[3],r[4],r[6]) for r in J[k]][:7])
