# Vidéo « Vendez sur Jumia » (9:16, 50 s, français)

```bash
./build.sh ASSETS sortie.mp4
```

`ASSETS` (non versionné) contient : `p1.png` à `p5.png` (`detourage.py`), `s0.png` à `s2.png`
(captures de Vendor Center), `logo.png`, les polices Poppins (`@fontsource/poppins`) et
une prise de voix `v{scène}_{ligne}.wav` par ligne de `lines.json` (`voix.py`, paquet `edge-tts`).
Prérequis : Python 3 + numpy, ffmpeg, Node + Playwright.

La voix actuelle est `fr-FR-RemyMultilingualNeural` (sans accent sénégalais).
Pour un enregistrement humain, remplacez les WAV : `timeline.py` recale scènes et sous-titres.
