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

## Final — évaluation unique sur le test officiel (347 tickets)

Configuration figée après les runs de validation ci-dessous (moteurs, prétraitements, règles d'extraction) ; test exécuté une seule fois par moteur avec `--confirm-test`, le 12/12/2026. Même dataset (`rth/sroie-2019-v2`, révision `ede4bd3`) et mêmes versions que pour la validation ; commit `ccf9e4e` + modifications commitées ensuite dans `042464c` (`dirty: true` dans les métadonnées).

Runs : [`runs/tesseract_psm6_test.json`](runs/tesseract_psm6_test.json), [`runs/paddleocr_test.json`](runs/paddleocr_test.json) ; par ticket : [`tables/tesseract_psm6_test.csv`](tables/tesseract_psm6_test.csv), [`tables/paddleocr_test.csv`](tables/paddleocr_test.csv).

### Tesseract 5 (`--psm 6`) (347 tickets, 0 échecs)

| Prétraitement | CER moyen ± σ | CER médian | WER moyen ± σ | Temps OCR moyen (s) | Exact-match company | date | address | total |
|---|---|---|---|---|---|---|---|---|
| original | 0.169 ± 0.188 | 0.114 | 0.411 ± 0.203 | 0.73 | 0.42 | 0.74 | 0.29 | 0.64 |
| gris + CLAHE | 0.151 ± 0.112 | 0.119 | 0.422 ± 0.207 | 0.51 | 0.44 | 0.78 | 0.25 | 0.67 |
| seuillage adaptatif | 0.198 ± 0.119 | 0.170 | 0.540 ± 0.211 | 0.48 | 0.36 | 0.67 | 0.17 | 0.63 |

- gris + CLAHE vs original (±0.01) : 98 mieux / 140 équivalents / 109 pire ; écart médian +0.000
- seuillage adaptatif vs original (±0.01) : 60 mieux / 50 équivalents / 237 pire ; écart médian +0.029
- tickets à CER > 0.5 sur l'original : 18 ; gris + CLAHE en ramène 11 sous 0.3

### PaddleOCR PP-OCRv5 mobile (347 tickets, 0 échecs)

| Prétraitement | CER moyen ± σ | CER médian | WER moyen ± σ | Temps OCR moyen (s) | Exact-match company | date | address | total |
|---|---|---|---|---|---|---|---|---|
| original | 0.049 ± 0.045 | 0.038 | 0.158 ± 0.104 | 3.19 | 0.77 | 0.93 | 0.57 | 0.83 |
| gris + CLAHE | 0.056 ± 0.049 | 0.044 | 0.169 ± 0.106 | 3.05 | 0.80 | 0.94 | 0.58 | 0.83 |
| seuillage adaptatif | 0.078 ± 0.074 | 0.057 | 0.232 ± 0.167 | 3.25 | 0.61 | 0.92 | 0.38 | 0.80 |

- gris + CLAHE vs original (±0.01) : 38 mieux / 207 équivalents / 102 pire ; écart médian +0.004
- seuillage adaptatif vs original (±0.01) : 42 mieux / 95 équivalents / 210 pire ; écart médian +0.014
- tickets à CER > 0.5 sur l'original : 0 ; gris + CLAHE en ramène 0 sous 0.3

Extraction appliquée au texte de référence du test (sans OCR) : company 0.90, date 0.98, address 0.73, total 0.88.

**Observations.**
- PaddleOCR (image originale, CER 0.049) fait environ 3 fois moins d'erreurs que le meilleur Tesseract (gris + CLAHE, CER 0.151), pour un temps OCR 4 à 6 fois plus long sur CPU.
- Sur le test, CLAHE devient le meilleur prétraitement moyen pour Tesseract alors que l'image originale l'était sur la validation : il ramène 11 des 18 tickets presque illisibles sous 0.3 de CER, tandis que le ticket médian est un peu moins bien lu (H1).
- Les temps du run Tesseract test peuvent être légèrement gonflés : deux rendus PowerPoint ont tourné quelques secondes pendant le run.

## v1 — Tesseract × prétraitements sur la validation, référence corrigée

| Élément | Valeur |
|---|---|
| Identifiant | `tesseract_psm6_val` ([`runs/tesseract_psm6_val.json`](runs/tesseract_psm6_val.json), par ticket : [`tables/tesseract_psm6_val.csv`](tables/tesseract_psm6_val.csv)) |
| Date | 12/12/2026 |
| Commit | `ccf9e4e` + modifications non commitées (`dirty: true`) : à relancer sur un arbre propre avant le rapport final |
| Partition | val = les mêmes 94 tickets qu'en v0 ; **le test n'a pas été utilisé** |
| Dataset | `rth/sroie-2019-v2`, révision `ede4bd3` (texte complet des lignes, voir `docs/methodology.md`) |
| Moteur | Tesseract 5.5.0, `--oem 3 --psm 6`, langue `eng`, CPU |
| Référence | segments SROIE regroupés en lignes dans l'ordre de lecture |
| Extraction | règles v1 (`src/extract_fields.py`) ; dates en AAAA-MM-JJ, commerçant et adresse comparés sur lettres et chiffres |

| Prétraitement | CER moyen ± σ | CER médian | WER moyen ± σ | Temps OCR moyen (s) | Exact-match company | date | address | total |
|---|---|---|---|---|---|---|---|---|
| original | **0.138 ± 0.120** | 0.107 | 0.391 ± 0.173 | 0.62 | 0.48 | 0.82 | 0.37 | 0.67 |
| gris + CLAHE | 0.152 ± 0.135 | 0.121 | 0.427 ± 0.237 | 0.46 | 0.51 | 0.81 | 0.28 | 0.67 |
| seuillage adaptatif | 0.215 ± 0.149 | 0.180 | 0.561 ± 0.230 | 0.43 | 0.37 | 0.79 | 0.17 | 0.66 |

Extraction des champs appliquée au **texte de référence** (sans erreur d'OCR) : company 0.93, date 0.98, address 0.73, total 0.93. L'écart avec la ligne « original » ci-dessus mesure ce que coûtent les erreurs de l'OCR.

Effet du prétraitement, ticket par ticket (CER comparé à l'image originale) :
- avec une tolérance de ±0.01 de CER : gris + CLAHE 25 mieux / 33 équivalents / 36 pire ; seuillage adaptatif 13 mieux / 8 équivalents / 73 pire ;
- sans tolérance : gris + CLAHE 43 / 4 / 47 (écart médian +0.001) ; seuillage adaptatif 17 / 0 / 77 (écart médian +0.041).

**Observations.**
- Corriger la référence divise le CER par près de deux (0.263 → 0.138) : en v0, Tesseract était pénalisé pour du texte absent de la référence tronquée.
- Le classement des prétraitements ne change pas : l'image originale reste la meilleure en moyenne ; CLAHE aide une partie des tickets (H1) et donne le meilleur exact-match sur le commerçant.
- Le temps OCR n'est pas comparable à celui de la v0 (charge de la machine différente) ; ne comparer les temps qu'au sein d'un même run.

**Limites.** PaddleOCR est évalué dans la section suivante ; règles d'extraction réglées sur ces mêmes 94 tickets, donc optimistes tant que le test n'est pas passé ; résultats de **validation**.

## v1 — PaddleOCR × prétraitements sur la validation

| Élément | Valeur |
|---|---|
| Identifiant | `paddleocr_val` ([`runs/paddleocr_val.json`](runs/paddleocr_val.json), par ticket : [`tables/paddleocr_val.csv`](tables/paddleocr_val.csv)) |
| Date | 12/12/2026 |
| Commit | `ccf9e4e` + modifications non commitées (`dirty: true`) |
| Partition | val = les mêmes 94 tickets |
| Dataset | `rth/sroie-2019-v2`, révision `ede4bd3` |
| Moteur | PaddleOCR 3.8.0 / PaddlePaddle 3.2.0, modèles `PP-OCRv5_mobile_det` + `en_PP-OCRv5_mobile_rec`, sans classification d'orientation ni redressement, CPU |
| Extraction | mêmes règles v1 que pour Tesseract |

| Prétraitement | CER moyen ± σ | CER médian | WER moyen ± σ | Temps OCR moyen (s) | Exact-match company | date | address | total |
|---|---|---|---|---|---|---|---|---|
| original | **0.040 ± 0.042** | 0.028 | 0.148 ± 0.093 | 3.42 | 0.77 | 0.98 | 0.61 | 0.86 |
| gris + CLAHE | 0.048 ± 0.046 | 0.038 | 0.164 ± 0.095 | 3.27 | 0.74 | 0.98 | 0.57 | 0.88 |
| seuillage adaptatif | 0.071 ± 0.073 | 0.046 | 0.236 ± 0.170 | 3.45 | 0.62 | 0.91 | 0.38 | 0.86 |

Effet du prétraitement, ticket par ticket (±0.01 de CER) : gris + CLAHE 9 mieux / 58 équivalents / 27 pire ; seuillage adaptatif 7 mieux / 30 équivalents / 57 pire. Aucun ticket n'a un CER supérieur à 0.5 sur l'image originale.

**Observations.**
- PaddleOCR divise le CER par 3.4 par rapport à Tesseract (0.040 contre 0.138 sur l'image originale), au prix d'un temps OCR environ 5 fois plus long sur CPU (3.4 s contre 0.6 s).
- Après OCR PaddleOCR, l'extraction se rapproche de son plafond mesuré sur le texte de référence (company 0.77 contre 0.93, date 0.98 contre 0.98, total 0.86 contre 0.93).
- Avec ce moteur, le prétraitement n'apporte rien en moyenne : le détecteur appris est déjà robuste au contraste de ces scans.

## v0 (obsolète) — Tesseract × prétraitements sur la validation

> **Obsolète.** Ces chiffres ont été calculés avec une référence tronquée à la première virgule (`jsdnrs/ICDAR2019-SROIE`) : le CER est surestimé. Ils sont conservés pour la traçabilité ; les fichiers correspondants sont dans l'historique Git (commit `5b29800`).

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
