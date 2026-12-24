# -*- coding: utf-8 -*-
"""Met Museum (CC0) fotograflarindan hali, tablo, eski fotograf ve cini dokulari. Kullanim: python sanat.py MET_KLASORU"""
import sys,json
from doku_ortak import *
Image.MAX_IMAGE_PIXELS=None
# ad: (klasor/id, uzun kenar px, koyuluk, doygunluk, yaslanma, mod)
HALI={'Hali_Salon':('hali/445311',2048),'Hali_Kutuphane':('hali/445364',1536),'Hali_Yemek':('hali/222094',1536),'Hali_Ebeveyn':('hali/447568',1536),'Hali_Nine':('hali/451471',1536),'Hali_Antre':('hali/453237',2048),'Yolluk_1':('hali/461320',2048),'Yolluk_2':('hali/461005',1536),'Hali_Misafir':('kumas/206500',1024),'Hali_Cocuk':('kumas/68440',1024),'Hali_Giyinme':('kumas/206988',1024),'Hali_Cati':('kumas/70488',1024)}
TABLO={'T01_Leydi':'tablo/12127','T02_Hanimefendi':'tablo/435849','T03_Basibozuk':'tablo/440723','T04_Nobetci':'tablo/435604','T05_Istanbul':'tablo/437251','T06_Yuz':'tablo/435856','T07_SiyahKadin':'tablo/436295','T08_YasliKadin':'tablo/436120','T09_GriKadin':'tablo/436152','T10_Adam':'tablo/436297','T11_Alim':'tablo/437640','T12_Dul':'tablo/437967','T13_Kontes':'tablo/438590','T14_MaviElbise':'tablo/459106','T15_BeyazElbise':'tablo/437943','T16_OlulerAdasi':'tablo/435683','T17_Kurukafa':'tablo/435904','T18_Vanitas':'tablo/436485','T19_AyDogusu':'tablo/436632','T20_Dere':'tablo/436010','T21_Orman':'tablo/437526','T22_KoyuOrman':'tablo/437546','T23_Harabe':'tablo/436455','T24_Firtina':'tablo/437975','T25_Kopekler':'tablo/436014','T26_Av':'tablo/437937','T27_Sovalye':'tablo/437174','T28_Aile':'foto/19732'}
FOTO={'F01_Aile1891':'foto/269259','F02_Safiye':'foto/268314','F03_Cift':'foto/286173','F04_Kiz':'foto/268352','F05_SacliKiz':'foto/264320','F06_SapkaliKiz':'foto/264325','F07_Kardesler':'foto/269651','F08_Cocuk':'foto/270606','F09_Ruhlar':'foto/285734','F10_Solgun':'foto/271510','F11_Sinif':'foto/268320','F12_KapiOnu':'foto/306249'}
PAY={'Hali_Salon':0.05,'Hali_Misafir':0.055,'Hali_Kutuphane':0.03,'Hali_Ebeveyn':0.016,'Hali_Giyinme':0.03,'Yolluk_2':0.016}
def yukle(D,k): return np.asarray(Image.open(f'{D}/{k}.jpg').convert('RGB'),np.float32)/255
def fon_maske(a):
    """kose renklerinden fonu tanir"""
    h,w=a.shape[:2]; k=max(4,int(min(h,w)*0.012)); K=[a[:k,:k],a[:k,-k:],a[-k:,:k],a[-k:,-k:]]; m=np.zeros((h,w),bool)
    for q in K: c=np.median(q.reshape(-1,3),0); s=max(0.045,q.reshape(-1,3).std(0).max()*3.5); m|=(np.abs(a-c).max(-1)<s)
    et,n=nd.label(m); kn=np.unique(np.r_[et[0],et[-1],et[:,0],et[:,-1]]); m=np.isin(et,kn[kn>0]); return nd.binary_opening(nd.binary_closing(~m,iterations=4),iterations=max(3,min(h,w)//120))
def dortgen(m):
    """maskenin dort kenarina dogru oturtur -> koseler"""
    h,w=m.shape; ys=np.where(m.mean(1)>0.35)[0]; xs=np.where(m.mean(0)>0.35)[0]; y0,y1,x0,x1=ys[0],ys[-1],xs[0],xs[-1]
    def fit(t,v):
        t=np.asarray(t,float); v=np.asarray(v,float); s=np.ones(len(t),bool)
        for _ in range(6): p=np.polyfit(t[s],v[s],1); e=v-np.polyval(p,t); s=np.abs(e-np.median(e))<=max(1.5,2*np.median(np.abs(e-np.median(e))))
        return p
    Y=np.arange(int(y0+0.06*(y1-y0)),int(y1-0.06*(y1-y0))); X=np.arange(int(x0+0.06*(x1-x0)),int(x1-0.06*(x1-x0))); L=fit(Y,[m[y].argmax() for y in Y]); R=fit(Y,[w-1-m[y,::-1].argmax() for y in Y]); T=fit(X,[m[:,x].argmax() for x in X]); B=fit(X,[h-1-m[::-1,x].argmax() for x in X])
    def kes(p,q): y=(q[0]*p[1]+q[1])/(1-q[0]*p[0]); return (p[0]*y+p[1],y)
    return [kes(L,T),kes(L,B),kes(R,B),kes(R,T)]
def duzelt(a,pay=0.006,uz=None,fon=True):
    h,w=a.shape[:2]
    K=np.array([(0,0),(0,h),(w,h),(w,0)],float)
    if fon:                                              # fon yoksa (gorsel kareyi dolduruyorsa) oldugu gibi kullan
        try:
            m=fon_maske(a)
            if m.mean()>0.2: K=np.array(dortgen(m))
        except (IndexError,ValueError): pass
    c=K.mean(0); K=c+(K-c)*(1-2*pay); W=(np.linalg.norm(K[3]-K[0])+np.linalg.norm(K[2]-K[1]))/2; H=(np.linalg.norm(K[1]-K[0])+np.linalg.norm(K[2]-K[3]))/2; s=(uz or max(W,H))/max(W,H); im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); s=min(s,1.6)
    if s<0.6: k=max(0.6,s*1.3); im=im.resize((int(w*k),int(h*k)),Image.LANCZOS); K=K*k
    return np.asarray(im.transform((int(W*s),int(H*s)),Image.QUAD,tuple(K.reshape(-1)),Image.BICUBIC),np.float32)/255
def kaydet(a,yol,q=88): os.makedirs(os.path.dirname(yol),exist_ok=True); Image.fromarray((np.clip(a,0,1)*255+0.5).astype(np.uint8)).save(yol,quality=q,subsampling=0)
def hali(D,ad):
    k,uz=HALI[ad]; a=dog(duzelt(yukle(D,k),PAY.get(ad,0.012),uz)); h,w=a.shape[:2]; g=a.mean(-1,keepdims=True); a=np.clip(g+(a-g)*0.88,0,1)*0.80; s=sum(map(ord,ad)); n=max(h,w); G=gurultu(n,n/3,2.3,seed=s)[:h,:w]; F=gurultu(n,4,1.2,seed=s+1)[:h,:w]; lk=yumusak(gurultu(n,n/5,2.2,seed=s+2)[:h,:w],1.1,2.2); toz=yumusak(G,-0.3,2.2); a=kar(a,renk('#6b5f4d')*0.6,toz*0.32); a*=(1-0.45*lk)[...,None]; a*=(1+0.07*F)[...,None]
    y=np.arange(h)[:,None]; sat=np.sin(y*2*np.pi/3.2)*0.35; b=a.mean(-1); hh=F*0.55+sat+(b-bulanik(b,3))*5; N=normal(hh,0.8)*0.5+0.5; d=KOK+'/Hali'; kaydet(srgb(a),f'{d}/{ad}_R.jpg',89); kaydet(N,f'{d}/{ad}_N.jpg',82); return ad,[w/h]
def kenar_kirp(a,en=0.12,pay=0.010,uz=1024):
    """duz fon seritlerini (siyah/beyaz) kenarlardan atar"""
    h,w=a.shape[:2]; k=max(3,int(min(h,w)*0.01)); K=[np.median(q.reshape(-1,3),0) for q in(a[:k,:k],a[:k,-k:],a[-k:,:k],a[-k:,-k:])]
    def bos(L): return max((np.abs(L-c).max(-1)<0.07).mean() for c in K)>0.72 and (np.abs(L-np.median(L,0)).max(-1)<0.09).mean()>0.72
    y0,y1,x0,x1=0,h-1,0,w-1; st=max(1,min(h,w)//400)
    while y0<h*en and bos(a[y0]): y0+=st
    while y1>h*(1-en) and bos(a[y1]): y1-=st
    while x0<w*en and bos(a[y0:y1,x0]): x0+=st
    while x1>w*(1-en) and bos(a[y0:y1,x1]): x1-=st
    p=int(pay*min(h,w))+st; a=a[y0+p:y1-p,x0+p:x1-p]; h,w=a.shape[:2]; s=min(1.6,uz/max(h,w)); return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((int(w*s),int(h*s)),Image.LANCZOS),np.float32)/255
def tablo(D,ad):
    a=kenar_kirp(yukle(D,TABLO[ad])); a=dog(a); g=a.mean(-1,keepdims=True); a=np.clip(g+(a-g)*0.92,0,1); h,w=a.shape[:2]; n=max(h,w); s=sum(map(ord,ad)); lk=yumusak(gurultu(n,n/3,2.2,seed=s)[:h,:w],-0.2,2); a=kar(a*np.array([1.0,0.93,0.80],np.float32)*0.86,renk('#2b1d0d')*0.7,lk*0.30); d1,d2,_=voronoi(n,1500,s,jit=(gurultu(n,40,2,seed=s+1)*3,gurultu(n,40,2,seed=s+2)*3)); c=np.clip(1-(d2-d1)/1.3,0,1)[:h,:w]*yumusak(gurultu(n,n/4,2,seed=s+3)[:h,:w],-0.4,1.2); a=kar(a,a*0.45,c*0.55); kaydet(srgb(a),f'{KOK}/Tablo/{ad}.jpg',87); return ad,[w/h]
def foto(D,ad):
    a=yukle(D,FOTO[ad]); 
    a=kenar_kirp(a,0.16,0.012,900)
    kes={'F04_Kiz':(0.10,0.10,0.90,0.90),'F09_Ruhlar':(0.02,0.03,0.98,0.97),'F10_Solgun':(0.23,0.17,0.77,0.80),'F05_SacliKiz':(0.06,0.05,0.94,0.95),'F06_SapkaliKiz':(0.08,0.04,0.92,0.96)}.get(ad)
    if kes: h,w=a.shape[:2]; a=a[int(h*kes[1]):int(h*kes[3]),int(w*kes[0]):int(w*kes[2])]
    a=dog(a); g=a@np.array([0.3,0.59,0.11],np.float32); t=norm(g,0.012,0.60,1.0); a=np.stack([t*1.0,t*0.86,t*0.66],-1); h,w=t.shape; n=max(h,w); s=sum(map(ord,ad)); lk=yumusak(gurultu(n,n/4,2.2,seed=s)[:h,:w],0.6,2.0); a=kar(a,a*0.6+renk('#7a5a30')*0.10,lk*0.7); cz=cizik_(n,60,s)[:h,:w]; a=kar(a,renk('#a08c68'),cz*0.35); kaydet(srgb(a),f'{KOK}/Tablo/{ad}.jpg',88); return ad,[w/h]
def cizik_(n,k,s):
    from PIL import ImageDraw
    r=tohum(s); im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im)
    for _ in range(k): x,y=r.random(2)*n; a=r.random()*6.28; L=r.uniform(10,n*0.3); d.line([(x,y),(x+np.cos(a)*L,y+np.sin(a)*L)],fill=int(r.uniform(60,255)))
    return bulanik(np.asarray(im,np.float32)/255,0.5)
