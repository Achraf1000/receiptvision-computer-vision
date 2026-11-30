# ReceiptVision — OCR intelligent et extraction d'informations à partir de tickets de caisse

> **Projet académique de Computer Vision** — dépôt initial de cadrage et de démarrage.

## 1. Contexte et problématique

Les tickets de caisse sont souvent photographiés ou numérisés avec des défauts : faible résolution, flou, contraste insuffisant, rotation, pliures ou éclairage irrégulier. Ces défauts dégradent la détection et la reconnaissance du texte et rendent l'extraction automatique d'informations peu fiable.

**Problématique :** dans quelle mesure les techniques de prétraitement d'image et le choix du moteur OCR influencent-ils la reconnaissance du texte et l'extraction d'informations clés à partir de tickets de caisse ? Peut-on améliorer les résultats par une adaptation ciblée d'un modèle de reconnaissance de caractères ?

## 2. Objectif général

Concevoir une application locale qui reçoit l'image d'un ticket, améliore sa qualité, reconnaît le texte, repère les zones textuelles et extrait quelques champs utiles. Le projet mettra l'accent sur une comparaison expérimentale reproductible, et pas uniquement sur l'intégration d'une API ou d'un modèle pré-entraîné.

### Objectifs spécifiques

- Étudier les défauts visuels présents dans les images de tickets.
- Implémenter plusieurs variantes de prétraitement avec OpenCV.
- Comparer au minimum deux moteurs OCR : Tesseract 5 et PaddleOCR (version 3.x, modèle PP-OCR configuré et versionné dans le rapport).
- Étudier l'effet du prétraitement sur les résultats de chaque moteur.
- Extraire des champs clés : nom du commerçant, date, adresse et montant total, en distinguant les champs reconnus automatiquement des champs non trouvés.
- En fonction des ressources disponibles, entraîner ou affiner un petit reconnaisseur CRNN (CNN + BiLSTM + CTC) sur des crops de mots issus des annotations SROIE.
- Construire une démonstration Streamlit permettant de téléverser un ticket, visualiser les résultats et exporter les données.

## 3. Approche envisagée

### Pipeline cible

1. **Entrée** : image JPG/PNG d'un ticket de caisse.
2. **Prétraitement** : image originale, niveaux de gris + CLAHE, débruitage et seuillage adaptatif. La correction d'inclinaison sera ajoutée si elle est stable sur le dataset.
3. **Détection et reconnaissance** : Tesseract 5 et PaddleOCR sont les deux références de départ. Les coordonnées des zones reconnues seront conservées pour l'affichage.
4. **Extraction post-OCR** : règles et expressions régulières pour proposer les champs commerçant, date, adresse et total. Les prédictions seront évaluées séparément de la reconnaissance brute.
5. **Contribution expérimentale** : génération de crops à partir des polygones SROIE et étude d'un CRNN entraîné/affiné avec une fonction CTC. Cette étape sera priorisée après validation des baselines.
6. **Application** : interface Streamlit, visualisation des zones, texte extrait et export JSON/CSV.

### Question expérimentale principale

**Quel couple (moteur OCR, prétraitement) donne le meilleur compromis entre qualité de transcription, qualité d'extraction des champs et temps d'exécution ?**

### Expériences minimales

| Expérience | Moteur | Entrée | Mesures |
|---|---|---|---|
| E1 — baseline | Tesseract 5 | Image originale | CER, WER, temps/image |
| E2 — baseline | PaddleOCR | Image originale | CER, WER, temps/image |
| E3 — ablation prétraitement | Tesseract + PaddleOCR | Gris/CLAHE | CER, WER, temps/image |
| E4 — ablation prétraitement | Tesseract + PaddleOCR | Seuillage adaptatif | CER, WER, temps/image |
| E5 — extraction | meilleur pipeline | Sortie OCR | exact-match par champ, F1 si pertinent |
| E6 — extension | CRNN adapté | Crops annotés | CER, WER sur le même ensemble de test |

Les images doivent être réparties **par ticket**, jamais par crop, pour éviter qu'un même ticket se retrouve à la fois dans l'entraînement et dans le test. Les partitions officielles du dataset seront conservées lorsqu'elles sont disponibles ; sinon, une partition fixe avec graine documentée sera créée et ses identifiants publiés.

## 4. Dataset

### Dataset principal : ICDAR 2019 SROIE

