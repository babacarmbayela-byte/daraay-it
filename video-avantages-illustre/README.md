# Vidéo « 5 avantages », version illustrée (9:16, 45 s)

Anime les 7 planches illustrées (non versionnées). Mêmes outils que `../video-vendeurs`.

```bash
python3 elements.py PLANCHES ASSETS big-lama.pt   # torch<2.9, opencv, scipy ; poids : github.com/Sanster/models
PROJET=$PWD python3 ../video-vendeurs/voix.py ASSETS
PROJET=$PWD ../video-vendeurs/build.sh ASSETS sortie.mp4
```
