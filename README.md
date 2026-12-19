# ReceiptVision — OCR et extraction d'informations à partir de tickets de caisse

> Projet académique de **Computer Vision** — **Med Aziz Yahyaoui, Achraf Abdelhedi, Wael Louati**.
> Version finale : pipeline complet, deux moteurs OCR, évaluation unique sur le test officiel SROIE, application Streamlit avec tableau de bord.

## 1. Problématique

Les tickets de caisse scannés ou photographiés présentent faible contraste, flou, plis et impression thermique pâle, ce qui dégrade l'OCR et l'extraction automatique d'informations.

**Question :** dans quelle mesure le prétraitement d'image et le choix du moteur OCR influencent-ils la transcription et l'extraction des champs clés (commerçant, date, adresse, total) d'un ticket ?

- **H1** — le prétraitement améliore certains tickets, pas nécessairement tous.
- **H2** — le meilleur moteur se décide sur le CER, le WER et le temps, mesurés sur les mêmes tickets.

## 2. Ce que fait le projet

```text
image JPG/PNG → prétraitement (OpenCV) → OCR (Tesseract 5 | PaddleOCR PP-OCRv5) → extraction des 4 champs → évaluation / démo
```

| Étape | Implémentation | Fichier |
|---|---|---|
| Données | ICDAR 2019 SROIE, version officielle v2 (`rth/sroie-2019-v2`), téléchargée automatiquement ; partition train 532 / val 94 / test 347, par ticket | `src/sroie.py`, `data/manifests/sroie_v2_keys.csv` |
| Prétraitement | original · niveaux de gris + CLAHE · seuillage adaptatif | `src/data_preprocessing.py` |
| OCR | Tesseract 5 (`--oem 3 --psm 6`) ; PaddleOCR 3.8 (`PP-OCRv5_mobile_det` + `en_PP-OCRv5_mobile_rec`), segments regroupés en lignes | `src/ocr_tesseract.py`, `src/ocr_paddle.py` |
| Extraction | règles explicables : en-tête → commerçant, code postal → adresse, mots-clés TOTAL → montant, dates normalisées AAAA-MM-JJ | `src/extract_fields.py` |
| Métriques | CER, WER (jiwer), exact-match par champ après normalisation, temps OCR par image | `src/metrics.py` |
| Expériences | runner reproductible : métadonnées (commit, versions, révision du dataset) + résultats par ticket | `src/run_experiment.py`, `results/` |
| Démo | application Streamlit (lecture d'un ticket) + page « Tableau de bord » (statistiques de tous les runs) | `src/app.py`, `src/pages/1_Tableau_de_bord.py` |
| Tests | 36 tests automatisés (prétraitement, métriques, extraction, pipeline, PaddleOCR, tableau de bord) | `tests/` |

## 3. Résultats finaux (test officiel, 347 tickets, configuration figée sur la validation)

| Moteur | Prétraitement | CER moyen | CER médian | WER | Temps OCR / image (CPU) | Commerçant | Date | Adresse | Total |
|---|---|---|---|---|---|---|---|---|---|
| Tesseract 5 | original | 0.169 | 0.114 | 0.411 | 0.73 s | 0.42 | 0.74 | 0.29 | 0.64 |
| Tesseract 5 | gris + CLAHE | 0.151 | 0.119 | 0.422 | 0.51 s | 0.44 | 0.78 | 0.25 | 0.67 |
| Tesseract 5 | seuillage adaptatif | 0.198 | 0.170 | 0.540 | 0.48 s | 0.36 | 0.67 | 0.17 | 0.63 |
| PaddleOCR | **original** | **0.049** | **0.038** | **0.158** | 3.19 s | 0.77 | 0.93 | 0.57 | 0.83 |
| PaddleOCR | gris + CLAHE | 0.056 | 0.044 | 0.169 | 3.05 s | 0.80 | 0.94 | 0.58 | 0.83 |
| PaddleOCR | seuillage adaptatif | 0.078 | 0.057 | 0.232 | 3.25 s | 0.61 | 0.92 | 0.38 | 0.80 |

Extraction appliquée au **texte de référence** (sans erreur d'OCR), même règles : commerçant 0.90, date 0.98, adresse 0.73, total 0.88.

**Conclusions.**
- **H2** : PaddleOCR fait environ 3 fois moins d'erreurs de caractères que Tesseract (0.049 contre 0.151), pour un temps OCR 4 à 6 fois plus long sur CPU (3.2 s contre 0.5–0.7 s).
- **H1** : le prétraitement aide une partie des tickets seulement. Avec Tesseract, CLAHE améliore 98 tickets et en dégrade 109 ; il sauve 11 des 18 tickets presque illisibles (CER > 0.5 → < 0.3), d'où son meilleur CER moyen. Le seuillage adaptatif en dégrade 237 sur 347. Avec PaddleOCR, l'image originale reste la meilleure.
- **Extraction** : avec PaddleOCR, les scores se rapprochent du plafond mesuré sur le texte exact ; la qualité de l'OCR est le principal facteur limitant.
- **Données** : la première source utilisée (`jsdnrs/ICDAR2019-SROIE`) tronquait le texte des lignes à la première virgule (554 tickets d'entraînement sur 626), ce qui doublait le CER mesuré. Le projet utilise la version officielle v2, avec les clés de ticket retrouvées.

Détails, résultats de validation et métadonnées : [`results/README.md`](results/README.md) ; décisions de méthode : [`docs/methodology.md`](docs/methodology.md) ; éléments du rapport : [`docs/rapport_elements.md`](docs/rapport_elements.md).

## 4. Installation

Prérequis : Python 3.10–3.12 et **Tesseract 5** installé sur la machine.

```bash
python -m venv .venv
# Windows PowerShell : .venv\Scripts\Activate.ps1      Linux/macOS : source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-paddle.txt   # PaddleOCR (CPU) ; modèles ~13 Mo téléchargés au 1er appel
```

Tesseract : Windows → installeur Tesseract 5 (détecté automatiquement dans `C:\Program Files\Tesseract-OCR`, sinon variable `TESSERACT_CMD`) ; Ubuntu → `sudo apt-get install tesseract-ocr tesseract-ocr-eng` ; macOS → `brew install tesseract`. Vérifier : `tesseract --version`.

## 5. Validation technique — commandes

```bash
# 1. Tests automatisés (36 tests)
pytest -q

# 2. Application : lecture d'un ticket + tableau de bord
streamlit run src/app.py
#   → téléverser un ticket JPG/PNG, choisir le moteur (Tesseract / PaddleOCR) et le prétraitement ;
#     l'application affiche les zones détectées, le texte, les 4 champs (trouvé / non trouvé) et l'export JSON.
#   → page « Tableau de bord » : CER, temps, champs exacts, qualité de lecture et effet du prétraitement pour chaque run.

# 3. Reproduire une expérience (le dataset SROIE v2 est téléchargé au 1er lancement dans data/raw/, non versionné)
python src/run_experiment.py --split val                       # Tesseract × 3 prétraitements, 94 tickets
python src/run_experiment.py --engine paddleocr --split val    # PaddleOCR × 3 prétraitements
python src/run_experiment.py --engine paddleocr --split test --confirm-test   # test : évaluation finale uniquement
```

Chaque run écrit `results/runs/<id>.json` (configuration, versions, commit, résumé) et `results/tables/<id>.csv` (une ligne par ticket et par prétraitement). Le texte extrait, qui peut contenir des noms de personnes, reste dans `results/predictions/` (non versionné).

## 6. Organisation du dépôt

```text
├── src/
│   ├── app.py                    # application Streamlit
│   ├── pages/1_Tableau_de_bord.py
│   ├── config.py                 # chemins, graine, dataset et révision
│   ├── sroie.py, sroie_manifest.py
│   ├── data_preprocessing.py
│   ├── ocr_tesseract.py, ocr_paddle.py
│   ├── extract_fields.py, metrics.py
│   ├── run_experiment.py
│   └── models/crnn.py            # architecture CRNN (extension, non entraînée)
├── tests/                        # pytest
├── data/manifests/               # correspondance ticket ↔ clé SROIE (versionnée) ; data/raw/ non versionné
├── results/                      # runs/*.json, tables/*.csv, README.md
├── docs/                         # méthodologie, éléments du rapport, présentations, plan de travail
└── notebooks/01_dataset_exploration.ipynb
```

## 7. Membres et responsabilités

| Membre | Responsabilité principale |
|---|---|
| **Med Aziz Yahyaoui** | Dataset et annotations : exploration, contrôle des annotations, partitions, documentation des données |
| **Achraf Abdelhedi** | Computer Vision et prétraitement : pipeline OpenCV, CLAHE, seuillage, expériences |
| **Wael Louati** | OCR et application : intégration Tesseract / PaddleOCR, extraction des champs, Streamlit, export |

Plan de travail : [`docs/team-work-plan.md`](docs/team-work-plan.md).

## 8. Limites et perspectives

- Règles d'extraction réglées sur les 94 tickets de validation (scores du test légèrement inférieurs, comme attendu).
- Tickets malaisiens en anglais uniquement : pas de généralisation directe aux tickets français ou arabes.
- Exact-match strict : une seule erreur de caractère suffit à rater un champ.
- **CRNN non entraîné** (architecture dans `src/models/crnn.py`) : GPU de 4 Go et connexion trop limitée pour installer PyTorch CUDA. Perspective : l'entraîner sur les 28 709 lignes annotées du train.
- Autres pistes : choix du prétraitement image par image, modèles de mise en page (LayoutLM, Donut).

## 9. Données et licence

ICDAR 2019 SROIE, licence CC BY 4.0 — Huang *et al.*, « ICDAR2019 Competition on Scanned Receipt OCR and Information Extraction », ICDAR 2019, [doi:10.1109/ICDAR.2019.00244](https://doi.org/10.1109/ICDAR.2019.00244). Aucune image de ticket n'est versionnée dans ce dépôt. Références : [`docs/references.md`](docs/references.md).
