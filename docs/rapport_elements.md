# Éléments pour le rapport — mise à jour du 12/12/2026

Ce document rassemble, section par section, ce qui peut être repris dans le rapport final. Tous les chiffres viennent des runs enregistrés dans `results/` (partition de **validation**, 94 tickets) ; aucun résultat sur le test n'existe encore.

## 1. Données

**Jeu de données.** ICDAR 2019 SROIE (*Scanned Receipts OCR and Information Extraction*), licence CC BY 4.0 : tickets de caisse scannés de commerces malaisiens, en anglais. Chaque ticket est annoté par segments de ligne (texte + boîte englobante) et par quatre champs clés : `company`, `date`, `address`, `total`.

**Partition.** Les 626 tickets d'entraînement officiels sont découpés au niveau du ticket : 532 pour l'entraînement et 94 pour la validation (15 %, graine 42). Les 347 tickets de test officiels sont réservés à une évaluation unique, après gel de la configuration. L'entraînement compte 28 709 lignes annotées (54 par ticket en moyenne), qui serviront à entraîner le CRNN.

**Défaut détecté dans la source initiale, et correction.** La première version utilisée (`jsdnrs/ICDAR2019-SROIE` sur Hugging Face) tronque le texte de chaque ligne à la première virgule : la ligne « 12, JALAN TAMPOI 7/4,KAWASAN PERINDUSTRIAN » y devient « 12 », alors que sa boîte couvre toute la largeur. Nous l'avons repéré en comparant les adresses annotées au texte des lignes : pour 554 tickets d'entraînement sur 626, la partie de l'adresse qui suit la première virgule est absente de la référence. Conséquence : le CER était surestimé, puisque le moteur OCR était pénalisé pour du texte qui manquait dans la « vérité ».

Nous utilisons désormais `rth/sroie-2019-v2` (révision `ede4bd3`), issue du téléchargement officiel ICDAR, avec le texte complet des lignes et les doublons retirés (626 tickets d'entraînement, 347 de test au lieu de 361). Cette version n'a pas d'identifiant de ticket ; nous avons rapproché chaque ticket de sa clé SROIE par ses champs (`company`, `date`, `total`) et la taille de son image, puis, pour les cas ambigus (12 en entraînement, 4 en test), par comparaison des pixels. Tous les tickets ont retrouvé leur clé, ce qui conserve exactement la même partition de validation. La table de correspondance est versionnée (`data/manifests/sroie_v2_keys.csv`).

*Enseignement à souligner :* un jeu de données public « nettoyé » doit être contrôlé avant usage ; ici, le contrôle croisé entre deux types d'annotations (champs et lignes) a révélé l'erreur.

## 2. Méthodologie

**Pipeline.** Image → prétraitement (original, niveaux de gris + CLAHE, seuillage adaptatif) → OCR → extraction des quatre champs → évaluation.

**Moteurs OCR.**
- Tesseract 5.5 (`--oem 3 --psm 6`, anglais, CPU) : un seul appel par image, texte reconstruit ligne par ligne.
- PaddleOCR 3.8 (PaddlePaddle 3.2, CPU), modèles fixés explicitement (`PP-OCRv5_mobile_det` + `en_PP-OCRv5_mobile_rec`) pour la reproductibilité, sans classification d'orientation ni redressement. Les segments détectés sont regroupés en lignes horizontales. Modèles pré-entraînés, utilisés sans réentraînement.
- CRNN (CNN + BiLSTM + CTC) : architecture prête mais non entraînée, faute de ressources (GPU de 4 Go, connexion trop limitée pour installer PyTorch avec CUDA) ; reste une perspective.

**Référence en ordre de lecture.** SROIE annote un libellé et son montant comme deux segments (« TOTAL : » et « 4.25 ») dont l'ordre dans le fichier n'est pas toujours celui de la lecture. Avant le calcul du CER, les segments de référence sont regroupés en lignes horizontales, de gauche à droite, comme le sont les sorties des moteurs.

**Normalisation** (identique pour toutes les méthodes, `src/metrics.py`).
- Texte : Unicode NFKC, majuscules, espaces réduits ; ponctuation conservée.
- Date : convertie en AAAA-MM-JJ (formats JJ/MM/AA(AA), JJ-MM-AA(AA), JJ MOI AA(AA), AAAA-MM-JJ).
- Total : chiffres seuls, format « 0.00 » (« RM 1,234.50 » → « 1234.50 »).
- Commerçant et adresse : seuls lettres et chiffres sont comparés, car les annotations elles-mêmes alternent « . » et « , » (« JALAN SR 1/9. » dans le texte, « 1/9, » dans le champ).

**Extraction des champs.** Règles explicables, sans apprentissage, réglées uniquement sur la validation :
- commerçant : première ligne de l'en-tête portant un indice d'entreprise (SDN, BHD, ENTERPRISE, RESTAURANT…), avec recollage d'un nom coupé sur deux lignes et retrait du numéro d'immatriculation ;
- adresse : lignes qui suivent le commerçant, jusqu'au code postal à 5 chiffres et au nom d'État, en s'arrêtant sur TEL, GST, INVOICE… ;
- date : premier motif de date reconnu, y compris avec le mois en lettres ;
- total : niveau de mot-clé le plus fiable (ROUNDED TOTAL > GRAND TOTAL > TOTAL AMOUNT/PAYABLE > NETT TOTAL > TOTAL), puis le plus grand montant de ce niveau, ce qui écarte la TVA et les tableaux récapitulatifs GST.

**Métriques.** CER et WER (transcription), exact-match par champ (extraction), temps OCR par image (faisabilité).

## 3. Résultats intermédiaires (validation, 94 tickets)

**Tesseract × prétraitement.**

| Prétraitement | CER moyen ± σ | CER médian | WER moyen | Temps OCR moyen |
|---|---|---|---|---|
| Image originale | **0.138 ± 0.120** | 0.107 | 0.391 | 0.62 s |
| Gris + CLAHE | 0.152 ± 0.135 | 0.121 | 0.427 | 0.46 s |
| Seuillage adaptatif | 0.215 ± 0.149 | 0.180 | 0.561 | 0.43 s |

Avec la référence tronquée, le CER de l'image originale était de 0.263 : la correction des données le divise par près de deux. Le classement des prétraitements, lui, ne change pas.

**Effet du prétraitement, ticket par ticket (hypothèse H1).** Par rapport à l'image originale, avec une tolérance de ±0.01 de CER, CLAHE améliore 25 tickets, en laisse 33 équivalents et en dégrade 36 ; le seuillage adaptatif en améliore 13, en laisse 8 équivalents et en dégrade 73. Le prétraitement aide donc une partie des tickets mais pas la majorité, ce qui va dans le sens de H1.

**Extraction des champs : part des tickets exactement justes.**

| Champ | Sur le texte de référence | Après OCR Tesseract (image originale) |
|---|---|---|
| Date | 98 % | 82 % |
| Total | 93 % | 67 % |
| Commerçant | 93 % | 48 % |
| Adresse | 73 % | 37 % |

La colonne « texte de référence » isole la qualité des règles ; l'écart avec la colonne OCR mesure ce que coûtent les erreurs de transcription. Pour mémoire, la première version (première ligne = commerçant, pas d'adresse) obtenait 19 % / 69 % / 0 % / 56 % (commerçant / date / adresse / total) après OCR, avec la référence tronquée.

