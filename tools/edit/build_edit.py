#!/usr/bin/env python3
"""Brimlo rough-cut builder: raw OBS recording -> FCPXML timeline for DaVinci Resolve.

Used by /edit-video. Cuts ONLY where the voice track is really silent.

  python3 -I tools/edit/build_edit.py prep  "<raw.mov>" --name <slug>
      -> PCM voice copy + game audio .m4a next to the raw file, silence map in tools/edit/out/<slug>/
  python3 -I tools/edit/build_edit.py build --name <slug> --plan tools/edit/out/<slug>/plan.json
      -> tools/edit/out/<slug>/<slug>-edit.fcpxml + import.lua + check.lua

plan.json:
  {"keep": [[8.2, 404.5], [414.3, 4198.6]],      # raw seconds, every edge inside real voice silence
   "cuts": [[405.9, 414.3]],                      # small removals inside keep ranges (retakes, stuck words, unneeded lines)
   "markers": [[414.3, "Check: repeated line removed"]],  # raw seconds of a keep start -> timeline marker
   "min_gap": 3.0, "pad": 0.5}                    # pauses >= min_gap s become 2*pad s
"""
import argparse, json, os, re, subprocess, sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd)}\n{r.stderr[-1500:]}")
    return r


def probe(path):
    j = json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    num, den = map(int, v["r_frame_rate"].split("/"))
    return {"fps": round(num / den), "w": v["width"], "h": v["height"],
            "duration": float(j["format"]["duration"]), "streams": j["streams"],
            "audio": sum(1 for s in j["streams"] if s["codec_type"] == "audio")}


def silences(path, stream, noise="-50dB", d="0.5"):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-map", f"0:a:{stream}",
                        "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"],
                       capture_output=True, text=True)
    out, st = [], None
    for m in re.finditer(r"silence_(start|end): ([0-9.]+)", r.stderr):
        if m.group(1) == "start":
            st = float(m.group(2))
        elif st is not None:
            out.append((st, float(m.group(2)))); st = None
    return out, st


def prep(a):
    raw = os.path.abspath(a.raw)
    info = probe(raw)
    if info["audio"] < 2:
        sys.exit("Need 2 audio tracks (voice + game). Check the OBS track setup.")
    d = OUT / a.name; d.mkdir(parents=True, exist_ok=True)
    # which track is the voice? the one with much more silence
    sil = {}
    for t in (0, 1):
        s, _ = silences(raw, t, d="1")
        sil[t] = sum(e - b for b, e in s)
    voice = max(sil, key=sil.get)
    game = 1 - voice
    print(f"voice = track {voice + 1} ({sil[voice]/60:.0f} min silent), game = track {game + 1}")
    base = Path(raw).with_name(a.name)
    # AAC game track -> .m4a copy; PCM game track (OBS setting since 22 Dec 2026) -> 16-bit .wav (m4a cannot hold PCM)
    pcm = any(x["codec_type"] == "audio" and x["codec_name"].startswith("pcm") for x in info["streams"])
    vmov, gm4a = f"{base}-voice.mov", f"{base}-game.{'wav' if pcm else 'm4a'}"
    # PCM voice: an AAC voice source made Resolve swap A1/A2 (3 Nov 2026)
    if a.reuse_voice and os.path.exists(vmov) and abs(probe(vmov)["duration"] - info["duration"]) < 0.5:
        print("voice copy: already made, reusing it")
    else:
        sh(["ffmpeg", "-v", "error", "-y", "-i", raw, "-map", "0:v:0", "-map", f"0:a:{voice}",
            "-c:v", "copy", "-c:a", "pcm_s16le", vmov])
    sh(["ffmpeg", "-v", "error", "-y", "-i", raw, "-map", f"0:a:{game}",
        "-c:a", "pcm_s16le" if pcm else "copy", gm4a])
    info.pop("streams")
    s, open_start = silences(vmov, 0)
    if open_start is not None:
        s.append((open_start, info["duration"]))
    (d / "silences.json").write_text(json.dumps(s))
    info.update(raw=raw, voice_mov=vmov, game_m4a=gm4a)
    (d / "media.json").write_text(json.dumps(info, indent=1))
    print(f"ok: {vmov}\n    {gm4a}\n    {len(s)} pauses >= 0.5 s -> {d}/silences.json")


def url(p):
    from urllib.parse import quote
    return "file://" + quote(p)


