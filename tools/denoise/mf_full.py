"""MossFormer2_SE_48K on a long mono 48k WAV in 5-min chunks with crossfade, then mix a little raw back.
Usage: mf_full.py raw.wav out.wav [--mix-db -18]"""
import sys, wave, os, tempfile, numpy as np, argparse
from clearvoice import ClearVoice
ap=argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--mix-db",type=float,default=-18); a=ap.parse_args()
def L(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
def W(p,x):
    o=wave.open(p,"wb");o.setnchannels(1);o.setsampwidth(2);o.setframerate(48000);o.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());o.close()
x=L(a.inp); sr=48000; CH=300*sr; OV=2*sr
cv=ClearVoice(task='speech_enhancement', model_names=['MossFormer2_SE_48K'])
y=np.zeros_like(x); wsum=np.zeros_like(x); td=tempfile.mkdtemp()
for s in range(0,len(x),CH):
    e=min(len(x),s+CH+OV); seg=x[s:e]
    if np.max(np.abs(seg))<1e-4: continue
    p=os.path.join(td,"c.wav"); W(p,seg); out=cv(input_path=p, online_write=False); q=os.path.join(td,"o.wav"); cv.write(out,output_path=q)
    o=L(q); o=np.pad(o,(0,max(0,len(seg)-len(o))))[:len(seg)]
    wgt=np.ones(len(seg),np.float32)
    if s>0: wgt[:OV]=np.linspace(0,1,OV)
    if e<len(x): wgt[-OV:]=np.minimum(wgt[-OV:],np.linspace(1,0,OV))
    y[s:e]+=o*wgt; wsum[s:e]+=wgt
    print("done", s//sr, "s", flush=True)
y=y/np.maximum(wsum,1e-6)
y=y+x*(10**(a.mix_db/20))
W(a.out,y); print("len in",len(x),"out",len(y))
