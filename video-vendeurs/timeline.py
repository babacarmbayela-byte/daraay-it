#!/usr/bin/env python3
"""Place chaque réplique dans sa scène. Usage : timeline.py ASSETS"""
import json, os, subprocess, sys
A = sys.argv[1]
here = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
cfg = os.path.join(here, "projet.json")
cfg = json.load(open(cfg)) if os.path.exists(cfg) else {}
lines = json.load(open(os.path.join(here, "lines.json")))
CUTS = cfg.get("cuts", [0, 6.6, 11, 26, 35, 40, 45, 50])
out = {"cuts": CUTS, "lines": []}
if "sfx" in cfg: out["sfx"] = cfg["sfx"]
for s, scene in enumerate(lines):
    d = [float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
         "format=duration", "-of", "csv=p=0", f"{A}/v{s}_{i}.wav"])) for i in range(len(scene))]
    room = CUTS[s + 1] - CUTS[s] - 0.45
    tempo = max(1.0, sum(d) / (room - 0.06 * (len(d) - 1)))
    d = [x / tempo for x in d]
    gap = min(0.55, max(0.04, (room - sum(d)) / max(1, len(d))))
    t = CUTS[s] + 0.25
    for i, (txt, x) in enumerate(zip(scene, d)):
        out["lines"].append({"s": s, "i": i, "text": txt, "t0": round(t, 3), "t1": round(t + x, 3), "tempo": round(tempo, 3)})
        t += x + gap
    print(f"scène {s+1}: tempo x{tempo:.2f}, fin voix {t-gap:.2f}/{CUTS[s+1]}")
json.dump(out, open(f"{A}/timeline.json", "w"), ensure_ascii=False, indent=1)
open(f"{A}/timeline.js", "w").write("window.TL=" + json.dumps(out, ensure_ascii=False) + ";")

def ts(v):
    ms = round(v * 1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
open(f"{A}/sous-titres.srt", "w").write("".join(
    f"{n}\n{ts(l['t0'])} --> {ts(l['t1'])}\n{l['text']}\n\n" for n, l in enumerate(out["lines"], 1)))