def build(a):
    d = OUT / a.name
    media = json.loads((d / "media.json").read_text())
    sil = json.loads((d / "silences.json").read_text())
    plan = json.loads(Path(a.plan).read_text())
    fps, min_gap, pad = media["fps"], plan.get("min_gap", 3.0), plan.get("pad", 0.5)

    keeps = []
    for a0, b0 in plan["keep"]:
        cur = a0
        for s, e in sil:
            if e - s < min_gap: continue
            cs, ce = s + pad, e - pad
            if cs <= a0 or ce >= b0: continue
            if cs > cur: keeps.append((cur, cs))
            cur = ce
        keeps.append((cur, b0))
    # small cuts inside the keep ranges: retakes, stuck words, unneeded sentences (from the sentence pass)
    for c0, c1 in sorted(plan.get("cuts", [])):
        nxt = []
        for x0, x1 in keeps:
            if c1 <= x0 or c0 >= x1:
                nxt.append((x0, x1))
                continue
            if c0 > x0: nxt.append((x0, c0))
            if c1 < x1: nxt.append((c1, x1))
        keeps = nxt
    fr = lambda t: int(round(t * fps))
    clips =[(fr(x), fr(y)) for x, y in keeps if fr(y) - fr(x) >= max(6, fps // 5)]
    total = sum(y - x for x, y in clips)

    T = lambda n: f"{n}/{fps}s"
    dur = fr(media["duration"])
    fmt = f"FFVideoFormat{media['h']}p{fps}"
    x = [f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.9">
 <resources>
  <format id="r1" name="{fmt}" frameDuration="1/{fps}s" width="{media['w']}" height="{media['h']}"/>
  <asset id="r2" name="{Path(media['voice_mov']).stem}" start="0s" duration="{T(dur)}" hasVideo="1" hasAudio="1" format="r1" audioSources="1" audioChannels="2" audioRate="48000">
   <media-rep kind="original-media" src="{url(media['voice_mov'])}"/>
  </asset>
  <asset id="r3" name="{Path(media['game_m4a']).stem}" start="0s" duration="{T(dur)}" hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000">
   <media-rep kind="original-media" src="{url(media['game_m4a'])}"/>
  </asset>
 </resources>
 <library>
  <event name="{a.name}">
   <project name="{a.name} - edit">
    <sequence format="r1" duration="{T(total)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k">
     <spine>''']
    off, starts = 0, {}
    for s0, e0 in clips:
        x.append(f'      <asset-clip ref="r2" offset="{T(off)}" start="{T(s0)}" duration="{T(e0 - s0)}" format="r1" tcFormat="NDF">')
        x.append(f'       <asset-clip ref="r3" lane="-1" offset="{T(s0)}" start="{T(s0)}" duration="{T(e0 - s0)}"/>')
        x.append('      </asset-clip>')
        starts[s0] = off
        off += e0 - s0
    x.append('     </spine>\n    </sequence>\n   </project>\n  </event>\n </library>\n</fcpxml>\n')
    xml = d / f"{a.name}-edit.fcpxml"
    xml.write_text("\n".join(x))

    marks = []
    for t, note in plan.get("markers", []):
        f = fr(t)
        near = min(starts, key=lambda s: abs(s - f))  # marker sits at the clip that starts there
        marks.append(f'tl:AddMarker({starts[near]}, "Yellow", {json.dumps(note)}, "", 1)')
    tlname = f"{a.name} - edit"
    (d / "import.lua").write_text(f'''local project = resolve:GetProjectManager():GetCurrentProject()
local mp = project:GetMediaPool()
local tl = mp:ImportTimelineFromFile({json.dumps(str(xml))}, {{timelineName = {json.dumps(tlname)}, importSourceClips = true}})
if not tl then print("IMPORT FAILED") return end
project:SetCurrentTimeline(tl)
{chr(10).join(marks)}
print("timeline: " .. tl:GetName() .. "  frames " .. (tl:GetEndFrame() - tl:GetStartFrame()) .. " (expected {total})")
''')
    vname, gname = Path(media["voice_mov"]).name, Path(media["game_m4a"]).name
    (d / "check.lua").write_text(f'''local tl = resolve:GetProjectManager():GetCurrentProject():GetCurrentTimeline()
local v, a1, a2 = tl:GetItemListInTrack("video", 1), tl:GetItemListInTrack("audio", 1), tl:GetItemListInTrack("audio", 2)
local bad = 0
for i = 1, #v do
  local x, y, z = v[i], a1[i], a2[i]
  if not y or not z then bad = bad + 1 print("missing audio at clip " .. i)
  else
    if y:GetName() ~= "{vname}" or z:GetName() ~= "{gname}" then bad = bad + 1 print("track swap at clip " .. i) end
    if x:GetStart() ~= y:GetStart() or x:GetStart() ~= z:GetStart() or x:GetLeftOffset() ~= z:GetLeftOffset() or x:GetLeftOffset() ~= y:GetLeftOffset() then bad = bad + 1 print("out of sync at clip " .. i) end
  end
end
print("CHECK: V1 " .. #v .. " A1 " .. #a1 .. " A2 " .. #a2 .. " (expected {len(clips)}) problems " .. bad)
''')
    print(f"{len(clips)} clips, {total / fps / 60:.1f} min (raw {media['duration'] / 60:.1f} min)")
    print(f"Resolve Console: dofile('{d}/import.lua') then dofile('{d}/check.lua')")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("prep"); a.add_argument("raw"); a.add_argument("--name", required=True)
    a.add_argument("--reuse-voice", action="store_true")
    b = sub.add_parser("build"); b.add_argument("--name", required=True); b.add_argument("--plan", required=True)
    args = p.parse_args()
    prep(args) if args.cmd == "prep" else build(args)
