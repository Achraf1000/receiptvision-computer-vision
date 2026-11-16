# Méthodologie expérimentale

## Question de recherche

Dans quelle mesure le prétraitement d'image influence-t-il les performances de différents moteurs OCR sur des tickets de caisse, et quelle amélioration peut être apportée par l'adaptation d'un reconnaisseur de texte ?

## Hypothèses à tester

- H1 : CLAHE et/ou le seuillage adaptatif améliorent la transcription de certains tickets dégradés, mais pas nécessairement de toutes les images.
- H2 : le meilleur moteur dépend du type de dégradation ; aucun moteur ne doit être déclaré supérieur sans mesurer CER, WER et latence sur le même jeu de test.
- H3 : l'adaptation d'un reconnaisseur sur les crops SROIE peut réduire les erreurs sur le domaine des tickets anglais, sous réserve d'un entraînement et d'une validation sans fuite de données.

## Protocole

1. Télécharger la version choisie de SROIE et consigner sa version/date/source.
2. Explorer les images et contrôler les annotations ; établir une liste des fichiers retenus et exclus.
3. Préserver les partitions officielles si elles existent. Sinon, découper par document avec une graine fixe, publier les identifiants et réserver le test jusqu'à la fin.
4. Construire les baselines Tesseract et PaddleOCR sur l'image originale.
5. Rejouer exactement les mêmes images avec CLAHE et seuillage adaptatif.
6. Évaluer la transcription par CER/WER, l'extraction par exact-match champ par champ et la latence par image.
7. Analyser manuellement un échantillon d'erreurs : caractères confondus, petits caractères, rotations, faible contraste et mauvaise segmentation.
8. En extension, générer des crops de mots à partir des polygones d'entraînement uniquement et entraîner/affiner un CRNN avec CTC. Comparer sur le même test tenu à l'écart.
9. Présenter les résultats moyens et la dispersion ; distinguer les performances OCR, extraction et rapidité.

## Règles de validité

- Ne jamais mélanger les crops d'un même ticket entre train/validation/test.
- Ne pas régler les hyperparamètres en consultant les résultats du test.
- Normaliser le texte de manière identique pour toutes les méthodes et documenter les règles (casse, espaces, ponctuation, séparateurs décimaux).
- Publier les versions de bibliothèques, modèles, partitions et graines.
- Ne pas présenter les champs heuristiques comme fiables sans évaluation sur les annotations.

## Périmètre MVP et extensions

**MVP obligatoire :** SROIE, Tesseract, PaddleOCR, trois conditions d'image (originale, CLAHE, seuillage), CER/WER, extraction de champs et interface Streamlit.

**Extension :** CRNN adapté ; CORD comme test de transfert ; documents français/arabe collectés avec consentement et anonymisés.
