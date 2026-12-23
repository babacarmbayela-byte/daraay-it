# Vidéo « Vendez sur Jumia » (9:16, 50 s, français)

```bash
./build.sh ASSETS sortie.mp4
```

`ASSETS` (non versionné) contient : `p1.png` à `p5.png` (`detourage.py`), `s0.png` à `s2.png`
(captures de Vendor Center), `logo.png`, les polices Poppins (`@fontsource/poppins`) et
une prise de voix `v{scène}_{ligne}.wav` par ligne de `lines.json`.
Prérequis : Python 3 + numpy, ffmpeg, Node + Playwright.

La voix actuelle est provisoire (Piper `fr_FR-tom-medium`, sans accent sénégalais).
Pour la remplacer, remplacez les WAV : `timeline.py` recale scènes et sous-titres.
