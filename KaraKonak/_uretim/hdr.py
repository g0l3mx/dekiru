import sys,os,numpy as np
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
def oku(f):
    """Radiance .hdr (RLE) okuyucu"""
    d=open(f,'rb').read(); i=d.index(b'\n\n')+2; j=d.index(b'\n',i); s=d[i:j].split(); H,W=int(s[1]),int(s[3]); p=j+1; o=np.zeros((H,W,4),np.uint8)
    for y in range(H):
        assert d[p]==2 and d[p+1]==2; p+=4
        for c in range(4):
            x=0; L=o[y,:,c]
            while x<W:
                n=d[p]; p+=1
                if n>128: L[x:x+n-128]=d[p]; p+=1; x+=n-128
                else: L[x:x+n]=np.frombuffer(d,np.uint8,n,p); p+=n; x+=n
    e=o[...,3].astype(int); return o[...,:3].astype(np.float32)*np.ldexp(1.0,e-136)[...,None].astype(np.float32)
def yaz(f,a):
    H,W,_=a.shape; m=a.max(2); fr,ex=np.frexp(m); k=np.where(m>1e-32,fr*256/np.maximum(m,1e-32),0); q=np.zeros((H,W,4),np.uint8); q[...,:3]=np.clip(a*k[...,None],0,255); q[...,3]=np.where(m>1e-32,ex+128,0); b=bytearray(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n'+f'-Y {H} +X {W}\n'.encode())
    for y in range(H):
        b+=bytes((2,2,W>>8,W&255))
        for c in range(4):
            L=q[y,:,c]; x=0; dg=np.flatnonzero(np.diff(L))+1; S=np.r_[0,dg,W]
            lit=bytearray()
            for a0,a1 in zip(S[:-1],S[1:]):
                n=a1-a0
                if n>=4:
                    while lit: b.append(min(128,len(lit))); b+=lit[:128]; lit=lit[128:]
                    while n>0: t=min(127,n); b+=bytes((128+t,int(L[a0]))); n-=t
                else: lit+=bytes(L[a0:a1])
            while lit: b.append(min(128,len(lit))); b+=lit[:128]; lit=lit[128:]
    open(f,'wb').write(b)
if __name__=='__main__':
    from PIL import Image; S=[]
    for f in sys.argv[2:]:
        a=oku(f); print(f.split('/')[-2],a.shape,'ort',a.mean((0,1)),'max',a.max(),'ust yari',a[:a.shape[0]//2].mean()); b=a[:1024//1*2,:][::4,::4]; b=b/np.percentile(b,99)*0.8; S.append(np.clip(b,0,1)**(1/2.2))
    Image.fromarray((np.vstack(S)*255).astype(np.uint8)).resize((1200,600*len(S)),Image.LANCZOS).save(sys.argv[1],quality=85)
