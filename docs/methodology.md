# Méthodologie expérimentale — ReceiptVision

## 1. Question de recherche

Dans quelle mesure le prétraitement des images de tickets améliore-t-il la reconnaissance OCR et l'extraction des champs clés, et quelles différences observe-t-on entre Tesseract et PaddleOCR ?

## 2. Hypothèses

- H1 : CLAHE peut améliorer la lisibilité de certains tickets à faible contraste.
- H2 : le seuillage adaptatif peut aider sur certaines impressions, mais peut aussi supprimer des détails utiles.
- H3 : les performances relatives de Tesseract et PaddleOCR dépendent du type de dégradation.
- H4 : une bonne transcription OCR ne garantit pas automatiquement une extraction correcte des champs.

## 3. Dataset et préparation

Dataset principal : ICDAR 2019 SROIE, version nettoyée référencée dans le README.

Étapes :
1. Télécharger les données localement et noter la source, la date et la version.
2. Vérifier la correspondance entre images, transcriptions, boîtes et champs clés.
3. Identifier les images illisibles ou les annotations manquantes sans modifier silencieusement le dataset.
4. Préserver les partitions officielles si elles sont fournies.
5. Si une partition doit être créée, la faire au niveau du ticket, avec une graine fixe, puis publier la liste des identifiants.

## 4. Protocole de comparaison

Pour chaque image du jeu de test, exécuter les mêmes moteurs OCR sur les mêmes variantes :

- A : image originale ;
- B : niveaux de gris + CLAHE ;
- C : seuillage adaptatif.

Enregistrer pour chaque essai : identifiant du ticket, moteur, prétraitement, texte de référence, texte prédit, durée, et erreurs éventuelles.

Expériences minimales :
- E1 : Tesseract sur image originale.
- E2 : PaddleOCR sur image originale.
- E3 : Tesseract et PaddleOCR après CLAHE.
- E4 : Tesseract et PaddleOCR après seuillage adaptatif.
- E5 : extraction des champs avec une méthode documentée et évaluation par champ.

CRNN est une extension : elle ne commence qu'après validation du protocole de base. Les crops d'un même ticket doivent rester dans une seule partition.

## 5. Métriques

- CER : taux d'erreur au caractère.
- WER : taux d'erreur au mot.
- Exact-match : proportion de valeurs de champ exactement correctes après normalisation documentée.
- Precision, Recall et F1 : évaluation des champs extraits lorsque les annotations permettent une comparaison champ par champ.
- Latence : temps moyen par ticket, en précisant le matériel et les conditions de mesure.

La normalisation (casse, espaces, ponctuation, séparateurs décimaux) doit être identique pour toutes les méthodes et décrite dans le rapport.

## 6. Règles de validité

- Ne pas répartir les crops d'un même ticket entre train, validation et test.
- Ne pas ajuster les paramètres à partir des résultats du jeu de test.
- Comparer les moteurs sur les mêmes images.
- Conserver les sorties brutes avant toute correction manuelle.
- Documenter les versions de bibliothèques, les modèles, les paramètres et la graine utilisée.
- Ne pas annoncer de scores avant l'exécution réelle des expériences.

## 7. Répartition de l'équipe

- **Aziz — Données :** téléchargement, exploration, contrôle des annotations, partitions et documentation dataset.
- **Achraf — Computer Vision :** méthodes OpenCV, pipeline de prétraitement, expériences d'ablation et étude CRNN en extension.
- **Wael — OCR/application :** intégration Tesseract et PaddleOCR, extraction des champs, interface Streamlit et export.

Les trois membres participent à l'analyse des résultats, aux tests, au rapport et à la démonstration.

## 8. Périmètre

**MVP :** SROIE, Tesseract, PaddleOCR, trois variantes d'image, CER/WER, extraction des champs, F1/exact-match et démonstrateur Streamlit.

**Extensions possibles :** CRNN entraîné ou affiné, dataset CORD, test complémentaire de tickets français/arabe collectés avec autorisation et anonymisation.
