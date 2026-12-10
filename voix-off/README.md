# Voix off wolof

Scripts et textes de voix off pour les vidéos Jumia (version wolof).

## Contenu

- `Jumia_J1_Bienvenue_script_wolof.md` : texte wolof corrigé de la vidéo Jumia Incubation J1 « Bienvenue » (9:16, 75 s), scène par scène, avec une graphie phonétique pour un moteur de synthèse vocale.
- `scripts/montage_vo.py` : recale la voix off sur les 7 scènes de la vidéo et mixe la voix avec la musique d'origine.

## Utiliser `montage_vo.py`

Prérequis : Python 3 et `ffmpeg` / `ffprobe` dans le PATH.

1. Enregistrez (ou générez) une prise par scène et exportez-les en WAV, nommées `v0.wav` à `v6.wav` dans l'ordre du script (scène 1 = `v0.wav`). Rangez-les dans un même dossier, par exemple `segments/`.
2. Lancez :

   ```bash
   python3 voix-off/scripts/montage_vo.py --video Jumia_Incubation_J1_Bienvenue_9x16.mp4 --segments segments/ Jumia_J1_wolof.mp4
   ```

   Ajoutez `--dry-run` pour voir le plan des scènes et la commande ffmpeg sans encoder.

Ce que fait le script :

- Chaque prise est accélérée légèrement (x1,06), égalisée, compressée, puis placée au début de sa scène.
- Si une prise est plus longue que sa scène, la scène est ralentie (jusqu'à x1,2), puis prolongée par un arrêt sur image.
- La musique de la vidéo source est bouclée pour couvrir la nouvelle durée, baissée automatiquement sous la voix, et l'outro est gardé à la fin.
- La sortie est un MP4 H.264 + AAC, voix normalisée à -16 LUFS.

Les coupes de scène (`VCUTS`) et les réglages (`TEMPO`, `LEAD`, `TAIL`) sont en haut du script, à adapter pour une autre vidéo.

## Médias

Ne versionnez aucun fichier audio ou vidéo dans ce dossier (enregistrements de voix, rendus, vidéo source). Le `.gitignore` les exclut ; gardez-les en local ou sur un drive.
