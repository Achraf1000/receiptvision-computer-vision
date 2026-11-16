# ReceiptVision — Reconnaissance intelligente de tickets de caisse par OCR

> Projet académique de **Computer Vision** — groupe de 3 étudiants : **Aziz, Achraf et Wael**.

## 1. Présentation du projet

ReceiptVision vise à développer une application locale qui analyse une image de ticket de caisse, améliore sa qualité visuelle, reconnaît son texte et extrait des informations utiles : commerçant, date, adresse et montant total.

Les tickets peuvent présenter plusieurs difficultés : faible résolution, flou, contraste insuffisant, rotation, plis ou éclairage irrégulier. Ces défauts peuvent réduire la qualité de la reconnaissance optique de caractères (OCR).

### Problématique

**Comment les techniques de prétraitement d'image influencent-elles la précision de différents moteurs OCR et la qualité de l'extraction d'informations à partir de tickets de caisse dégradés ?**

Le projet ne se limitera pas à appeler un moteur OCR : nous allons préparer un protocole expérimental, comparer plusieurs méthodes sur les mêmes images et analyser les erreurs observées.

## 2. Objectifs

- Explorer et préparer un dataset annoté de tickets de caisse.
- Appliquer plusieurs techniques de prétraitement avec OpenCV.
- Comparer Tesseract et PaddleOCR sur les mêmes images.
- Mesurer l'influence du prétraitement sur la reconnaissance.
- Extraire les champs clés et évaluer séparément cette extraction.
- Développer une application Streamlit pour tester le système et visualiser les résultats.
- Étudier un modèle CRNN comme extension expérimentale si le temps et les ressources le permettent.

## 3. Périmètre du projet

### Version minimale obligatoire (MVP)

1. Charger une image de ticket.
2. Appliquer les traitements : image originale, niveaux de gris/CLAHE et seuillage adaptatif.
3. Reconnaître le texte avec Tesseract et PaddleOCR.
4. Afficher le texte reconnu et les zones détectées lorsque le moteur les fournit.
5. Extraire les champs disponibles : commerçant, date, adresse et total.
6. Comparer les résultats avec les annotations du dataset.
7. Présenter les résultats dans une interface Streamlit.

### Extension envisagée

Entraîner ou affiner un reconnaisseur CRNN (CNN + BiLSTM + CTC) à partir des zones de texte annotées. Cette extension ne sera engagée qu'après obtention de résultats de référence fiables avec les deux moteurs OCR.

## 4. Méthodologie expérimentale

| ID | Expérience | Entrée | Méthodes comparées |
|---|---|---|---|
| E1 | Baseline | Image originale | Tesseract |
| E2 | Baseline | Image originale | PaddleOCR |
| E3 | Prétraitement | Gris + CLAHE | Tesseract et PaddleOCR |
| E4 | Prétraitement | Seuillage adaptatif | Tesseract et PaddleOCR |
| E5 | Extraction | Meilleure configuration OCR | Champs clés |
| E6 | Extension | Crops annotés | CRNN, si réalisable |

### Mesures d'évaluation

- **CER** : Character Error Rate, erreur au niveau des caractères.
- **WER** : Word Error Rate, erreur au niveau des mots.
- **Exact-match par champ** : proportion de champs correctement extraits.
- **Precision, Recall et F1-score** : pour évaluer l'extraction des champs.
- **Temps moyen par image** : coût de traitement.

Les méthodes devront être évaluées sur le même ensemble de test. Les images d'un même ticket ne doivent jamais être réparties entre train, validation et test. Les résultats seront ajoutés après exécution ; aucun score ne sera annoncé à l'avance.

## 5. Dataset principal

### ICDAR 2019 SROIE

- 987 images de tickets en anglais dans la version nettoyée référencée.
- Annotations de zones textuelles, transcriptions et champs clés.
- Champs clés : entreprise, date, adresse et total.
- Licence annoncée pour cette version : CC BY 4.0. Vérifier les conditions de la version téléchargée et citer les auteurs.

