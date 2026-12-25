# -*- coding: utf-8 -*-
"""Ozgun muzikler (FluidSynth ile) + fisilti ve telefon sesi (Turkce konusma sentezi -> fisilti donusumu). python muzik.py [grup]"""
import sys,struct,subprocess,tempfile,multiprocessing as mp
from ses_temel import *
SF2='/usr/share/sounds/sf2/FluidR3_GM.sf2'; SP='/tmp/claude-0/s/221425641608/scratchpad'
def mid(P,bpm,yol):
    """P: [(program,ses 0-127,[(vurus,sure,nota,siddet)])]"""
    vl=lambda n:bytes([0x80|(n>>21&127),0x80|(n>>14&127),0x80|(n>>7&127),n&127][-(1 if n<128 else 2 if n<16384 else 3 if n<2097152 else 4):]); D=480; tr=[b'\x00\xff\x51\x03'+struct.pack('>I',int(6e7/bpm))[1:]+b'\x00\xff\x2f\x00']
    for c,(pr,v,N) in enumerate(P):
        c=c if c<9 else c+1; e=[(0,0,bytes([0xC0|c,pr])),(0,0,bytes([0xB0|c,7,v])),(0,0,bytes([0xB0|c,91,50]))]
        for b,s,n,g in N: e+=[(int(b*D),2,bytes([0x90|c,int(n),int(max(1,min(127,g)))])),(int((b+s)*D),1,bytes([0x80|c,int(n),0]))]
        e.sort(key=lambda t:(t[0],t[1])); o=b'';t=0
        for a,_,m in e: o+=vl(a-t)+m; t=a
        tr.append(o+b'\x00\xff\x2f\x00')
    open(yol,'wb').write(b'MThd'+struct.pack('>IHHH',6,1,len(tr),D)+b''.join(b'MTrk'+struct.pack('>I',len(t))+t for t in tr))
