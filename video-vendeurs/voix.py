#!/usr/bin/env python3
"""Génère les prises v{scène}_{ligne}.wav (edge-tts). Usage : voix.py ASSETS [VOIX]"""
import asyncio, json, os, subprocess, sys
import edge_tts
A = sys.argv[1]
PROJ = os.environ.get("PROJET") or os.path.dirname(os.path.abspath(__file__))
VOICE = sys.argv[2] if len(sys.argv) > 2 else "fr-FR-RemyMultilingualNeural"
# graphies pour le moteur seulement, les sous-titres gardent l'orthographe normale
SAY = {"Wave": "Wéïve", "14": "quatorze"}

async def main():
    lines = json.load(open(os.path.join(PROJ, "lines.json")))
    for s, scene in enumerate(lines):
        for i, text in enumerate(scene):
            for a, b in SAY.items():
                text = text.replace(a, b)
            mp3 = f"{A}/v{s}_{i}.mp3"
            await edge_tts.Communicate(text, VOICE, rate="+6%", proxy=os.environ.get("HTTPS_PROXY")).save(mp3)
            trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", f"{trim},{trim}",
                            f"{A}/v{s}_{i}.wav"], check=True)
            os.remove(mp3)
asyncio.run(main())
