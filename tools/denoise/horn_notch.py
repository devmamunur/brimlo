"""Remove car horns that sit UNDER the voice: thin, perfectly flat tones (a voice bends, a horn does not).
Tones on the voice's own harmonics are skipped. Only the narrow line is lowered to the level around it. Same length, no lag.
Usage: horn_notch.py in.wav out.wav [--fmin 1500] [--min-s 0.12] [--dev 0.3] [--passes 3]   (mono 48k 16-bit)"""
import sys,wave,argparse,numpy as np
from multiprocessing import Pool
from scipy.ndimage import median_filter
ap=argparse.ArgumentParser();ap.add_argument("inp");ap.add_argument("out")
ap.add_argument("--fmin",type=float,default=1500);ap.add_argument("--fmax",type=float,default=6000)
ap.add_argument("--min-s",type=float,default=.12);ap.add_argument("--dev",type=float,default=.3);ap.add_argument("--passes",type=int,default=3)
SR=48000;N=4096;H=512;WIN=np.sqrt(np.hanning(N+1)[:-1]).astype(np.float32)
GRID=np.exp(np.arange(np.log(75),np.log(480),.004)); NH=np.maximum(3,np.minimum(12,(1400/GRID).astype(int)))
def pitch(S):
    """voice pitch per frame from the strong low part (< 1.4 kHz), 0 = no voice"""
    A=np.sqrt(np.abs(S[:,:int(1700*N/SR)])); sc=np.zeros((len(A),len(GRID)),np.float32)
    at=lambda f:A[:,np.clip(np.round(f*N/SR).astype(int),0,A.shape[1]-1)]
    for h in range(1,13):
        on=(h<=NH); sc+=np.where(on,at(h*GRID)-at((h-.5)*GRID),0)
    sc/=np.sqrt(NH); f0=GRID[sc.argmax(1)].copy(); L=np.log(np.abs(S[:,:A.shape[1]])+1e-7)
    for i in range(len(f0)):
        if A[i].max()<.1: f0[i]=0;continue
        for _ in range(2):   # refine with the exact peak places
            h=np.arange(1,int(1400/f0[i])+1);c=np.clip(np.round(h*f0[i]*N/SR).astype(int),2,A.shape[1]-3)
            c=c+np.argmax(np.stack([L[i,c-1],L[i,c],L[i,c+1]]),0)-1; x,y,z=L[i,c-1],L[i,c],L[i,c+1]; q=x-2*y+z
            ok=q<0; fp=(c+np.where(ok,.5*(x-z)/np.where(ok,q,-1),0))*SR/N; w=np.exp(y)*ok
            if w.sum()>0: f0[i]=(w*h*fp).sum()/((w*h*h).sum()+1e-12)
    return f0
def one(s,a,f0=None):
    fr=np.lib.stride_tricks.sliding_window_view(s,N)[::H]; S=np.fft.rfft(fr*WIN,axis=1); M=20*np.log10(np.abs(S)+1e-6)
    f0=pitch(S) if f0 is None else f0
    lo,hi=int(a.fmin*N/SR),int(a.fmax*N/SR); B=M[:,lo-1:hi+1]; loc=np.zeros(B.shape,bool)
    base=median_filter(M[:,lo-1:hi+1],size=(1,25))
    loc[:,1:-1]=(B[:,1:-1]>B[:,:-2])&(B[:,1:-1]>=B[:,2:])&(B[:,1:-1]>base[:,1:-1]+9)&(B[:,1:-1]>-38)
    act=[];done=[]
    for t in range(len(B)):
        pk=np.where(loc[t])[0]; new=[]; free=np.ones(len(pk),bool)
        if len(pk):
            x,y,z=B[t,pk-1],B[t,pk],B[t,pk+1]; fp=pk+.5*(x-z)/(x-2*y+z-1e-9)+lo-1
        for tr in act:
            if len(pk):
                d=np.where(free,abs(fp-tr['f']),9e9); j=int(np.argmin(d))
                if d[j]<max(.35,.003*tr['f']):
                    free[j]=False;tr['F'].append(fp[j]);tr['T'].append(t);tr['f']=.8*tr['f']+.2*fp[j];new.append(tr);continue
            (new if t-tr['T'][-1]<=3 else done).append(tr)
        for j in np.where(free)[0]: new.append({'f':fp[j],'F':[fp[j]],'T':[t]})
        act=new
    G=np.ones(M.shape,np.float32);ev=[]
    for tr in done+act:
        F=np.array(tr['F']);T=tr['T'];d=(T[-1]-T[0])*H/SR
        if d<a.min_s or len(T)<.75*(T[-1]-T[0]+1): continue
        f=np.median(F);q=max(2,len(F)//4)
        if np.std(F)/f*100>a.dev or abs(F[-q:].mean()-F[:q].mean())/f*100>1.6*a.dev: continue
        v=f0[T]; r=F*SR/N/np.maximum(v,1); mine=(v>0)&(abs(r-np.round(r))<.12)
        if mine.mean()>.5: continue      # on the voice's own harmonic -> leave it
        c=int(round(f)); t0,t1=max(0,T[0]-5),min(len(G),T[-1]+6)
        ref=np.minimum(M[t0:t1,max(0,c-7):c-3].mean(1),M[t0:t1,c+4:c+8].mean(1))[:,None]
        b=slice(c-3,c+4); G[t0:t1,b]=np.minimum(G[t0:t1,b],10**(np.minimum(0,ref-M[t0:t1,b])/20)); ev.append((T[0]*H/SR,d,f*SR/N))
    y=np.zeros(len(s),np.float32);nm=np.zeros(len(s),np.float32)
    o=np.fft.irfft(S*G,N,axis=1).astype(np.float32)*WIN
    for k in range(len(o)): y[k*H:k*H+N]+=o[k];nm[k*H:k*H+N]+=WIN**2
    return y/np.maximum(nm,1e-6),ev,f0
def job(z):
    s,a=z;E=[];f0=None
    for p in range(a.passes):
        s,ev,f0=one(s,a,f0);E+=ev
    return s,E
if __name__=="__main__":
    a=ap.parse_args();w=wave.open(a.inp);assert w.getframerate()==SR and w.getnchannels()==1
    x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    CH=SR*30;PD=H*200;X=np.concatenate([np.zeros(PD,np.float32),x,np.zeros(PD+CH+N,np.float32)])
    st=list(range(0,len(x),CH));out=np.zeros(len(x)+CH,np.float32);A=[]
    with Pool(6) as p:
        for c,(s,E) in zip(st,p.imap(job,((X[c:c+CH+2*PD],a) for c in st))):
            out[c:c+CH]=s[PD:PD+CH]; A+=[(c/SR+t-PD/SR,d,f) for t,d,f in E if PD/SR<=t<(PD+CH)/SR]
    out=np.clip(out[:len(x)],-1,1);o=wave.open(a.out,"wb");o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((out*32767).astype(np.int16).tobytes());o.close()
    r=x-out;print(len(A),"flat tones lowered | same length",len(out)==len(x),"| removed vs voice dB",round(float(10*np.log10((r**2).mean()/(x**2).mean())),1))
    b={}
    for t,d,f in A:b.setdefault(int(t),[]).append(round(f))
    top=sorted(b.items(),key=lambda k:-len(k[1]))[:25];print("strongest seconds:",[(f"{t//60}:{t%60:02d}",sorted(f)[:6]) for t,f in top])
