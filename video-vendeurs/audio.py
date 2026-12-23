#!/usr/bin/env python3
"""Musique afro-pop (synthèse maison, libre de droits) + effets + voix. Usage : audio.py ASSETS SORTIE.wav"""
import json, subprocess, sys, wave
import numpy as np
A, OUT = sys.argv[1], sys.argv[2]
TL = json.load(open(f"{A}/timeline.json"))
SR, DUR = 48000, TL["cuts"][-1]
N = SR * DUR
rng = np.random.default_rng(7)

def add(buf, t, x, g=1.0):
    i = int(t * SR)
    if 0 <= i < len(buf):
        x = x[:len(buf) - i]
        buf[i:i + len(x)] += g * x

def tt(d): return np.arange(int(d * SR)) / SR
def freq(m): return 440 * 2 ** ((m - 69) / 12)
def marimba(m):
    t = tt(.55); f = freq(m)
    return (np.sin(2*np.pi*f*t) + .25*np.sin(2*np.pi*4*f*t)*np.exp(-t*30)) * np.exp(-t*9) * np.minimum(1, t*400)
def bass(m):
    t = tt(.34); f = freq(m)
    return (np.sin(2*np.pi*f*t) + .3*np.sin(4*np.pi*f*t)) * np.exp(-t*5) * np.minimum(1, t*200)
def kick():
    t = tt(.28)
    return np.sin(2*np.pi*(48*t + 70*(1-np.exp(-t*35))/35)) * np.exp(-t*13)
def noise(d, decay):
    t = tt(d); x = rng.standard_normal(len(t)); x = np.diff(x, prepend=0)
    return x * np.exp(-t*decay) * np.minimum(1, t*800)
def rim():
    t = tt(.09)
    return (np.sin(2*np.pi*820*t) + .5*rng.standard_normal(len(t))) * np.exp(-t*70)

music = np.zeros(N)
BEAT = 60 / 104
STEP = BEAT / 4
chords = [(48, [72, 76, 79]), (45, [72, 76, 81]), (41, [72, 77, 81]), (43, [71, 74, 79])]
for bar in range(int(DUR / (16 * STEP)) + 1):
    t0 = bar * 16 * STEP
    root, ch = chords[bar % 4]
    for s in (0, 4, 8, 12): add(music, t0 + s*STEP, kick(), .55)
    for s in (3, 6, 11, 14): add(music, t0 + s*STEP, rim(), .16)
    for s in range(16): add(music, t0 + s*STEP, noise(.07, 60), .09 if s % 4 == 2 else .045)
    for s, o in ((0, 0), (3, 0), (6, 7), (10, 0), (12, 12), (14, 7)): add(music, t0 + s*STEP, bass(root + o - 12 if o == 0 else root + o - 12), .3)
    for s, k in ((0, 0), (3, 1), (6, 2), (8, 1), (11, 2), (14, 0)): add(music, t0 + s*STEP, marimba(ch[k]), .17)

sfx = np.zeros(N)
def pop():
    t = tt(.12); return np.sin(2*np.pi*(380*t + 2600*t*t)) * np.exp(-t*28) * np.minimum(1, t*600)
def click():
    return noise(.025, 220) * .6
def check():
    a, b = marimba(84), marimba(91); x = np.zeros(int(.65*SR)); x[:len(a)] += a; add(x, .09, b); return x
def whoosh():
    t = tt(.7); x = np.convolve(rng.standard_normal(len(t)), np.ones(24)/24, "same")
    return x * np.sin(np.pi*t/.7)**3
at = lambda s, i: next(l["t0"] for l in TL["lines"] if l["s"] == s and l["i"] == i)
for c in TL["cuts"][1:-1]: add(sfx, c - .36, whoosh(), .55)
def coin():
    t = tt(.3); return (np.sin(2*np.pi*2100*t) + .6*np.sin(2*np.pi*3150*t)) * np.exp(-t*18) * np.minimum(1, t*900)
if "sfx" in TL:  # instants donnés par le projet : {"pop": [...], "click": [...], ...}
    kinds = {"pop": (pop, .28), "click": (click, .5), "check": (check, .22), "coin": (coin, .2)}
    for k, times in TL["sfx"].items():
        for t in times: add(sfx, t, kinds[k][0](), kinds[k][1])
else:
    for k in range(6): add(sfx, .25 + k*.09, pop(), .2)
    for t in (7.7, 40.7, 40.0 + .2, 45.2, 45.4, 45.7): add(sfx, t, pop(), .28)
    add(sfx, TL["cuts"][2 - 1] + 1.1, pop(), .5)
    add(sfx, TL["cuts"][2] + 2.4, click(), .7)
    for i in (1, 2, 3, 4): add(sfx, at(2, i) - .1, click(), .5); add(sfx, at(2, i) + .9, check(), .22)
    for i in (1, 2, 3): add(sfx, at(3, i) - .1, pop(), .3)
    for i in range(6): add(sfx, at(4, 1) + .15 + i*.22, pop(), .22)
    for i in range(7): add(sfx, at(5, 1) + i*.13 + .2, click(), .35)

voice = np.zeros(N)
for l in TL["lines"]:
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f"{A}/v{l['s']}_{l['i']}.wav",
        "-af", f"atempo={l['tempo']},highpass=f=80,acompressor=threshold=-20dB:ratio=3:makeup=3dB",
        "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"])
    add(voice, l["t0"], np.frombuffer(raw, np.float32))
voice *= .7 / np.percentile(np.abs(voice[np.abs(voice) > .01]), 99)

# la musique baisse sous la voix
env = np.convolve((np.abs(voice) > .02).astype(float), np.ones(int(.3*SR))/int(.3*SR), "same")
duck = 1 - .68 * np.clip(env * 3, 0, 1)
fade = np.minimum(1, np.minimum(np.arange(N)/(SR*.4), (N - np.arange(N))/(SR*1.5)))
music *= .28 / np.abs(music).max() * 1.0
mix = voice + music * duck * fade + sfx * .45
mix = np.tanh(mix * 1.05)
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32000).astype(np.int16).tobytes())
