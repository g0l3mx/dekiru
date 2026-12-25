# -*- coding: utf-8 -*-
"""Ozel cizim dokular: kitap sirtlari, saat kadrani, orumcek agi, leke/cizik/yazi cikartmalari, notlar, etiketler."""
import sys,math
from doku_ortak import *
from PIL import ImageDraw,ImageFont,ImageFilter
F_='/home/user/google/fonts/'
def yazi(ad,b): 
    import glob
    p={'fell':'ofl/imfelldwpica/IMFeDPrm28P.ttf','fellsc':'ofl/imfelldwpica/IMFeDPrm28P.ttf','el':'ofl/marckscript/MarckScript-Regular.ttf','daktilo':'apache/specialelite/SpecialElite-Regular.ttf'}[ad]
    f=F_+p; f=f if os.path.exists(f) else sorted(glob.glob(F_+os.path.dirname(p)+'/*.ttf'))[0]; return ImageFont.truetype(f,b)
def ham(ad,renkA,N=None,M=None,klasor='Esya',png=False):
    d=f'{KOK}/{klasor}'; os.makedirs(d,exist_ok=True); I=Image.fromarray((np.clip(renkA,0,1)*255+0.5).astype(np.uint8)); I.save(f'{d}/{ad}_R.'+('png' if png else 'jpg'),**({} if png else dict(quality=89,subsampling=0)))
    if N is not None: Image.fromarray((np.clip(N,0,1)*255+0.5).astype(np.uint8)).save(f'{d}/{ad}_N.jpg',quality=85,subsampling=0)
    if M is not None: m,s=M; Image.fromarray(np.dstack([np.clip(m,0,1)*255,np.full(m.shape,252.),np.full(m.shape,128.),np.clip(s,0,1)*255]).astype(np.uint8),'RGBA').resize((m.shape[1]//2,m.shape[0]//2),Image.LANCZOS).save(f'{d}/{ad}_M.png',optimize=True)
def kitaplar():
    W,H=2048,1024; r=tohum(77); n=32; cw=W//n; ch=H//2; R=np.zeros((H,W,3),np.float32); h=np.zeros((H,W),np.float32); altin=np.zeros((H,W),np.float32); g=gurultu(W,14,1.6,seed=3)[:H]; g2=gurultu(W,200,2.0,seed=4)[:H]; P=['#4a2a18','#5a1f18','#26331f','#1d2538','#1a1613','#6a4a28','#7a5f3c','#3b1420','#2a2a22','#8a7450','#33201a','#40321c']
    AD=['TARİH','RUBAİYAT','MESNEVÎ','GÜLİSTAN','LÛGAT','COĞRAFYA','TIBBÎ','HATIRAT','MASALLAR','DİVAN','EFSANE','RUHİYAT','NEBATAT','SEYAHAT','FELSEFE','AHLÂK']
    for j in range(2):
        for i in range(n):
            if j==1 and i>=26: continue
            x0,y0=i*cw,j*ch; c=renk(P[int(r.integers(len(P)))])*r.uniform(0.7,1.25); R[y0:y0+ch,x0:x0+cw]=c; u=np.linspace(-1,1,cw); im=Image.new('L',(ch,cw),0); d=ImageDraw.Draw(im); bant=[int(ch*q) for q in ([0.10,0.24,0.62,0.76,0.90] if r.random()<0.6 else [0.08,0.92,0.30])]
            for b in bant: d.rectangle([b,0,b+(5 if r.random()<0.5 else 9),cw],fill=255); d.rectangle([b+14,0,b+16,cw],fill=190)
            t=AD[int(r.integers(len(AD)))]; f=yazi('fellsc',int(r.integers(20,34))); d.text((int(ch*0.43),cw/2),t,font=f,fill=255,anchor='mm')
            if r.random()<0.7: d.text((int(ch*0.83),cw/2),['I','II','III','IV','V'][int(r.integers(5))],font=yazi('fell',24),fill=240,anchor='mm')
            a=np.asarray(im.rotate(0),np.float32).T[::1]/255; a=np.rot90(np.asarray(im,np.float32)/255,1); asn=yumusak(g[y0:y0+ch,x0:x0+cw],-1.2,0.4); altin[y0:y0+ch,x0:x0+cw]=a*asn*(r.random()<0.85); hh=np.sqrt(np.clip(1-u**2*0.92,0,1))[None,:].repeat(ch,0)*6
            for b in bant[:]: q=ch-b; hh[max(0,q-10):q+4]+=1.4
            h[y0:y0+ch,x0:x0+cw]=hh; ky=np.maximum(np.abs(u)[None,:]**8,np.maximum(np.exp(-np.arange(ch)/14.),np.exp(-np.arange(ch)[::-1]/14.))[:,None]); as_=np.clip(ky*yumusak(g2[y0:y0+ch,x0:x0+cw]+g[y0:y0+ch,x0:x0+cw]*0.6,-0.6,1.2),0,1)[...,None]; R[y0:y0+ch,x0:x0+cw]=R[y0:y0+ch,x0:x0+cw]*(1-as_*0.75)+renk('#a58a62')*as_*0.75
    x0=26*cw; yy=np.arange(ch)[:,None]; sat=(np.sin(np.arange(W-x0)*2.1)+gurultu(W,3,0.6,seed=9)[:ch,x0:])*0.5; R[ch:,x0:]=renk('#b59c70')*(0.82+0.10*sat)[...,None]; h[ch:,x0:]=sat*0.5                                   # sayfa kenari
    q=R.mean(-1,keepdims=True); R=q+(R-q)*0.62; R*=(1+0.10*g+0.16*np.minimum(g2,0))[...,None]; R=kar(R,renk('#a9772c'),altin*0.92); ham('Kitaplar',srgb(np.clip(R,0,1)),normal(h+g*0.5,1.0)*0.5+0.5,(altin*0.9,0.30+0.3*altin+0.05*g))
def kadran():
    n=1024; im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); c=n/2
    for r_,w in((500,5),(470,3),(330,3)): d.ellipse([c-r_,c-r_,c+r_,c+r_],outline=255,width=w)
    for i in range(60): a=math.radians(i*6); L=18 if i%5 else 0; d.line([(c+math.sin(a)*470,c-math.cos(a)*470),(c+math.sin(a)*(470+26*(L>0 or 1)),c-math.cos(a)*(470+26))],fill=255,width=4 if i%5 else 10)
    f=yazi('fell',104)
    for i,t in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']): q=Image.new('L',(260,160),0); ImageDraw.Draw(q).text((130,80),t,font=f,fill=255,anchor='mm'); q=q.rotate(-30*i if i not in(4,5,6,7,8) else 180-30*i,expand=True,resample=Image.BICUBIC); a=math.radians(30*i); im.paste(255,(int(c+math.sin(a)*400-q.width/2),int(c-math.cos(a)*400-q.height/2)),q)
    d.text((c,c+170),'KARA KONAK',font=yazi('fellsc',46),fill=230,anchor='mm'); d.text((c,c+215),'1867',font=yazi('fell',38),fill=210,anchor='mm'); m=np.asarray(im,np.float32)/255; g=gurultu(n,n/4,2.1,seed=5); g2=gurultu(n,8,1.4,seed=6); ck=catlak(n,14,8) if False else 0
    R=kar(np.ones((n,n,3),np.float32)*renk('#c9b88f'),renk('#8a6a3c'),yumusak(g,-0.4,2)*0.6); R*=(1+0.04*g2)[...,None]; R=kar(R,renk('#120d08'),m*yumusak(g2,-2.2,-0.6)); ham('Kadran',srgb(R),None,None)
def ag():
    for k,(koseli,s) in enumerate(((True,1),(False,2),(True,3))):
        n=1024; r=tohum(400+s); im=Image.new('L',(n*2,n*2),0); d=ImageDraw.Draw(im); m=n*2
        if koseli: A=np.linspace(0.02,math.pi/2-0.02,10)+r.normal(0,0.03,10); c=(0,0); L=[m*r.uniform(0.72,1.02) for _ in A]
        else: A=np.sort(np.linspace(0,2*math.pi,18,endpoint=False)+r.normal(0,0.06,18)); c=(m/2+r.normal(0,60),m/2+r.normal(0,60)); L=[m*r.uniform(0.40,0.5) for _ in A]
        P=lambda a,q:(c[0]+math.cos(a)*q,c[1]+math.sin(a)*q)
        for a,l in zip(A,L): d.line([c,P(a,l)],fill=200,width=3)
        q=60
        while q<m*(0.98 if koseli else 0.48):
            for i in range(len(A)-(1 if koseli else 0)):
                a,b=A[i],A[(i+1)%len(A)]; b=b if b>a else b+2*math.pi
                if q>min(L[i],L[(i+1)%len(A)]) or r.random()<0.10: continue
                w=[P(a+(b-a)*t,(q+r.normal(0,2))*(1-0.13*math.sin(math.pi*t))) for t in np.linspace(0,1,9)]; d.line(w,fill=int(r.uniform(90,190)),width=2)
            q+=r.uniform(24,52)*(1+q/m*0.9)
        for _ in range(260 if koseli else 160): a=r.uniform(A[0],A[-1]); q=r.uniform(0,m*0.45); x,y=P(a,q); z=r.uniform(2,9); d.ellipse([x-z,y-z,x+z,y+z],fill=int(r.uniform(60,170)))
        a=np.asarray(im.resize((n,n),Image.LANCZOS),np.float32)/255; sis=bulanik(a,26)*0.45+bulanik(a,6)*0.25; a=np.clip(a*0.62+sis*yumusak(gurultu(n,60,1.8,seed=s),-0.5,1.5),0,0.9); ham(f'Ag_{k+1}',np.dstack([np.ones((n,n,3),np.float32)*0.52*np.array([1,0.97,0.9],np.float32),a]),png=True,klasor='Cikartma')
def leke_ciz(ad,n,f,s,renk_,png=1): a,R=f(n,s); ham(ad,np.dstack([srgb(np.clip(R if R is not None else np.ones((n,n,3),np.float32)*renk(renk_),0,1)),np.clip(a,0,1)]),png=True,klasor='Cikartma')
def cikartmalar():
    Y,X=np.mgrid[-1:1:1024j,-1:1:1024j].astype(np.float32); RR=np.hypot(X,Y)
    def su(n,s): G=gurultu(n,n/3,2.2,seed=s); m=yumusak(1-RR+G*0.16,0.12,0.42); kn=np.exp(-((1-RR+G*0.16-0.24)/0.05)**2); a=m*(0.28+0.16*yumusak(gurultu(n,40,1.8,seed=s+1),-1,2))+kn*0.42; return a*yumusak(1-np.maximum(abs(X),abs(Y)),0.0,0.12),None
    def kuf(n,s): G=gurultu(n,n/4,2.0,seed=s); q=yumusak(1-RR+G*0.3,0.05,0.8)*yumusak(gurultu(n,16,1.3,seed=s+1)+G*0.7,0.2,1.6); return q*0.9*yumusak(1-np.maximum(abs(X),abs(Y)),0.0,0.15),None
    def akinti(n,s):
        r=tohum(s); a=np.zeros((n,n),np.float32)
        for _ in range(26): x=r.normal(0.5,0.17); w=r.uniform(3,13); L=r.uniform(0.25,0.95); yy=np.arange(n)/n; xx=(np.arange(n)[None,:]-(x*n+np.cumsum(r.normal(0,0.35,n))[:,None])); a=np.maximum(a,np.exp(-(xx/w)**2)*(yumusak(L-yy,0,0.25)*r.uniform(0.3,0.9))[:,None])
        return a*0.62*yumusak(np.arange(n)/n,0.0,0.03)[:,None]*(0.75+0.25*yumusak(gurultu(n,30,1.6,seed=s),-1,1)),None
    def kan(n,s,surt=False):
        r=tohum(s); im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); 
        for _ in range(16): x,y=r.normal(n*0.5,n*(0.07 if not surt else 0.05),2); q=r.uniform(20,95); d.ellipse([x-q,y-q*r.uniform(0.6,1),x+q,y+q],fill=255)
        for _ in range(150): a=r.random()*6.283; L=n*(0.10+abs(r.normal(0,0.15))); x,y=n/2+math.cos(a)*L,n/2+math.sin(a)*L; q=max(1.5,r.exponential(6)); d.ellipse([x-q,y-q,x+q,y+q],fill=255)
        for _ in range(10): x=r.normal(n*0.5,n*0.08); y=n*0.55; L=r.uniform(0.08,0.36)*n; w=r.uniform(4,11); d.line([(x,y),(x+r.normal(0,6),y+L)],fill=255,width=int(w)); d.ellipse([x-w,y+L-w,x+w,y+L+w],fill=255)
        m=np.asarray(im,np.float32)/255; m=yumusak(bulanik(m,5)+gurultu(n,24,1.8,seed=s)*0.07,0.42,0.60)
        if surt: k=np.zeros_like(m); [np.maximum(k,np.roll(m,i*7,1)*(1-i/70),out=k) for i in range(70)]; m=np.clip(k*(0.45+0.55*yumusak(gurultu(n,(5,240) if False else 9,1.5,seed=s+2),-0.8,0.9)),0,1)
        g=yumusak(gurultu(n,70,2,seed=s+3),-1.5,1.5); R=kar(np.ones((n,n,3),np.float32)*renk('#2a0403'),renk('#120201'),g); return m*0.94,R
    def el(n,s):
        r=tohum(s); im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); c=(n*0.5,n*0.66); d.ellipse([c[0]-150,c[1]-160,c[0]+140,c[1]+150],fill=235)
        for a,L,w in((-52,300,56),(-19,455,50),(-3,490,50),(13,455,48),(30,370,42)):
            a=math.radians(a); p0=(c[0]+math.sin(a)*120,c[1]-math.cos(a)*120)
            for k,q in enumerate(np.linspace(0,1,4)): x=p0[0]+math.sin(a)*(L-120)*q; y=p0[1]-math.cos(a)*(L-120)*q; ww=w*(1-0.18*q); d.ellipse([x-ww*0.92,y-ww*1.35,x+ww*0.92,y+ww*1.35],fill=245)
        m=np.asarray(im,np.float32)/255; m=yumusak(bulanik(m,9)+gurultu(n,20,1.7,seed=s)*0.10,0.35,0.62); m*=0.5+0.5*yumusak(gurultu(n,50,1.6,seed=s+1),-0.7,0.7); k=m.copy(); [np.maximum(k,np.roll(m,i*6,0)*(0.55*(1-i/46)),out=k) for i in range(46)]; return k*0.92,np.ones((n,n,3),np.float32)*renk('#1c0302')
    def tirnak(n,s):
        r=tohum(s); a=np.zeros((n,n),np.float32); yy=np.arange(n)/n
        for i in range(4): x=0.28+i*0.14+r.normal(0,0.01); L0,L1=r.uniform(0.05,0.18),r.uniform(0.78,0.96); w=r.uniform(5,10)*(0.4+0.6*np.sin(np.pi*np.clip((yy-L0)/(L1-L0),0,1)))[:,None]+0.5; eg=(x+(yy-0.5)*0.16+0.008*np.sin(yy*9+i))*n+np.cumsum(r.normal(0,0.5,n)); a=np.maximum(a,np.exp(-((np.arange(n)[None,:]-eg[:,None])/w)**4)*((yy>L0)&(yy<L1))[:,None])
        k=np.roll(a,4,1); R=kar(np.ones((n,n,3),np.float32)*renk('#0c0705'),renk('#b9a67f'),np.clip(k-a,0,1)); return np.maximum(a,k*0.7)*0.95,R
    def catl(n,s):
        r=tohum(s); im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im)
        def dal(x,y,a,w,L):
            while L>0 and w>0.7: a+=r.normal(0,0.32); nx,ny=x+math.cos(a)*14,y+math.sin(a)*14; d.line([(x,y),(nx,ny)],fill=255,width=max(1,int(w))); x,y=nx,ny; L-=14; w*=0.988; (dal(x,y,a+r.choice([-1,1])*r.uniform(0.5,1.2),w*0.6,L*0.5) if r.random()<0.07 else None)
        dal(n*0.08,n*0.10,0.75,7,1250); dal(n*0.45,n*0.45,2.4,4,500); a=np.asarray(im,np.float32)/255; k=np.roll(a,(3,3),(0,1)); return np.maximum(a*0.95,np.clip(k-a,0,1)*0.35),kar(np.ones((n,n,3),np.float32)*renk('#0a0806'),renk('#c9bb9b'),np.clip(k-a,0,1))
    def is_(n,s): G=gurultu(n,n/3,2.1,seed=s); y=np.linspace(0,1,n)[:,None]; m=yumusak(1-np.abs(X)*1.5+G*0.22,0.05,0.9)*yumusak(y+G*0.12,0.02,0.8); return m*0.85*yumusak(1-np.maximum(abs(X),abs(Y)),0.0,0.18),None
    for ad,f,s,c in(('Leke_Su1',su,1,'#5b4526'),('Leke_Su2',su,9,'#4e3a20'),('Leke_Kuf',kuf,3,'#11140c'),('Leke_Akinti',akinti,4,'#33240f'),('Leke_Kan1',kan,5,None),('Leke_Kan2',lambda n,s:kan(n,s,True),6,None),('El_Izi',el,7,None),('Tirnak',tirnak,8,None),('Catlak',catl,11,None),('Leke_Is',is_,12,'#060505')): leke_ciz(ad,1024,f,s,c or '#000000')
    def yaziduvar(ad,sat,s,c='#1e0303',b=250):
        n=1024; r=tohum(s); im=Image.new('L',(n,n),0)
        for j,t in enumerate(sat):
            q=Image.new('L',(n,int(b*1.6)),0); f=yazi('el',b); w=ImageDraw.Draw(q).textlength(t,font=f); f=yazi('el',int(b*min(1,960/w))); ImageDraw.Draw(q).text((n/2,b*0.8),t,font=f,fill=255,anchor='mm',stroke_width=5); q=q.rotate(r.uniform(-4,4),resample=Image.BICUBIC); im.paste(255,(0,int(n/2-len(sat)*b*0.62+j*b*1.24)),q)
        m=np.asarray(im,np.float32)/255; dx=(gurultu(n,40,2,seed=s)*2.2).astype(int); y,x=np.mgrid[0:n,0:n]; m=m[y,np.clip(x+dx,0,n-1)]; k=m.copy(); ak=np.repeat(np.repeat(r.random((1,n//8)),8,1),n,0)
        for i in range(60): np.maximum(k,np.roll(m,i*4,0)*(ak>0.80)*(i<ak*70-10),out=k)
        k=yumusak(bulanik(k,1.4),0.3,0.7)*(0.72+0.28*yumusak(gurultu(n,40,1.8,seed=s+1),-1.1,0.4)); ham(ad,np.dstack([np.ones((n,n,3),np.float32)*srgb(renk(c)),k*0.93]),png=True,klasor='Cikartma')
    yaziduvar('Yazi_Igne',['iğnem','nerede'],21); yaziduvar('Yazi_Bakma',['aynaya','bakma'],22); yaziduvar('Yazi_Uyuma',['ışık sönünce','sayma'],23,'#0b0908',230)
def tebesir():
    """0-9 rakamlari yan yana (her biri genisligin onda biri): fici kapagina tebesirle yazilan yil"""
    b=256; im=Image.new('L',(b*10,b*2),0); d=ImageDraw.Draw(im); f=ImageFont.truetype(os.path.dirname(KOK)+'/Resources/Yazi/Cocuk.ttf',int(b*1.75))
    for i in range(10):
        q=Image.new('L',(b*3,b*2),0); ImageDraw.Draw(q).text((b*1.5,b*1.02),str(i),font=f,fill=255,anchor='mm'); k=q.getbbox(); q=q.crop(k); s=min((b-34)/q.width,(b*2-60)/q.height); q=q.resize((int(q.width*s),int(q.height*s)),Image.LANCZOS); im.paste(255,(i*b+(b-q.width)//2,b-q.height//2),q)
    m=np.asarray(im,np.float32)/255; n=2560; g=gurultu(n,5,1.2,seed=41)[:b*2]; g2=gurultu(n,34,1.8,seed=42)[:b*2]; x=np.arange(n)[None,:]; m=bulanik(m,2.2)*yumusak(g*0.9+g2*0.45,-1.05,0.55)+bulanik(m,16)*0.10; ham('Tebesir',np.dstack([np.ones((b*2,n,3),np.float32)*srgb(renk('#d9d5c8')),np.clip(m,0,1)*0.92]),png=True,klasor='Cikartma'); p=f'{KOK}/Cikartma/Tebesir_R.png'; Image.open(p).resize((1024,256),Image.LANCZOS).save(p,optimize=True)
def notlar():
    def kagit(n,m,s,c='#c8b48a'): g=gurultu(max(n,m),max(n,m)/3,2.1,seed=s)[:n,:m]; g2=gurultu(max(n,m),6,1.3,seed=s+1)[:n,:m]; y,x=np.mgrid[0:1:n*1j,0:1:m*1j]; ke=np.minimum(np.minimum(x,1-x)*m,np.minimum(y,1-y)*n)/n; R=np.ones((n,m,3),np.float32)*renk(c); R=kar(R,renk('#7a5426'),np.clip(yumusak(-ke+0.05+g*0.02,0,0.08)*0.75+yumusak(g,0.4,2.2)*0.4,0,1)); 
    # kagit govdesi: kat izleri
    def govde(n,m,s,c='#c8b48a'):
        g=gurultu(max(n,m),max(n,m)/3,2.1,seed=s)[:n,:m]; g2=gurultu(max(n,m),6,1.3,seed=s+1)[:n,:m]; y,x=np.mgrid[0:1:n*1j,0:1:m*1j].astype(np.float32); ke=np.minimum(np.minimum(x,1-x)*m,np.minimum(y,1-y)*n)/n; R=np.ones((n,m,3),np.float32)*renk(c); R=kar(R,renk('#7a5426'),np.clip(yumusak(-ke+0.05+g*0.02,0,0.08)*0.75+yumusak(g,0.4,2.2)*0.4,0,1)); R*=(1+0.03*g2)[...,None]
        for q in(0.333,0.666): R*=(1-0.16*np.exp(-((y-q)*n/3)**2)+0.06*np.exp(-(((y-q)*n-5)/4)**2))[...,None]
        return R
    def yaz_(ad,metin,font,b,s,c='#1a1420',c2='#c8b48a',boyut=(1024,724)):
        n,m=boyut; R=govde(n,m,s,c2); im=Image.new('L',(m,n),0); d=ImageDraw.Draw(im); f=yazi(font,b); y=70; r=tohum(s)
        for t in metin.split('\n'):
            sz='' 
            for w in t.split(' '):
                if d.textlength(sz+' '+w,font=f)>m-130: d.text((62+r.uniform(-3,3),y),sz,font=f,fill=235); y+=int(b*1.18); sz=w
                else: sz=(sz+' '+w).strip()
            d.text((62+r.uniform(-3,3),y),sz,font=f,fill=235); y+=int(b*1.18)
        k=np.asarray(im.filter(ImageFilter.GaussianBlur(0.6)),np.float32)/255*(0.72+0.28*yumusak(gurultu(max(n,m),26,1.6,seed=s+3)[:n,:m],-1,1)); R=kar(R,renk(c),k); ham(ad,srgb(np.clip(R,0,1)))
    yaz_('Not_Mektup','Evladım,\niğneyi bulamıyorum. Yakasından düşmüş. Kaç gecedir merdivenden ıslak ayak sesleri geliyor; kapımın önünde durup adımı fısıldıyor.\nBu eve son kez gel. Onu yeniden bağlayacak eller seninkiler.\nElektrikler giderse mutfaktaki anahtarı al, bodruma in.\nAdını seslenirse cevap verme.\nNinen Safiye','el',44,31)
    yaz_('Not_El','Kırmızı giyen kadın kapı eşiklerinde bekler. Demirden korkar. Uyuyanın göğsüne oturur, nefesini alır.\nDedem onu 1891 kışında, ahırda atın yelesini örerken yakalamış. Yakasına çuvaldız iğneyi saplamış.\nİğne durdukça konağa hizmet etmiş.\nİğne çıkarsa...','el',46,32)
    yaz_('Not_Daktilo','KARA KONAK\nELEKTRİK TESİSATI\n\nAna sigorta: Kazan dairesi\nYedek sigorta: Depo, üst raf\n\nKol indirilmeden sigorta takılmaz.\nFırtınada panoya dokunmayınız.','daktilo',40,33,'#15110d','#d0c19c')
    yaz_('Not_Gazete','KONAKTA KAYIP\n\nSafiye Hanım torununun evde kaybolan yakasız iğne yüzünden günlerce ağladığını söyledi. Komşular gece yarısı pencerelerde uzun saçlı bir kadın gördüklerini anlatıyor. Jandarma arama yaptı, bodrumda ıslak ayak izlerinden başka bir şey bulunamadı.','fell',42,34,'#1a1612','#bfae86')
def etiket():
    n=512; R=np.ones((n,n,3),np.float32)*renk('#b8a273'); im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); L=['TURŞU 1961','VİŞNE 1974','SİRKE','GÜL SUYU 1958','BAL','ZEHİR','SAÇ','DİŞ']
    for i,t in enumerate(L): x,y=(i%2)*256,(i//2)*128; d.rectangle([x+8,y+8,x+247,y+119],outline=230,width=4); f=yazi('fellsc',46 if len(t)<8 else 32); d.text((x+128,y+64),t,font=f,fill=240,anchor='mm')
    g=gurultu(n,60,2,seed=2); R=kar(R,renk('#6b4a20'),yumusak(g,-0.2,2)*0.6); R=kar(R,renk('#17100a'),np.asarray(im,np.float32)/255); ham('Etiketler',srgb(R))
def dunya():
    n=1024; g=gurultu(n,n/3,1.9,seed=88)[:512]; d=gurultu(n,40,1.6,seed=89)[:512]; la=np.linspace(-1,1,512)[:,None]; m=yumusak(g+0.25*d-0.25+0.5*np.abs(la)**6,-0.03,0.03); R=kar(np.ones((512,n,3),np.float32)*renk('#5e6a5a'),renk('#9a7c4a'),m); ky=np.clip(1-np.abs(bulanik(m,2)-0.5)*4,0,1); R=kar(R,renk('#2a1c10'),ky*0.8); x=np.arange(n)[None,:]; y=np.arange(512)[:,None]; iz=np.maximum((x%85<2),(y%64<2)).astype(np.float32); R=kar(R,renk('#2a1c10'),iz*0.35); R*=(0.72+0.10*d)[...,None]; ham('Dunya',srgb(np.clip(R,0,1)))
if __name__=='__main__':
    import multiprocessing as mp
    J=[tebesir,dunya,kitaplar,kadran,ag,cikartmalar,notlar,etiket]; J=[j for j in J if len(sys.argv)<2 or j.__name__ in sys.argv[1:]]; P=[mp.get_context('fork').Process(target=j) for j in J]; [p.start() for p in P]; [p.join() for p in P]; print([p.exitcode for p in P])