def cal(P,bpm,kuyruk=4.0,yan=0.35):
    d=tempfile.mkdtemp(); mid(P,bpm,d+'/a.mid'); subprocess.run(['fluidsynth','-ni','-q','-g','0.6','-r',str(SR),'-R','1' if yan else '0','-C','0','-F',d+'/a.wav',SF2,d+'/a.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); x,_=sf.read(d+'/a.wav'); L=max(b+s for _,_,N in P for b,s,_,_ in N)*60/bpm; n=int((L+kuyruk)*SR); return np.vstack([x,np.zeros((max(0,n-len(x)),2))])[:n]
def dongu2(P,bpm,vurus,**k):
    """iki tur calip ikincisini keser: kuyruklar bas tarafa tasar, kesintisiz"""
    Q=[(p,v,N+[(b+vurus,s,n,g) for b,s,n,g in N]) for p,v,N in P]; x=cal(Q,bpm,0.5,**k); L=int(vurus*60/bpm*SR); return x[L:2*L]
NINNI=[(69,1),(70,.5),(69,.5),(67,1),(66,2),(67,1),(69,1),(67,.5),(66,.5),(63,1),(62,3),(62,1),(66,1),(67,1),(69,2),(70,1),(72,1),(70,.5),(69,.5),(67,1),(69,3),(70,1),(69,.5),(67,.5),(66,1),(67,2),(66,1),(63,1),(66,.5),(67,.5),(63,1),(62,3)]
AKOR=[(50,54,57),(51,55,60),(50,54,57),(50,54,57),(55,58,62),(50,54,57),(48,51,55),(50,54,57),(55,58,62),(51,55,58),(48,51,55),(50,54,57)]
def ezgi(b0=0,ok=0,g=80,t=0,kes=0.95,oy=0.0):
    r=R(t); L=[];b=b0
    for n,s in NINNI: L.append((max(0,b+r.normal(0,oy)),s*kes,n+ok,g+r.normal(0,5))); b+=s
    return L
def wow(x,a=0.004,f=0.55,b=0.0012,g=6.1):
    n=len(x); T=np.arange(n)/SR; k=1+a*np.sin(2*np.pi*f*T)+b*np.sin(2*np.pi*g*T); p=np.cumsum(k); p=p/p[-1]*(n-1); return np.stack([np.interp(p,np.arange(n),x[:,c]) for c in range(x.shape[1])],1)
def kutu():
    P=[(10,110,ezgi(0,12,88,1,0.95,0.02)+[(i*3+j,0.9,AKOR[i][j%3]+12,46) for i in range(12) for j in range(3)])]; x=cal(P,84,3); yaz('Muzik_Kutusu',yanki(wow(x,0.003,0.8),1.4,0.25,stereo=True)[:len(x)],guc=-20)
def gramofon():
    N1=ezgi(0,12,92,2,0.98)+ezgi(36,12,96,3,0.98); N2=[(b,s,n-3 if (n-3)%12 in(0,2,3,6,7,9,10) else n-4,g-18) for b,s,n,g in ezgi(36,12,92,4)]; bas=[];ak=[]
    for i in range(24): a=AKOR[i%12]; bas.append((i*3,0.9,a[0]-12,84)); [ak.append((i*3+j,0.45,n+12,60)) for j in(1,2) for n in a]
    P=[(40,112,N1),(21,84,N2+[(b,s,n-12,g-20) for b,s,n,g in ezgi(0,12,90,5)]),(0,96,bas+ak),(43,90,bas),(71,60,ezgi(36,0,70,6))]; x=dongu2(P,146,72); x=x.mean(1)[:,None]; x=wow(x,0.0042,0.55,0.0016)[:,0]; x=bant(doy(x/np.abs(x).max(),2.0),260,3600,2); s=len(x)/SR; pop=np.zeros(len(x)); r=R(3); ix=r.integers(0,len(x)-50,int(s*9)); pop[ix]=r.normal(0,1,len(ix)); pop=bant(pop,600,7000)*2.2; tr=np.zeros(len(x)); per=60/78*SR
    for i in range(int(len(x)/per)): j=int(i*per); tr[j:j+3]=0.7
    yaz('Gramofon_Muzik',x/np.abs(x).max()*0.8+pop*0.5+bant(tr,500,4000)*0.8+bant(gur(s,5),900,6500)[:len(x)]*0.012,guc=-19)
def menu():
    P=[(10,86,ezgi(12,12,70,7,2.5,0.03)+ezgi(60,12,66,8,2.5,0.03)),(92,78,[(0,48,38,60),(48,48,38,60),(0,48,45,46),(48,48,45,46)]),(42,72,[(12+i*3,3,AKOR[i][0]-12 if i%2==0 else AKOR[i][1]-12,50+i%5*4) for i in range(12)]+[(60+i*3,3,AKOR[i][0]-12,56) for i in range(12)]),(52,52,[(60+i*3,3.1,n,40) for i in range(12) for n in AKOR[i][:2]]),(14,60,[(0,6,50,50),(48,6,50,54)]),(97,50,[(0,48,50,50),(48,48,50,50)])]; x=dongu2(P,69,96); yaz('Menu_Muzik',yanki(np.vstack([x,x]),3.5,0.38,2600,stereo=True)[len(x):2*len(x)],guc=-20)
def gerilim():
    r=R(4); hi=[(i*4,4.2,n,34+10*math.sin(i*0.9)) for i in range(16) for n in((86,87) if i%4<2 else (85,86,92))]; P=[(44,92,[(i*8,8.1,n,52) for i in range(8) for n in((38,39) if i%2 else (38,45))]),(48,56,hi),(43,90,[(i*8,6,26 if i%4 else 27,60) for i in range(8)]),(47,80,[(i*8+7+j*0.125,0.12,38,24+j*4) for i in range(8) for j in range(8)]),(0,60,[(3+i*8,4,r.choice((86,87,98,99,93)),44) for i in range(8)]+[(5.5+i*16,5,24,70) for i in range(4)])]; x=dongu2(P,100,64); g=bant(pembe(len(x)/SR+0.1,3),480,540,2)[:len(x)]*0.02; yaz('Gerilim',yanki(np.vstack([x+g[:,None]]*2),2.8,0.35,3000,stereo=True)[len(x):2*len(x)],guc=-22)
def kovalama():
    T_=[];O_=[];B_=[];V=[];L=[]
    for b in range(16):
        for j,(o,g) in enumerate(((0,120),(0.75,84),(1.5,104),(2,118),(2.75,88),(3,96),(3.5,110))): T_.append((b*4+o,0.3,36 if j%3 else 33,g))
        seq=(38,38,39,38,41,38,42,41) if b%4<2 else (38,39,38,44,38,43,42,39); [O_.append((b*4+j*0.5,0.28,n+(12 if b%8>5 else 0),96 if j%2==0 else 78)) for j,n in enumerate(seq)]
        if b%4==3: B_+=[(b*4+2.5,0.5,n,108) for n in(50,51,56)]+[(b*4+3.5,0.4,n,116) for n in(51,52,57)]
        V+=[(b*4,4.1,n,58+b*2.4) for n in(86+b//4,87+b//4)]; 
        if b%2==0: L.append((b*4,1.0,26,120))
    P=[(116,120,T_),(48,104,O_),(43,100,O_),(61,96,B_),(44,84,V),(0,112,L+[(b,s,n+1,g) for b,s,n,g in L]),(47,104,[(b,0.3,n+5,g) for b,_,n,g in T_[::3]])]; x=dongu2(P,152,64,yan=0); x=doy(x/np.abs(x).max(),2.2); m=np.zeros(len(x)); 
    for i in range(8): q=metal(1.2,[523,811,1277,1933,2711],0.25,i)*0.12; j=int(i*8*60/152*SR); m[j:j+len(q)]+=q[:len(m)-j]
    x=x+m[:,None]; yaz('Kovalama',yanki(np.vstack([x,x]),1.2,0.16,3500,stereo=True)[len(x):2*len(x)],guc=-16)
def vurus():
    def hit(t,ak,s=2.6,ek=1.0):
        P=[(0,127,[(1,3,n,127) for n in(21,22,24,27)]),(44,118,[(1,2.4,n,120) for n in ak]),(61,110,[(1,1.1,n-24,116) for n in ak[:3]]),(47,124,[(1,1.5,33,127)]),(48,110,[(1,1.4,n+12,118) for n in ak])]; x=cal(P,100,2.5); x=x[int(0.6*SR)-int(0.02*SR):]; n=int(3.4*SR); x=doy(x[:n]/np.abs(x[:n]).max(),2.4)*zarf(min(n,len(x)),0.001,1.6)[:,None]; T=zmn(1.1); sc=formant(girtlak(1900+500*np.sin(2*np.pi*3*T)+r_(t)*300,0.05,t,0.5,0.5),[2300,3400,4700]); sc=sc/np.abs(sc).max()*np.exp(-T/0.28); return kat((x,0,1),(sc,0,0.32*ek),(gum(1.2,150,30,0.35,t,1),0,1.1))
    r_=lambda t:R(t).random()
    for i,a in enumerate(((74,75,80,81),(70,71,76,82),(78,79,85,86),(66,67,73,74))): yaz(f'Vurus_{i+1}',yanki(hit(i+1,a),2.4,0.28,3600,stereo=True),guc=-10)
    x=yanki(hit(9,(74,75,81,82),ek=0.3),3.0,0.8,3000,stereo=True); x=x[:int(3.2*SR)][::-1]; yaz('Yukselis',x*np.linspace(0,1,len(x))[:,None]**1.4,guc=-14); P=[(8,90,[(0,3,62,70),(0.5,3,69,62),(1.0,4,74,66)]),(89,70,[(0,4,50,60),(0,4,57,50)])]; yaz('Gorev',yanki(cal(P,90,2.5),2.4,0.4,stereo=True),guc=-22); P=[(14,90,[(0,4,38,80)]),(92,90,[(0,6,38,80),(0,6,39,60)]),(0,80,[(0.05,5,26,70),(1.5,4,63,50),(1.6,4,62,46)])]; yaz('Kesif',yanki(cal(P,80,3),3.0,0.42,stereo=True),guc=-20)
    P=[(44,110,[(0,5,n,40+i*10) for i,n in enumerate((62,63,68,69,74,75))]),(48,90,[(1,4,n,70) for n in(80,81,87)])]; x=cal(P,80,2); e=np.linspace(0,1,len(x))[:,None]; yaz('Ayna_Tini',yanki(x*np.sin(np.pi*e**0.8),2.6,0.45,stereo=True),guc=-20)
def sonlar():
    mj=lambda n:{63:64,70:71,75:76,82:83,51:52,58:59,48:49,60:61}.get(n,n); A=[tuple(mj(n) for n in a) for a in AKOR]; E1=[(b,s*1.05,mj(n),g) for b,s,n,g in ezgi(6,0,66,9,1.0,0.02)]+[(b,s*1.05,mj(n)+12,g) for b,s,n,g in ezgi(42,0,72,10,1.0,0.02)]; P=[(0,104,E1+[(6+i*3+j,1.6,(A*2)[i][j]-0,46) for i in range(24) for j in range(3)]),(48,72,[(42+i*3,3.1,n,48) for i in range(12) for n in A[i]]),(53,60,[(42+i*3,3.1,A[i][2]+12,44) for i in range(12)]),(42,70,[(6+i*3,3,(A*2)[i][0]-12,50) for i in range(24)]+[(78,6,38,50)]),(10,50,[(78,3,74,50),(79.5,3,78,44),(81,4,81,40)])]; yaz('Son_Huzur',yanki(cal(P,76,5),2.6,0.32,stereo=True),guc=-19)
    P=[(10,96,ezgi(0,12,80,11,1.2,0.04)),(52,90,[(i*3,3.1,n-12,64) for i in range(12) for n in AKOR[i][:2]]+[(36,9,n,80) for n in(38,39,45)]),(43,110,[(0,36,26,70),(36,10,25,90)]),(44,80,[(18+i*3,3.1,n,40+i*7) for i in range(9) for n in(74,75,81)]),(14,90,[(0,6,38,80),(18,6,38,86),(36,8,26,110)]),(116,110,[(36,2,33,120),(39,2,33,110),(42,2,33,90)])]; x=cal(P,63,5); yaz('Son_Karanlik',yanki(wow(x,0.006,0.4),3.2,0.36,2600,stereo=True),guc=-18)
def piyano():
    r=R(21); P=[(0,110,[(0.2+i*0.11+r.uniform(0,0.05),0.5,int(n),int(r.integers(18,42))) for i,n in enumerate(r.integers(28,52,14))]),(15,90,[(0.3+i*0.17,0.9,int(n),int(r.integers(20,46))) for i,n in enumerate(sorted(r.integers(33,60,9)))])]; x=cal(P,90,2.2); s=len(x)/SR; T=zmn(s)[:len(x)]; c=bant(gur(s+0.1,3)[:len(x)],300,2800)*np.interp(T,[0,0.2,1.4,2.0],[0,0.05,0.03,0]); yaz('Piyano_Tel',yanki(wow(x/np.abs(x).max(),0.006,0.7)+c[:,None],2.2,0.3,2600,stereo=True).mean(1),guc=-20)
    x=cal([(0,127,[(0,4,n,122) for n in(22,23,25,28,30,35)]),(3,110,[(0,4,n,100) for n in(34,35,41)])],80,2.5); yaz('Piyano_Vurus',yanki(doy(x/np.abs(x).max(),1.8),2.2,0.3,2400,stereo=True).mean(1),guc=-14)
    N=ezgi(0,0,70,31,1.1,0.05)[:15]; x=cal([(3,120,N),(0,90,[(b,s,n-12,g-26) for b,s,n,g in N[::3]])],66,3.5); yaz('Piyano_Ninni',yanki(wow(x/np.abs(x).max(),0.005,0.4),2.4,0.4,2200,stereo=True).mean(1),guc=-19)
def miril():
    """hayaletin ninni mirildanmasi (dongu)"""
    bpm=58; L=int(36*60/bpm*SR); f=np.zeros(L); a=np.zeros(L); b=0
    for n,s in NINNI:
        i,j=int(b*60/bpm*SR),int((b+s)*60/bpm*SR); f[i:j]=440*2**((n-69)/12); m=j-i; a[i:j]=np.interp(np.arange(m)/m,[0,0.12,0.7,1],[0.25,1,0.75,0.2]); b+=s
    T=np.arange(L)/SR; f=np.exp(nd.gaussian_filter1d(np.log(f),SR*0.045))*(1+0.013*np.sin(2*np.pi*5.1*T)*nd.gaussian_filter1d((a>0.5).astype(float),SR*0.15)+0.006*alt(gur(L/SR+0.01,5)[:L],3)/0.01*0.01); a=nd.gaussian_filter1d(a,SR*0.03); v=formant(girtlak(f,0.012,3,0.7,0.06)+0.045*gur(L/SR+0.01,6)[:L],[330,1000,2350,3300],[80,140,220,300],[1,0.30,0.16,0.08]); v=v/np.abs(v).max()*a; y=np.r_[v,v]; yaz('Mirilti',yanki(y,3.0,0.5,2400)[L:2*L],guc=-22)
# ------------------------------------------------------------ konusma -> fisilti
_t={}
def soyle(metin,ses='fettah',hiz=0.78):
    """Piper VITS modeli dogrudan onnxruntime ile; okunus espeak-ng'den"""
    import onnxruntime as ort,glob,re
    if ses not in _t: d=glob.glob(f'{SP}/dl/tts/{ses}/vits-piper-*')[0]; m=glob.glob(d+'/*.onnx')[0]; o=ort.SessionOptions(); o.intra_op_num_threads=1; _t[ses]=(ort.InferenceSession(m,o,providers=['CPUExecutionProvider']),json.load(open(m+'.json')))
    S,J=_t[ses]; M=J['phoneme_id_map']; P=''
    for p,n in re.findall(r'([^.,?!]+)([.,?!]*)',metin): P+=subprocess.run(['espeak-ng','-v','tr','-q','--ipa',p.strip()],capture_output=True,text=True).stdout.strip().replace('\n',' ')+(n[:1] or '')+' '
    I=list(M['^'])+list(M['_']); [I.extend(list(M[c])+list(M['_'])) for c in P.strip() if c in M]; I+=list(M['$']); c=J['inference']; z=np.array([I],np.int64)
    x=S.run(None,{'input':z,'input_lengths':np.array([len(I)],np.int64),'scales':np.array([c['noise_scale']*0.9,c['length_scale']/hiz,c['noise_w']],np.float32)})[0].ravel().astype(float); x=sg.resample_poly(x,SR,J['audio']['sample_rate']); n=np.nonzero(np.abs(x)>0.01)[0]; return x[max(0,n[0]-800):n[-1]+1600]
def fisilda(x,form=1.06,t=0,p=40,deem=0.6):
    """LPC zarfini koruyup kaynagi gurultuyle degistirir (her karede enerji esitlenir, sozler anlasilir kalir); form>1: ses yolu kisalir (kadin)"""
    from scipy.linalg import solve_toeplitz
    n=int(0.024*SR); h=n//4; w=np.hanning(n); y=np.zeros(len(x)+n); e=R(t).normal(0,1,len(x)+n); xp=np.append(x[0],x[1:]-0.95*x[:-1])
    for i in range(0,len(x)-n,h):
        s=xp[i:i+n]*w; g=s@s
        if g<1e-7: continue
        q=np.correlate(s,s,'full')[n-1:n+p]; q[0]*=1.0003; a=solve_toeplitz(q[:-1],q[1:]); z=sg.lfilter([1],np.r_[1,-a],e[i:i+n])*w; z*=np.sqrt(g/(z@z+1e-12)); y[i:i+n]+=z
    y=sg.lfilter([1],[1,-deem],y[:len(x)]); y=perde(y,form) if form!=1 else y; y=ustu(y/np.abs(y).max(),300); return y/np.abs(y).max()
FIS=[('Evladım...','fahrettin'),('Yanıma gel.','fettah'),('Arkandayım.','fettah'),('İğne nerede?','fettah'),('Sakın uyuma.','fettah'),('Beni o iğneyle bağladılar.','fahrettin'),('Kapıyı açma.','fahrettin'),('Neredesin?','fettah'),('Seni görüyorum.','fahrettin'),('Saçlarımı kesti.','fettah')]
def fisilti():
    for i,(m,s) in enumerate(FIS): x=fisilda(soyle(m,s,0.84),1.05,i); yaz(f'Fisilti_{i+1}',yanki(kat((pan(x,-0.35),0,1),(pan(alt(perde(x,0.97),3500),0.7),0.06,0.22)),1.2,0.05,3800,stereo=True),guc=-20)
def rb(x,yari,form=0):
    """rubberband ile perde (yari ses)"""
    d=tempfile.mkdtemp(); sf.write(d+'/a.wav',x/np.abs(x).max()*0.8,SR); subprocess.run(['rubberband','-q','-p',str(yari),d+'/a.wav',d+'/b.wav'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); return sf.read(d+'/b.wav')[0]
def yasli(m,ses='fettah',hiz=0.74,t=0,fis=0.45):
    """titrek yasli kadin sesi"""
    x=soyle(m,ses,hiz); v=rb(x,5.0); T=np.arange(len(v))/SR; tr=1+0.028*np.sin(2*np.pi*5.4*T+2*np.sin(2*np.pi*0.7*T)); q=np.cumsum(tr); q=q/q[-1]*(len(v)-1); v=np.interp(q,np.arange(len(v)),v)*(1+0.22*np.sin(2*np.pi*5.4*T+1)); f=fisilda(x,1.0,t); f=np.interp(np.linspace(0,len(f)-1,len(v)),np.arange(len(f)),f); return v/np.abs(v).max()*(1-fis)+f/np.abs(f).max()*fis
def telefon():
    S=[(1.2,'Alo...',0),(1.0,'Evladım? Sen misin?',0),(1.5,'Ben yukarıdayım, yavrum. Odamdayım.',0.1),(1.3,'Kapıyı kilitledim ki, içeri girmesin.',0.1),(1.8,'Ama...',0.2),(1.2,'O zaten içerideymiş.',0.35),(2.0,'Evladım... arkanda.',0.8)]; L=[];t=0.5; Z=[]
    for i,(b,m,f) in enumerate(S): x=yasli(m,t=i,fis=0.3+f*0.7); L.append((x,t,0.9)); Z.append((round(t,2),m)); t+=len(x)/SR+b
    x=kat(*L); x=np.r_[x,np.zeros(int(1.5*SR))]; x=bant(doy(x,2.6),340,3000,3); n=len(x); r=R(8); pop=np.zeros(n); ix=r.integers(0,n,int(n/SR*14)); pop[ix]=r.normal(0,1,len(ix)); h=np.sin(2*np.pi*50*np.arange(n)/SR)+0.4*np.sin(2*np.pi*150*np.arange(n)/SR); yaz('Telefon_Ses',x*0.8+bant(pop,500,3000)*0.8+bant(gur(n/SR+0.1,3)[:n],400,2800)*0.02+h*0.006,guc=-17); json.dump(Z,open(U+'/telefon_zaman.json','w'),ensure_ascii=False)
    yaz('Nine_Son',yanki(yasli('Hakkını helal et, evladım. Bitti artık.',t=30,fis=0.1,hiz=0.8),1.8,0.09,3200),guc=-19); yaz('Son_Fisilti',yanki(fisilda(soyle('Teşekkür ederim evladım.','fahrettin',0.76),1.05,77),1.8,0.06,3800),guc=-18)
G=dict(piyano=piyano,kutu=kutu,gramofon=gramofon,menu=menu,gerilim=gerilim,kovalama=kovalama,vurus=vurus,sonlar=sonlar,miril=miril,fisilti=fisilti,telefon=telefon)
def _c(g):
    try: G[g](); return g,'tamam'
    except Exception as h: import traceback; return g,repr(h)[:300]+' satir '+str([t.lineno for t in traceback.extract_tb(h.__traceback__)])
if __name__=='__main__':
    with mp.Pool(4) as p:
        for g,m in p.imap_unordered(_c,sys.argv[1:] or list(G)): print(g,m)
