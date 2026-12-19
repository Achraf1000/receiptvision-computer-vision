# Plan de travail de l'équipe — ReceiptVision

## Équipe

| Membre | Axe | Responsabilités |
|---|---|---|
| Aziz | Données | SROIE, exploration, annotations, partitions, documentation des données |
| Achraf | Computer Vision | OpenCV, prétraitements, expériences d'ablation, CRNN en extension |
| Wael | OCR et application | Tesseract, PaddleOCR, extraction des champs, Streamlit, export |

## Phase 1 — Démarrage commun

**Objectif :** obtenir un environnement reproductible et comprendre les données.

- Tous : cloner le dépôt, créer un environnement Python, lire le README et vérifier les dépendances.
- Aziz : télécharger SROIE localement, inventorier les images et annotations, rédiger les consignes dans `data/README.md`.
- Achraf : préparer des exemples de traitements d'images et vérifier leur application sur plusieurs tickets.
- Wael : vérifier l'installation de Tesseract et PaddleOCR et produire les premières sorties OCR.

**Livrable :** dataset utilisable localement et première reconnaissance fonctionnelle.

## Phase 2 — Baselines OCR

- Aziz prépare la liste des tickets et les références nécessaires à l'évaluation.
- Wael exécute Tesseract et PaddleOCR sur les images originales et sauvegarde les sorties brutes.
- Achraf vérifie visuellement les images et signale les cas où le prétraitement pourrait être utile.

**Livrable :** résultats de référence reproductibles sur un échantillon puis sur le jeu de test choisi.

## Phase 3 — Prétraitement et comparaison

- Achraf implémente image originale, niveaux de gris + CLAHE et seuillage adaptatif.
- Wael exécute les deux moteurs OCR sur chaque variante.
- Aziz rassemble les sorties et vérifie les calculs CER/WER et l'évaluation sur les annotations.

**Livrable :** tableau comparatif et exemples d'erreurs.

## Phase 4 — Extraction et application

- Wael implémente l'extraction des champs, l'interface Streamlit et l'export JSON/CSV.
- Achraf intègre le choix de prétraitement dans le pipeline.
- Aziz vérifie les résultats extraits par rapport aux annotations et documente les limites.

**Livrable :** application de démonstration avec résultats mesurables.

## Phase 5 — Extension et finalisation

- Achraf étudie le CRNN uniquement si le MVP est terminé.
- Aziz prépare les données d'entraînement/validation/test au niveau document si cette extension est retenue.
- Wael vérifie l'intégration de l'extension dans l'application.
- Tous : interprétation des résultats, rédaction du rapport, préparation de la démonstration.

**Livrable :** rapport reproductible, application et présentation finale.

## Règles GitHub de l'équipe

1. Chaque membre configure son nom et son adresse e-mail Git :
   `git config user.name "Prénom"`
   `git config user.email "adresse-associee-a-GitHub"`
2. Créer une branche par fonctionnalité, par exemple `feature/preprocessing`, `feature/ocr-paddle` ou `feature/dataset`.
3. Faire des commits courts et explicites : `feat:`, `fix:`, `docs:`, `test:`.
4. Ouvrir une Pull Request et demander une relecture avant de fusionner dans `main`.
5. Ne jamais versionner les datasets complets, données personnelles, clés, environnements virtuels ou poids volumineux.
6. Mettre à jour le README et les documents lorsque les choix techniques changent.

## Suivi

Les tâches doivent être suivies dans les GitHub Issues ou dans un tableau de projet. Une tâche est terminée lorsque le code est testé, documenté et intégré dans la branche principale.
