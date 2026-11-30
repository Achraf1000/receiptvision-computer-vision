# Résultats expérimentaux

Conserver ici les résultats légers et reproductibles : tableaux CSV, graphiques exportés, exemples anonymisés et synthèses. Ne pas ajouter de données personnelles ni d'images de tickets privés.

Chaque expérience doit préciser :
- identifiant et date de l'expérience ;
- version du code et hash du commit ;
- partition évaluée ;
- moteur/modèle et version ;
- prétraitement ;
- métriques (CER, WER, extraction, latence) ;
- observations et limites.

## v0 — Tesseract × prétraitements sur la validation

| Élément | Valeur |
|---|---|
| Identifiant | `tesseract_psm6_val` ([`runs/tesseract_psm6_val.json`](runs/tesseract_psm6_val.json), par ticket : [`tables/tesseract_psm6_val.csv`](tables/tesseract_psm6_val.csv)) |
| Date | 30/11/2026 |
| Commit | `7881a1f` (arbre propre) |
| Partition | val = 94 tickets (15 % du train officiel SROIE, graine 42, découpage par ticket) ; **le test n'a pas été utilisé** |
| Dataset | `jsdnrs/ICDAR2019-SROIE`, révision `bffe40c` |
| Moteur | Tesseract 5.5.0, `--oem 3 --psm 6`, langue `eng`, CPU |
| Normalisation | NFKC, majuscules, espaces réduits (`src/metrics.py`) |

| Prétraitement | CER moyen ± σ | CER médian | WER moyen ± σ | Temps OCR moyen (s) | Exact-match company | date | address | total |
|---|---|---|---|---|---|---|---|---|
| original | 0.263 ± 0.138 | 0.233 | 0.518 ± 0.184 | 1.09 | 0.19 | 0.69 | 0.00 | 0.56 |
| gris + CLAHE | 0.279 ± 0.149 | 0.244 | 0.558 ± 0.246 | 0.83 | 0.12 | 0.70 | 0.00 | 0.57 |
| seuillage adaptatif | 0.337 ± 0.151 | 0.315 | 0.685 ± 0.227 | 0.78 | 0.10 | 0.67 | 0.00 | 0.56 |

Effet du prétraitement, ticket par ticket (CER comparé à l'image originale) :
- gris + CLAHE améliore 40 tickets, en dégrade 49, en laisse 5 inchangés (écart médian +0.001) ;
- le seuillage adaptatif améliore 18 tickets, en dégrade 75, en laisse 1 inchangé (écart médian +0.041) ;
- avec une tolérance de ±0.01 de CER : gris + CLAHE 26 mieux / 38 pire / 30 équivalents ; seuillage adaptatif 14 mieux / 70 pire / 10 équivalents.

**Observations.**
- Sur ces scans, l'image originale donne le meilleur CER moyen avec Tesseract.
- Le prétraitement améliore une partie des tickets mais pas la majorité (CLAHE : 40 sur 94 sans tolérance, 26 avec tolérance de ±0.01), ce qui va dans le sens de H1 (« pas nécessairement toutes les images »).
- Le seuillage, avec un bloc fixe de 31 px, dégrade la plupart des images.
- Le temps OCR est plus faible sur les images prétraitées. `t_ocr_s` inclut l'écriture d'une image temporaire par pytesseract et le démarrage du processus Tesseract : l'écart peut donc refléter en partie les E/S de fichier sur des images à un seul canal.

**Limites de la v0.**
- Un seul moteur : PaddleOCR n'est pas encore branché.
- `psm` et `blockSize` n'ont pas encore été réglés sur val.
- L'adresse n'est pas extraite, d'où un exact-match de 0.
- Le commerçant est pris sur la 1re ligne, qui est souvent un nom de personne.
- Les dates sont comparées sans normalisation de format.
- Les colonnes de texte extrait sont conservées uniquement dans `results/predictions/`, non versionné, car elles peuvent contenir des noms de personnes.
- Il s'agit de résultats de **validation**, pas de résultats finaux.