Sources :
- [Dataset SROIE sur Hugging Face](https://huggingface.co/datasets/jsdnrs/ICDAR2019-SROIE)
- [Documentation et corrections SROIE](https://github.com/jsdnrs/ICDAR2019-SROIE)
- [Article ICDAR 2019](https://doi.org/10.1109/ICDAR.2019.00244)

**Limite :** les tickets SROIE sont en anglais et proviennent de Malaisie. Les résultats ne peuvent pas être généralisés directement aux tickets tunisiens en français ou en arabe. Un petit test complémentaire local pourra être envisagé avec autorisation et anonymisation ; aucune donnée personnelle ne sera publiée.

CORD pourra être étudié en extension, mais ne fait pas partie du MVP.

## 6. Technologies

- Python 3.10 ou 3.11
- OpenCV, NumPy, Pillow, Pandas, Matplotlib
- Tesseract OCR 5 et pytesseract
- PaddleOCR 3.x / PaddlePaddle
- Streamlit
- jiwer pour CER/WER
- PyTorch pour l'extension CRNN
- Git et GitHub

Les versions exactes des bibliothèques et des modèles utilisés seront consignées dans le dépôt. PaddleOCR et PaddlePaddle peuvent nécessiter une installation adaptée au CPU/GPU : consulter la [documentation officielle d'installation](https://www.paddleocr.ai/main/en/version3.x/installation.html).

## 7. Organisation du dépôt

```text
receiptvision-computer-vision/
├── README.md
├── requirements.txt
├── requirements-paddle.txt
├── requirements-training.txt
├── .gitignore
├── data/
│   └── README.md
├── notebooks/
│   └── 01_dataset_exploration.ipynb
├── src/
│   ├── app.py
│   ├── config.py
│   ├── data_preprocessing.py
│   ├── ocr_tesseract.py
│   ├── extract_fields.py
│   ├── metrics.py
│   └── models/
│       └── crnn.py
├── tests/
│   └── test_preprocessing.py
├── models/
│   └── README.md
├── results/
│   └── README.md
└── docs/
    ├── methodology.md
    ├── team-work-plan.md
    └── references.md
```

Les datasets, poids de modèles et résultats volumineux ne doivent pas être ajoutés directement à GitHub. Le dossier `data/` contient les instructions de téléchargement et d'organisation locale.

## 8. Installation et lancement

### Environnement virtuel

```bash
python -m venv .venv
```

Windows PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS :

```bash
source .venv/bin/activate
```

Installer les dépendances de base :

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Tesseract doit également être installé sur le système et accessible dans le PATH. Vérification :

```bash
tesseract --version
```

Pour lancer l'application :

```bash
streamlit run src/app.py
```

PaddleOCR et l'environnement d'entraînement CRNN sont installés séparément en suivant `requirements-paddle.txt`, `requirements-training.txt` et la documentation officielle.

## 9. Membres et responsabilités

| Membre | Responsabilité principale | Livrables attendus |
|---|---|---|
| **Aziz** | Dataset et annotations | Téléchargement local, exploration, contrôle des annotations, préparation des partitions et documentation des données |
| **Achraf** | Computer Vision et prétraitement | Pipeline OpenCV, CLAHE, seuillage, tests de prétraitement et expérimentation CRNN en extension |
| **Wael** | OCR et application | Intégration Tesseract/PaddleOCR, extraction des champs, interface Streamlit et export des résultats |

### Travail commun

Les trois membres participent à la définition des expériences, à l'exécution des tests, à l'analyse critique, à la rédaction du rapport et à la préparation de la démonstration. Chaque membre doit contribuer au code avec des commits Git réguliers et explicites.

## 10. Jalons de travail

1. **Démarrage** : vérifier l'environnement, télécharger SROIE et comprendre les annotations.
2. **Baselines** : obtenir les premières sorties Tesseract et PaddleOCR sur les images originales.
3. **Prétraitement** : implémenter et comparer CLAHE et le seuillage adaptatif.
4. **Évaluation** : calculer CER, WER, exact-match, F1 et temps d'exécution.
5. **Application** : intégrer le pipeline validé dans Streamlit.
6. **Extension et finalisation** : étudier CRNN si le MVP est stable, puis documenter les résultats et limites.

## 11. État du dépôt

Ce dépôt constitue la base de travail initiale du groupe. Le code présent est un point de départ à vérifier et à compléter. Les résultats expérimentaux, les versions exactes des modèles et les contributions de chaque membre seront ajoutés au fur et à mesure de l'avancement.

## 12. Références

Consulter [docs/references.md](docs/references.md) et [docs/methodology.md](docs/methodology.md).
