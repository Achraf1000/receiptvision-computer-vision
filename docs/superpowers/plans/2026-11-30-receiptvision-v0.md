# ReceiptVision v0 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal :** Une version 0 basique qui tourne de bout en bout : SROIE → prétraitement → Tesseract → CER/WER + exact-match des champs, sur une partition val, avec la démo Streamlit existante. Les autres fonctionnalités sont volontairement laissées pour plus tard (liste dans le README §12).

**Architecture :** Les modules restent à plat dans `src/` et s'importent directement (`pythonpath = ["src"]` pour pytest, `src/` sur le chemin pour `streamlit run src/app.py` et `python src/run_experiment.py`). Aucun changement de structure : la mise en paquet est reportée (Task 1 du plan complet).

**Tech Stack :** Python 3.12, OpenCV, pandas, jiwer, pytesseract + Tesseract 5.5, `datasets` (Hugging Face), Streamlit, pytest.

**Spec :** [`README.md`](../../../README.md), [`docs/methodology.md`](../../methodology.md). Plan complet dont ce v0 est un sous-ensemble : [`2026-11-30-receiptvision-realisation.md`](2026-11-30-receiptvision-realisation.md).

## Global Constraints

- « Ne pas committer les images ni les archives du dataset. » Le cache HF va dans `data/raw/hf_cache/` (déjà ignoré via `data/raw/`).
- « Ne jamais mélanger les crops d'un même ticket entre train/validation/test. » La partition se fait au niveau du ticket.
- « Ne pas régler les hyperparamètres en consultant les résultats du test. » val = 15 % du train officiel, graine 42 ; `--split test` exige `--confirm-test`.
- « Normaliser le texte de manière identique pour toutes les méthodes et documenter les règles » : NFKC, majuscules, espaces réduits (docstring de `src/metrics.py`).
- « Publier les versions de bibliothèques, modèles, partitions et graines » : chaque run écrit commit, version de Tesseract et révision du dataset dans `results/runs/<exp_id>.json`.
- Champs : `company`, `date`, `address`, `total`.
- « Aucun score ne sera annoncé avant l'exécution réelle des expériences. »

## Review Focus

1. OCR vide → CER = WER = 1.0, sans crash (`test_empty_hypothesis_scores_one`).
2. Échec OCR sur une image → ligne avec `error`, le run continue (`test_ocr_failure_is_recorded_not_fatal`).
3. Totaux sous des formes variées (`RM 1,234.50`, `9,00`) → même valeur normalisée (`test_normalize_total`).
4. Champ sans vérité terrain → jamais compté comme succès, exclu de la moyenne (`test_field_match`).
5. Tesseract absent du PATH sur Windows → détecté dans `C:\Program Files\Tesseract-OCR` ou via `TESSERACT_CMD`.

---

### Task 1 : Pipeline v0 (code et tests)

**Files :**
- Modify : `pyproject.toml` (`pythonpath = ["src"]`), `requirements.txt` (+ `datasets>=3.0,<5.0`), `src/config.py`, `src/ocr_tesseract.py`, `src/metrics.py`, `tests/test_preprocessing.py` (import direct), `README.md` §12
- Create : `src/sroie.py`, `src/run_experiment.py`, `tests/test_metrics.py`, `tests/test_pipeline.py`

**Interfaces :**
- `config` : `PREPROCESS_MODES`, `FIELDS`, `SROIE_REPO = "jsdnrs/ICDAR2019-SROIE"`, `HF_CACHE_DIR`, `SEED = 42`, `VAL_FRACTION = 0.15`, `TESSERACT_CMD` (env → PATH → chemin Windows par défaut).
- `ocr_tesseract.run_tesseract(image, lang="eng", psm=6) -> dict` : **un seul** appel `image_to_data`, BGR → RGB, clés `engine, text, words, elapsed_s`. `words_to_text(words) -> str` regroupe par `(block_num, par_num, line_num)`. L'appelant `src/app.py` utilise `text` et `words` : format inchangé.
- `metrics` : `normalize_text`, `text_metrics` (hypothèse vide → 1.0/1.0, référence vide → `ValueError`), `normalize_field` (total en `0.00`), `field_match` (faux si pas de vérité terrain).
- `sroie` : `val_keys(train_keys, fraction, seed) -> set[str]`, `iter_sroie(split, limit) -> Iterator[dict]` avec les clés `key, image (BGR), reference ("\n".join(words)), entities`.
- `run_experiment` : `evaluate_receipt(receipt, mode, psm) -> dict` et le CLI `python src/run_experiment.py --split val [--modes …] [--psm 6] [--limit N] [--confirm-test]`. Sorties : `results/tables/<exp_id>.csv` et `results/runs/<exp_id>.json`.

- [ ] **Step 1 :** `pytest -q` → tous les tests passent (le test Tesseract réel est sauté seulement si Tesseract est introuvable).
- [ ] **Step 2 :** Smoke test : `python src/run_experiment.py --split val --limit 3` → les deux fichiers de sortie sont créés et le résumé s'affiche pour les 3 modes.
- [ ] **Step 3 : Commit** `feat: v0 pipeline (SROIE val split, single-pass Tesseract, normalized metrics, experiment runner)`

### Task 2 : Exécution v0 sur val et consignation

**Files :** Modify `results/README.md` ; Generated, committed : `results/tables/tesseract_psm6_val.csv`, `results/runs/tesseract_psm6_val.json`

- [ ] **Step 1 :** `python src/run_experiment.py --split val` (environ 94 tickets × 3 modes).
- [ ] **Step 2 :** Ajouter à `results/README.md` une section « v0 — Tesseract sur val ». Pour chaque mode : CER et WER (moyenne ± écart-type), temps OCR moyen et exact-match par champ, recopiés du JSON. Y joindre le commit, la date et les limites (adresse non extraite, dates non normalisées, val et non test).
- [ ] **Step 3 : Commit** `docs: v0 Tesseract results on validation split`