**PaddleOCR × prétraitement.**

| Prétraitement | CER moyen ± σ | CER médian | WER moyen | Temps OCR moyen |
|---|---|---|---|---|
| Image originale | **0.040 ± 0.042** | 0.028 | 0.148 | 3.42 s |
| Gris + CLAHE | 0.048 ± 0.046 | 0.038 | 0.164 | 3.27 s |
| Seuillage adaptatif | 0.071 ± 0.073 | 0.046 | 0.236 | 3.45 s |

Sur la validation, PaddleOCR divise le CER par 3,4 par rapport à Tesseract (0.040 contre 0.138), pour un temps OCR environ 5 fois plus long sur CPU. Les champs exacts après OCR PaddleOCR (image originale) sont : commerçant 77 %, date 98 %, adresse 61 %, total 86 %.

**Outils.** Une page « Tableau de bord » de l'application Streamlit présente ces statistiques (synthèse, distribution du CER et du temps, champs exacts, répartition des tickets par qualité de lecture, effet du prétraitement, métadonnées des runs) et intégrera automatiquement les runs PaddleOCR et CRNN.

## 4. Discussion

- **La qualité des données conditionne toute l'évaluation.** Une erreur d'annotation silencieuse doublait le CER mesuré ; elle aurait aussi appris au CRNN des étiquettes fausses.
- **Le prétraitement n'apporte pas de gain moyen** sur ces scans, déjà propres : son intérêt est ciblé sur certains tickets, d'où la piste d'un choix adaptatif par image.
- **L'OCR est le goulot de l'extraction** : les règles atteignent 93 % sur le commerçant à partir du texte exact, 48 % après OCR. Améliorer la reconnaissance (PaddleOCR, CRNN) est donc le levier principal.
- **Le temps OCR** varie avec la charge de la machine : il ne se compare qu'au sein d'un même run.

## 5. Limites et travail restant

- Les règles d'extraction ont été réglées sur les 94 tickets de validation : leurs scores sont optimistes tant que le test n'est pas passé.
- PaddleOCR doit encore être exécuté sur la validation (téléchargement des modèles nécessaire).
- Réglage du mode de segmentation de Tesseract et de la taille de bloc du seuillage, sur la validation.
- CRNN : extraction des lignes, entraînement CTC, comparaison des trois reconnaisseurs sur les mêmes lignes.
- Gel de la configuration, puis évaluation unique sur le test.
- Les runs de cette mise à jour ont été produits avant commit (`dirty: true` dans les métadonnées) : ils seront relancés sur un état versionné pour le rapport final.
- Généralisation limitée : tickets malaisiens, en anglais uniquement.