- Environ **987 images de tickets en anglais** dans la version nettoyée référencée ci-dessous.
- Annotations de texte avec polygones/boîtes et transcriptions.
- Champs clés annotés : entreprise, date, adresse et total.
- Les tickets présentent des difficultés réalistes : faible qualité d'impression, basse résolution, plis et distorsions.
- Source : [SROIE — version nettoyée sur Hugging Face](https://huggingface.co/datasets/jsdnrs/ICDAR2019-SROIE).
- Dépôt de documentation et corrections : [jsdnrs/ICDAR2019-SROIE](https://github.com/jsdnrs/ICDAR2019-SROIE).
- La version référencée indique une licence **CC BY 4.0**. Vérifier la licence et les conditions de la version effectivement téléchargée avant toute redistribution ; citer le dataset et ses auteurs.

**Limite importante :** SROIE contient des tickets en anglais provenant de Malaisie. Les performances ne pourront donc pas être généralisées automatiquement aux tickets tunisiens en français ou en arabe. Une petite collection de démonstration locale peut être ajoutée uniquement avec autorisation, anonymisation et sans la publier sur GitHub.

### Extension éventuelle : CORD

CORD comprend 1 000 tickets (800 entraînement, 100 validation, 100 test), avec des annotations de mots et des labels sémantiques plus détaillés. Les tickets sont principalement indonésiens. Il est proposé comme extension pour tester la robustesse du pipeline, pas comme dataset obligatoire du MVP : [dépôt officiel CORD](https://github.com/clovaai/cord).

## 5. Métriques d'évaluation

- **CER (Character Error Rate)** : taux d'erreur au niveau caractère.
- **WER (Word Error Rate)** : taux d'erreur au niveau mot.
- **Exact-match par champ** : proportion de champs (commerçant, date, adresse, total) correctement extraits après normalisation documentée.
- **Precision / Recall / F1** : à utiliser pour l'extraction de champs si les prédictions sont comparées aux annotations champ par champ.
- **Temps moyen par image** : compromis qualité/vitesse.
- En option, **IoU / précision-rappel des régions** si l'équipe met en place une évaluation des boîtes détectées par rapport aux polygones de référence.

Les résultats seront présentés dans des tableaux et graphiques, avec les erreurs fréquentes et des exemples qualitatifs. Aucun score ne sera annoncé avant l'exécution réelle des expériences.

## 6. Technologies envisagées

- Python 3.10 ou 3.11
- OpenCV, NumPy, Pillow, Pandas, Matplotlib
- Tesseract OCR 5 et pytesseract
- PaddleOCR 3.x / PaddlePaddle (installation séparée selon CPU/GPU)
- PyTorch pour l'expérimentation CRNN
- Streamlit pour l'application de démonstration
- jiwer pour CER/WER
- Git et GitHub pour le travail collaboratif

## 7. Organisation du dépôt

```text
receiptvision-computer-vision/
├── README.md
├── requirements.txt
├── requirements-paddle.txt
├── requirements-training.txt
├── .gitignore
├── data/README.md
├── notebooks/01_dataset_exploration.ipynb
├── src/
│   ├── app.py
│   ├── config.py
│   ├── data_preprocessing.py
│   ├── ocr_tesseract.py
│   ├── extract_fields.py
│   ├── metrics.py
│   ├── sroie.py
│   ├── run_experiment.py
│   └── models/
│       ├── README.md
│       └── crnn.py
├── tests/
│   ├── test_preprocessing.py
│   ├── test_metrics.py
│   └── test_pipeline.py
├── models/README.md
├── results/
│   ├── README.md
│   ├── runs/
│   └── tables/
└── docs/
    ├── methodology.md
    ├── references.md
    └── superpowers/plans/
```

## 8. Installation et exécution prévisionnelles

### 8.1 Créer l'environnement

```bash
python -m venv .venv
```

Windows :
```powershell
.venv\Scripts\activate
```

Linux/macOS :
```bash
source .venv/bin/activate
```

Puis :
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Pour expérimenter le CRNN, installer séparément PyTorch avec la commande adaptée à votre CPU/GPU, puis consulter `requirements-training.txt`. Pour PaddleOCR, suivre `requirements-paddle.txt` et la documentation PaddlePaddle.

### 8.2 Installer Tesseract

Le paquet Python `pytesseract` ne suffit pas : le moteur Tesseract doit aussi être installé sur la machine et accessible dans le `PATH`.

- Windows : installer une distribution Tesseract 5 et ajouter son dossier d'installation au `PATH`.
- Ubuntu/Debian : `sudo apt-get install tesseract-ocr tesseract-ocr-eng`
- macOS : `brew install tesseract`

Vérifier : `tesseract --version`.

### 8.3 Lancer la démonstration

```bash
streamlit run src/app.py
```

Le prototype initial utilise Tesseract. L'adaptateur PaddleOCR et la boucle d'entraînement CRNN complète seront ajoutés progressivement ; une architecture CRNN de départ est fournie dans `src/models/crnn.py`. Les étapes d'installation PaddleOCR dépendent de la version de PaddlePaddle et du matériel : voir [la documentation officielle](https://www.paddleocr.ai/main/en/).

## 9. Répartition indicative du travail (3–4 étudiants)

- **Membre 1 — Dataset & analyse** : téléchargement local, contrôle des annotations, exploration, préparation des partitions et documentation.
- **Membre 2 — Traitement d'image** : prétraitement OpenCV, variantes expérimentales, tests visuels et ablations.
- **Membre 3 — OCR & évaluation** : intégration Tesseract/PaddleOCR, métriques CER/WER, extraction des champs et analyse des erreurs.
- **Membre 4 — Application & intégration** : interface Streamlit, visualisation, export, tests, intégration finale et démonstration.

À 3 étudiants, regrouper les rôles « dataset » et « application » ou « évaluation » selon les compétences. Tous les membres doivent contribuer au code et aux commits.

## 10. Jalons proposés

1. **Jalon 1 — Validation du sujet** : dépôt initial, accès au dataset, vérification des annotations et environnement reproductible.
2. **Jalon 2 — Baselines** : premier résultat Tesseract et PaddleOCR sur un petit échantillon.
3. **Jalon 3 — Prétraitement** : comparaison des variantes et génération des résultats quantitatifs.
4. **Jalon 4 — Extraction** : extraction des champs clés et évaluation dédiée.
5. **Jalon 5 — Adaptation CRNN** : crops, entraînement/affinage et comparaison si le temps et le matériel le permettent.
6. **Jalon 6 — Application & rapport** : interface, tests, analyse critique, références et reproductibilité.

## 11. Membres du groupe

À compléter après confirmation des membres :

- [Nom et prénom — Membre 1]
- [Nom et prénom — Membre 2]
- [Nom et prénom — Membre 3]
- [Nom et prénom — Membre 4, si applicable]

## 12. État du projet — version 0

La **version 0** est un pipeline de bout en bout, volontairement basique :

- chargement de SROIE depuis Hugging Face (cache local `data/raw/hf_cache/`, non versionné) et partition **val = 15 % du train officiel, graine 42, au niveau du ticket** ; le test officiel reste réservé à l'évaluation finale ;
- trois prétraitements (original, gris + CLAHE, seuillage adaptatif) ;
- Tesseract 5 en un seul appel par image (texte reconstruit ligne par ligne, latence de l'appel OCR mesurée séparément du prétraitement) ;
- CER/WER après normalisation documentée dans `src/metrics.py` (NFKC, majuscules, espaces) ;
- extraction heuristique de base des champs et exact-match par champ ;
- démonstration Streamlit (`streamlit run src/app.py`).

Lancer l'expérience v0 (E1, E3, E4 et E5 pour Tesseract) sur la validation :

```bash
python src/run_experiment.py --split val
pytest -q
```

Sur Windows, Tesseract est détecté automatiquement dans `C:\Program Files\Tesseract-OCR` ; sinon définir la variable `TESSERACT_CMD`.

**Fonctionnalités manquantes, prévues pour les versions suivantes** (détail dans `docs/superpowers/plans/2026-11-30-receiptvision-realisation.md`) :

1. adaptateur PaddleOCR 3.x (E2 et seconde moitié de E3/E4) ;
2. extraction améliorée : commerçant, adresse (non extraite en v0), total sur la ligne suivante, dates normalisées ;
3. précision / rappel / F1 par champ et évaluation de l'extraction sur le texte de référence ;
4. agrégation des runs, figures, analyse par image de l'effet du prétraitement (H1) et analyse d'erreurs ;
5. réglage sur val du `psm` Tesseract et du `blockSize` du seuillage, puis gel et évaluation unique sur test ;
6. application : choix du moteur, statut « trouvé / non trouvé », export CSV ;
7. extension CRNN (crops de lignes, entraînement CTC, comparaison E6 au niveau des crops).

Les datasets et poids volumineux ne doivent pas être committés.

## 13. Références

Voir [`docs/references.md`](docs/references.md) et [`docs/methodology.md`](docs/methodology.md).