def cini(D):
    R={}
    for ad,k,kes in(('Cini_Pano','kumas/447013',None),('Cini_Serit','kumas/447609',None),('Cini_Kare','kumas/447016',None)):
        a=dog(duzelt(yukle(D,k),0.055 if ad=='Cini_Pano' else 0.012,1024)); a=a*0.72; b=a.mean(-1); h,w=b.shape; n=max(h,w); G=gurultu(n,n/4,2.2,seed=len(ad))[:h,:w]; a=kar(a,renk('#4b3a20')*0.7,yumusak(G,0,2)*0.35); hh=(b-bulanik(b,4))*3; kaydet(srgb(a),f'{KOK}/Esya/{ad}_R.jpg',88); kaydet(normal(hh,0.6)*0.5+0.5,f'{KOK}/Esya/{ad}_N.jpg',84); R[ad]=[w/h]
    a=dog(duzelt(yukle(D,'hali/461005'),0.008,2048)); h,w=a.shape[:2]; k=a[int(h*0.30):int(h*0.30)+w]; k=np.concatenate([k,k[::-1]]); g=k.mean(-1,keepdims=True); k=np.clip(g+(k-g)*0.9,0,1)*np.array([0.85,0.55,0.5],np.float32); b=k.mean(-1); im=Image.fromarray((srgb(k)*255).astype(np.uint8)).resize((512,1024),Image.LANCZOS); im.save(f'{KOK}/Hali/H_Merdiven_R.jpg',quality=88,subsampling=0); F=gurultu(1024,4,1.2,seed=5)[:,:512]; kaydet(normal(F*0.6,0.8)*0.5+0.5,f'{KOK}/Hali/H_Merdiven_N.jpg',82); return R
def _is(t):
    import traceback
    try: return t[0](*t[1:])
    except Exception: return 'HATA',str(t[1:])+traceback.format_exc()[-300:]
if __name__=='__main__' and sys.argv[2:]==['cini']:
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sanat_oran.json'); o=json.load(open(f)) if os.path.exists(f) else {}; o.update({k:round(v[0],4) for k,v in cini(sys.argv[1]).items()}); json.dump(o,open(f,'w'),indent=0)
elif __name__=='__main__':
    import multiprocessing as mp
    D=sys.argv[1]; J=[(hali,D,a) for a in HALI]+[(tablo,D,a) for a in TABLO]+[(foto,D,a) for a in FOTO]; os.makedirs(KOK+'/Hali',exist_ok=True); os.makedirs(KOK+'/Esya',exist_ok=True)
    with mp.get_context('fork').Pool(4) as p: R=p.map(_is,J,chunksize=1)
    o={}; [o.update({k:v}) if k!='HATA' else print(v) for k,v in R]; o.update(cini(D)); json.dump({k:round(v[0],4) for k,v in o.items()},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sanat_oran.json'),'w'),indent=0); print(len(o),'gorsel')
