"""Cut a (cleaned) voice WAV with the same cuts as a DaVinci timeline (FCPXML export).
Usage: assemble_from_fcpxml.py Info.fcpxml voice.wav out.wav [--fade-ms 3]
Voice WAV = mono 48k, same file as the clips' source (source time = file time).
Output = stereo 48k 16-bit, the length of the timeline. No gain is applied."""
import sys, wave, argparse
import numpy as np
import xml.etree.ElementTree as ET
from fractions import Fraction as F

ap = argparse.ArgumentParser()
ap.add_argument("xml"); ap.add_argument("wav"); ap.add_argument("out")
ap.add_argument("--fade-ms", type=float, default=3)
a = ap.parse_args()
SR = 48000

def fr(s):
    s = s.rstrip("s"); n, _, d = s.partition("/"); return F(int(n), int(d or 1))

w = wave.open(a.wav); assert w.getframerate() == SR and w.getnchannels() == 1
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

spine = ET.parse(a.xml).getroot().find(".//spine")
items = [(fr(c.get("offset")), fr(c.get("start")), fr(c.get("duration"))) for c in spine]
total = max(o + d for o, _, d in items)
y = np.zeros(int(round(float(total) * SR)), np.float32)
fade = int(a.fade_ms / 1000 * SR)
for off, st, du in items:
    o = int(round(float(off) * SR)); s = int(round(float(st) * SR)); n = int(round(float(du) * SR))
    seg = x[s:s + n].copy()
    if len(seg) < n: seg = np.pad(seg, (0, n - len(seg)))
    if fade and n > 2 * fade:
        r = np.linspace(0, 1, fade, dtype=np.float32); seg[:fade] *= r; seg[-fade:] *= r[::-1]
    y[o:o + n] = seg[:len(y) - o]
peak = float(np.max(np.abs(y)))
print("clips", len(items), "length s", len(y) / SR, "peak dBFS", 20 * np.log10(max(peak, 1e-9)))
if peak > 0.99: y = y * (0.99 / peak); print("scaled down to avoid clipping")
st16 = (np.clip(y, -1, 1) * 32767).astype(np.int16)
o = wave.open(a.out, "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes(np.stack([st16, st16], 1).tobytes()); o.close()
