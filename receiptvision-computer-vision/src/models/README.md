# Modèles à implémenter

- Baselines d'inférence : Tesseract 5 et PaddleOCR (PP-OCR configuré et version consignée).
- Contribution envisagée : reconnaisseur CRNN (CNN + BiLSTM + CTC), entraîné/affiné sur les crops de mots générés à partir des polygones SROIE.

À documenter pour chaque expérience : architecture, paramètres, prétraitement, partitions, graine, durée d'entraînement, matériel, checkpoint et métriques. Ne pas versionner les poids volumineux ; publier des instructions de téléchargement ou utiliser Git LFS si nécessaire et autorisé.
