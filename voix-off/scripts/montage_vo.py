#!/usr/bin/env python3
"""Recale une voix off découpée en 7 segments sur les 7 scènes de la vidéo
Jumia Incubation J1 « Bienvenue » (9:16, 75 s), puis mixe voix + musique.

Usage :
    python3 montage_vo.py --video VIDEO.mp4 --segments DOSSIER_SEG SORTIE.mp4

DOSSIER_SEG doit contenir v0.wav … v6.wav (une prise par scène, dans l'ordre
du script wolof). La musique est reprise de la piste audio de VIDEO.mp4.
"""
import argparse
import os
import subprocess
import sys

TEMPO = 1.06   # accélération légère de la voix
LEAD = 0.35    # silence avant chaque segment de voix (s)
TAIL = 0.5     # marge après chaque segment de voix (s)
VCUTS = [0, 11, 24, 44, 56, 63, 71, 75]  # coupes de scène dans la vidéo source (s)
N = len(VCUTS) - 1


def dur(f):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--video", required=True, help="vidéo source 9:16 (75 s, avec musique)")
    p.add_argument("--segments", required=True, help="dossier contenant v0.wav … v6.wav")
    p.add_argument("--dry-run", action="store_true", help="affiche le plan et la commande sans encoder")
    p.add_argument("output", help="fichier MP4 de sortie")
    args = p.parse_args()

    segs = [os.path.join(args.segments, f"v{i}.wav") for i in range(N)]
    missing = [s for s in [args.video] + segs if not os.path.isfile(s)]
    if missing:
        sys.exit("Fichier(s) introuvable(s) : " + ", ".join(missing))

    vd = [dur(s) / TEMPO for s in segs]
    fc = []
    t = 0
    starts = []
    secs = []
    for i in range(N):
        a, b = VCUTS[i], VCUTS[i + 1]
        L = b - a
        T = max(L, vd[i] + LEAD + TAIL)      # durée finale de la scène
        f = min(T / L, 1.2)                  # ralenti max 1,2x
        hold = T - L * f                     # le reste en arrêt sur image
        m = a + 0.65 * L                     # point de gel dans la scène
        fc.append(
            f"[0:v]trim={a}:{m:.3f},setpts=(PTS-STARTPTS)*{f:.4f},fps=30,"
            f"tpad=stop_mode=clone:stop_duration={hold:.3f}[p{i}];"
            f"[0:v]trim={m:.3f}:{b},setpts=(PTS-STARTPTS)*{f:.4f},fps=30[q{i}];"
            f"[p{i}][q{i}]concat=n=2:v=1:a=0[s{i}]")
        starts.append(t + LEAD)
        secs.append((t, T, f, hold))
        t += T
    total = t
    fc.append("".join(f"[s{i}]" for i in range(N)) + f"concat=n={N}:v=1:a=0,format=yuv420p[vout]")

    # Voix : chaîne de traitement sur chaque segment, puis placement dans sa scène
    chain = (f"atempo={TEMPO},equalizer=f=120:t=q:w=1:g=1.5,equalizer=f=250:t=q:w=1.2:g=-2.5,"
             "equalizer=f=3200:t=q:w=1:g=2.5,treble=g=2:f=9000,deesser=i=0.4:m=0.5:f=0.5,"
             "acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=3dB:knee=4")
    for i in range(N):
        fc.append(f"[{i + 1}:a]{chain},aresample=48000,adelay={int(starts[i] * 1000)}:all=1[a{i}]")
    fc.append("".join(f"[a{i}]" for i in range(N)) +
              f"amix=inputs={N}:normalize=0,apad,atrim=0:{total:.3f},"
              "loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000,aformat=channel_layouts=stereo,asplit[vsc][voice]")

    # Musique : 0-71 s, puis boucle 11-71 s pour remplir, outro 71-75 s à la fin
    mi = N + 1
    mainlen = secs[-1][0] + 0.5
    fc.append(
        f"[{mi}:a]atrim=0:71,asetpts=N/SR/TB[m1];[{mi}:a]atrim=11:71,asetpts=N/SR/TB[m2];"
        f"[m1][m2]acrossfade=d=1.5[mm];[mm]atrim=0:{mainlen:.3f}[mmain];"
        f"[{mi}:a]atrim=70.5:75,asetpts=N/SR/TB[mout];[mmain][mout]acrossfade=d=0.5,apad,atrim=0:{total:.3f},"
        f"afade=t=out:st={total - 1.2:.3f}:d=1.2,volume=-4dB,aformat=sample_rates=48000:channel_layouts=stereo[music]")
    fc.append("[music][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350:makeup=1[duck]")
    fc.append("[duck][voice]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0[aout]")

    cmd = (["ffmpeg", "-v", "error", "-y", "-i", args.video]
           + sum([["-i", s] for s in segs], [])
           + ["-i", args.video,
              "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
              "-c:v", "libx264", "-preset", "medium", "-crf", "18",
              "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", args.output])

    for i, s in enumerate(secs):
        print("scène %d : début=%.2f durée=%.2f ralenti=%.2f gel=%.2f" % ((i + 1,) + s))
    print("durée totale", round(total, 2))
    if args.dry_run:
        print(" ".join(cmd))
        return
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
