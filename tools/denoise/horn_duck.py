"""Lower steady tones (car horns) in a mono voice WAV without cutting anything.
A horn = spectral peaks that stay in the same frequency bin for >= MIN_MS.
Voice harmonics move, so they are mostly left alone. Output has the same length.
Usage: horn_duck.py in.wav out.wav [--db 10] [--min-ms 300] [--report]"""
import sys, wave, argparse, numpy as np
ap=argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--db",type=float,default=10); ap.add_argument("--min-ms",type=float,default=300)
ap.add_argument("--fmin",type=float,default=300); ap.add_argument("--fmax",type=float,default=5000)
a=ap.parse_args()
w=wave.open(a.inp); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
N=8192; H=N//4; win=np.hanning(N).astype(np.float32)
f=np.fft.rfftfreq(N,1/sr); lo,hi=np.searchsorted(f,a.fmin),np.searchsorted(f,a.fmax)
minf=int(round(a.min_ms/1000*sr/H)); g_lo=10**(-a.db/20)
CH=sr*30; pad=N*8
xp=np.concatenate([np.zeros(N,np.float32),x,np.zeros(2*N,np.float32)])
y=np.zeros(len(xp),np.float32); norm=np.zeros(len(xp),np.float32)
total_frames=0; hit=[]
for c0 in range(0,len(xp)-N,CH):
    s=max(0,c0-pad); e=min(len(xp)-N,c0+CH+pad+N)
    fr=list(range(s,e-N,H)); 
    S=np.stack([np.fft.rfft(xp[i:i+N]*win) for i in fr]); M=np.abs(S)
    band=M[:,lo:hi]; med=np.median(band,axis=1,keepdims=True)+1e-9
    pk=(band>8*med)&(band>=np.roll(band,1,1))&(band>=np.roll(band,-1,1))
    pkw=pk|np.roll(pk,1,1)|np.roll(pk,-1,1)   # allow +-1 bin wobble
    mask=np.zeros_like(pk)
    for b in range(pk.shape[1]):
        col=pkw[:,b]; t=0
        while t<len(col):
            if col[t] and pk[t,b]:
                u=t
                while u<len(col) and col[u]: u+=1
                if u-t>=minf: mask[t:u,b]=True
                t=u
            else: t+=1
    # need >=2 steady bins at once (horns have several harmonics)
    many=mask.sum(1)>=2; mask&=many[:,None]
    G=np.ones(M.shape,np.float32)
    m2=mask|np.roll(mask,1,1)|np.roll(mask,-1,1)|np.roll(mask,2,1)|np.roll(mask,-2,1)
    # smooth in time (3 frames) to avoid clicks
    m2=m2|np.roll(m2,1,0)|np.roll(m2,-1,0)
    G[:,lo:hi][m2]=g_lo
    for k,i in enumerate(fr):
        if i<c0 or i>=c0+CH: continue   # each frame belongs to one chunk
        out=np.fft.irfft(S[k]*G[k],N).astype(np.float32)
        y[i:i+N]+=out*win; norm[i:i+N]+=win*win
        if many[k]: hit.append(i-N)
res=(y/np.maximum(norm,1e-6))[N:N+len(x)]  # undo padding, same length as input
res=np.clip(res,-1,1)
o=wave.open(a.out,"wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((res*32767).astype(np.int16).tobytes()); o.close()
# report ducked moments
hit=sorted(set(int(h/sr) for h in hit if h>=0))
print("frames ducked ~",len(hit),"seconds touched; first:",[f"{h//60:02d}:{h%60:02d}" for h in hit[:40]])
