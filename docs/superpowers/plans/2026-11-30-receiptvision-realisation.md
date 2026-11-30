# ReceiptVision — Plan de réalisation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal :** Passer du squelette actuel à un pipeline OCR reproductible sur SROIE (Tesseract + PaddleOCR × 3 prétraitements), une extraction de champs évaluée, une démo Streamlit, puis en extension un CRNN comparé au niveau des lignes.

**Architecture :** Un paquet installable `receiptvision` (src-layout) expose des briques pures et testables : chargement du dataset, prétraitement, moteurs OCR derrière un contrat commun (`OcrEngine` → `OcrResult`), métriques, extraction, évaluation. Des scripts CLI minces dans `scripts/` orchestrent les expériences et écrivent des artefacts versionnables (`results/runs/*.json`, `results/tables/*.csv`). Le développement se fait sur une partition **val** tirée du train ; le **test** n'est lancé qu'une fois, après gel de la configuration.

**Tech Stack :** Python 3.12, OpenCV, NumPy, pandas, jiwer, pytesseract + Tesseract 5, PaddleOCR 3.x (PP-OCRv5 mobile, CPU), `datasets`/`huggingface_hub`, Streamlit, matplotlib, PyTorch (CRNN), pytest.

**Point de départ :** La v0 (plan 2026-11-30-receiptvision-v0.md, branche feat/v0) est le point de départ : modules à plat dans src/ ; Task 1 les déplace dans le paquet.

**Spec :** [`README.md`](../../../README.md) et [`docs/methodology.md`](../../methodology.md). Le plan s'appuie sur ces deux documents ; les exécutants lisent les trois.

## Constat de départ (analyse du dépôt au 30/11/2026)

Ce que les tâches ci-dessous corrigent :

1. **Imports incohérents** : `src/app.py` fait `from data_preprocessing import …`, tandis que les tests font `from src.data_preprocessing import …`. Le dépôt casse dès qu'un module en importe un autre. Correction : paquet installable `receiptvision` (Task 1).
2. **Latence faussée (livré en v0 : un seul appel Tesseract dans `src/ocr_tesseract.py`)** : `ocr_tesseract.py` appelle Tesseract deux fois (`image_to_data` puis `image_to_string`), ce qui double le temps mesuré en E1–E4. Il passe aussi une image BGR là où pytesseract attend du RGB. Correction : un seul appel, texte reconstruit à partir des lignes (Task 3).
3. **Pas de loader SROIE ni de partition val (livré en v0 : partition val dans `src/sroie.py`)** : HF fournit train 626 / test 361, sans validation. Sans val, on règle les paramètres sur le test, ce qui viole la règle de validité. Correction : Task 2.
4. **Les annotations SROIE sont des lignes, pas des mots** (`"TAN WOON YANN"` est un seul élément). Les « crops de mots » du README sont donc des crops de **lignes**, ce qui ne pose aucun problème pour un CRNN. Le rapport doit utiliser ce terme.
5. **SROIE est entièrement en majuscules (livré en v0 : mise en majuscules dans `src/metrics.py`)** : sans mise en majuscules commune, le CER pénalise la casse et non la reconnaissance. Correction : `normalize_text` (Task 5).
6. **Extraction naïve** : `company` = 1re ligne (souvent un nom de caissier), `address` toujours `None`, total manqué quand le montant est sur la ligne suivante, aucune évaluation. Correction : Tasks 8–9.
7. **Contradiction `.gitignore` / `results/README.md`** : les figures doivent être conservées mais `results/figures/` est ignoré. Correction : Task 1.
8. **Environnement** : Tesseract n'est pas installé, les dépendances non plus, et torch global est en build CPU alors qu'une RTX 3050 Ti (4 Go) est disponible. Correction : Tasks 1 et 13.
9. **PaddleOCR 3.x** utilise par défaut un modèle plus récent que PP-OCRv5 : les noms de modèles doivent être fixés explicitement pour être reproductibles (Task 4).
10. **E6 n'est pas comparable en l'état** : le CRNN n'a pas de détecteur. La comparaison honnête se fait sur les **mêmes crops de lignes de référence** pour les trois reconnaisseurs (Task 14).

## Global Constraints

- Python **3.12** (interpréteur installé ; README mis à jour en Task 1 : « 3.10 à 3.12 »). Repli sur 3.11 si une roue paddlepaddle manque.
- « Ne pas committer les images ni les archives du dataset. » Aucun poids (`.pt`, `.pth`, `.onnx`, `.pdparams`) dans Git.
- « Ne jamais mélanger les crops d'un même ticket entre train/validation/test. » Partition **par ticket**.
- « Ne pas régler les hyperparamètres en consultant les résultats du test. » Le dev se fait sur **val** = 15 % du train officiel, graine **42**. Le test est réservé à Task 11 et Task 14.
- « Normaliser le texte de manière identique pour toutes les méthodes et documenter les règles. »
- « Publier les versions de bibliothèques, modèles, partitions et graines. » Chaque run écrit le hash de commit et les versions dans `results/runs/<exp_id>.json`.
- Champs extraits : exactement `company`, `date`, `address`, `total`. Un champ absent vaut `None` et s'affiche « non trouvé ».
- « Aucun score ne sera annoncé avant l'exécution réelle des expériences. »
- Aucune donnée personnelle ni image de ticket dans `results/`. Seuls des identifiants SROIE (`key`) et des métriques y figurent.
- Citer SROIE (CC BY 4.0) et consigner la révision HF téléchargée.
- Identifiants de code en anglais, docstrings et documentation en français (convention existante).

## Review Focus

1. **OCR qui ne renvoie rien** (image blanche, seuillage destructeur) : on attend CER = WER = 1.0, sans crash. Test : Task 5 `test_empty_hypothesis_scores_one`.
2. **Échec OCR sur une image en cours de run** (fichier corrompu, timeout Tesseract) : la ligne est enregistrée avec `error`, le run continue, l'image est exclue des moyennes et comptée dans `n_failed`. Test : Task 6 `test_failed_image_is_recorded_not_fatal`.
3. **Image 2D (sortie CLAHE ou seuillage) envoyée à PaddleOCR**, qui attend 3 canaux : elle est convertie, pas plantée. Test : Task 4 `test_to_bgr3_converts_gray_and_bgra`.
4. **Montants et dates sous des formes variées** (`RM 1,234.50`, `9,00`, `25-12-18` contre `25/12/2018`) : ils sont comparés après normalisation. Une forme différente du même montant ou de la même date n'est pas une erreur. Test : Task 8 `test_normalize_total` et `test_normalize_date`.
5. **Ligne trop longue pour la séquence CTC** (crop étroit, texte long) : la largeur est élargie et la perte infinie neutralisée, sans `nan` dans l'entraînement. Test : Task 13 `test_dataset_width_allows_ctc`.

---

## Partie A — MVP

### Task 1 : Fondations (paquet installable, environnement, CI)

**Files :**
- Create : `src/receiptvision/__init__.py` (`__version__ = "0.1.0"`), `src/receiptvision/types.py` (`Box = tuple[int, int, int, int]`, soit x0, y0, x1, y1 en pixels), `src/receiptvision/models/__init__.py`, `tests/conftest.py`, `tests/test_package.py`, `.github/workflows/tests.yml`
- Move (`git mv`) : `src/config.py`, `src/data_preprocessing.py`, `src/extract_fields.py`, `src/metrics.py`, `src/ocr_tesseract.py`, `src/app.py`, `src/models/` → `src/receiptvision/…` (mêmes noms)
- Modify : `pyproject.toml`, `requirements.txt`, `.gitignore`, `src/receiptvision/config.py`, `src/receiptvision/app.py` (imports), `tests/test_preprocessing.py` (import), `README.md` §6–§8

**Interfaces :**
- Produces : `receiptvision.config` avec `ROOT_DIR`, `DATA_DIR`, `RESULTS_DIR`, `MODELS_DIR = ROOT_DIR / "models"`, `SROIE_DIR = DATA_DIR / "raw" / "sroie"`, `MANIFESTS_DIR = DATA_DIR / "manifests"`, `CROPS_DIR = DATA_DIR / "processed" / "crops"`, `SEED = 42`, `VAL_FRACTION = 0.15`, `FIELDS = ("company", "date", "address", "total")`, `PREPROCESS_MODES = ("original", "gray_clahe", "adaptive_threshold")`, `TESSERACT_CMD: str | None` avec la chaîne de repli de la v0 (variable d'environnement `TESSERACT_CMD`, puis `PATH`, puis `C:\Program Files\Tesseract-OCR\tesseract.exe`).
- Produces : la fixture pytest `require_tesseract` (skip si ni `shutil.which("tesseract")` ni `TESSERACT_CMD`), et les marqueurs `tesseract`, `paddle`, `torch`.

- [ ] **Step 1 : Préparer l'environnement**

```powershell
py -3.12 -m venv .venv; .venv\Scripts\activate
python -m pip install --upgrade pip
winget install --id UB-Mannheim.TesseractOCR -e   # puis ajouter C:\Program Files\Tesseract-OCR au PATH
tesseract --version                               # attendu : tesseract 5.x
```

- [ ] **Step 2 : Écrire le test qui échoue** `tests/test_package.py`

```python
def test_package_imports_without_optional_deps():
    from receiptvision import config, data_preprocessing, metrics, extract_fields
    assert config.PREPROCESS_MODES == ("original", "gray_clahe", "adaptive_threshold")
    assert config.FIELDS == ("company", "date", "address", "total")
    assert config.SEED == 42 and config.VAL_FRACTION == 0.15
```

Changer l'import de `tests/test_preprocessing.py` en `from receiptvision.data_preprocessing import preprocess_image`.

- [ ] **Step 3 : Lancer, constater l'échec** : `pytest -q` → attendu `ModuleNotFoundError: receiptvision`.

- [ ] **Step 4 : Restructurer et configurer**
  - `git mv` des modules listés ci-dessus. Dans `app.py`, utiliser `from receiptvision.<module> import …`.
  - `pyproject.toml` : `[build-system]` setuptools ≥ 68 ; `[project] name="receiptvision" version="0.1.0" requires-python=">=3.10"` ; `[tool.setuptools.packages.find] where=["src"]` ; pytest `testpaths=["tests"]` et `markers` (tesseract, paddle, torch). Retirer `pythonpath`.
  - `requirements.txt` : ajouter `datasets>=3.0,<5.0`, `huggingface_hub>=0.24,<2.0`, `scipy>=1.11,<2.0`.
  - `.gitignore` : retirer `results/figures/`.
  - README : Python « 3.10 à 3.12 », arborescence `src/receiptvision/` + `scripts/`, installation `pip install -r requirements.txt` puis `pip install -e . --no-deps`, Tesseract via `winget` et variable `TESSERACT_CMD`, lancement `streamlit run src/receiptvision/app.py`.
  - `.github/workflows/tests.yml` : ubuntu-latest, Python 3.12, `apt-get install -y tesseract-ocr`, installation des requirements, `pytest -q -m "not paddle and not torch"`.

- [ ] **Step 5 : Vérifier** : `pip install -r requirements.txt; pip install -e . --no-deps; pytest -q` → 4 passed. `streamlit run src/receiptvision/app.py` s'ouvre sans erreur d'import.

- [ ] **Step 6 : Commit** : `git commit -m "refactor: make receiptvision an installable package and fix environment setup"`

---

### Task 2 : Dataset SROIE (téléchargement, loader, partitions)

**Files :**
- Create : `src/receiptvision/dataset.py`, `scripts/download_sroie.py`, `tests/test_dataset.py`
- Modify : `data/README.md` (disposition locale et révision), `notebooks/01_dataset_exploration.ipynb` (utilise `load_receipts` et `dataset_stats`)
- Generated, committed : `data/manifests/sroie_source.json`, `data/manifests/splits.csv`, `data/manifests/excluded.csv`

**Interfaces :**
- Consumes : `config.SROIE_DIR`, `MANIFESTS_DIR`, `SEED`, `VAL_FRACTION` ; `receiptvision.types.Box`.
- Produces :
  - `@dataclass(frozen=True) class Receipt` avec les champs `key: str`, `split: str` ("train", "val" ou "test"), `image_path: Path`, `width: int`, `height: int`, `lines: tuple[str, ...]`, `boxes: tuple[Box, ...]` et `entities: dict[str, str]`, plus la propriété `reference_text -> str` (`"\n".join(lines)`).
  - `validate_annotation(ann: dict) -> list[str]` : liste de problèmes, vide si valide.
  - `write_receipt(root: Path, source_split: str, key: str, image_bytes: bytes, ann: dict) -> None`
  - `make_splits(train_keys: Sequence[str], test_keys: Sequence[str], val_fraction: float = 0.15, seed: int = 42) -> pd.DataFrame` : colonnes `key, source_split, split`, triées par `key`.
  - `load_receipts(split: str, root: Path = SROIE_DIR, manifest: Path = MANIFESTS_DIR / "splits.csv", limit: int | None = None) -> list[Receipt]`
  - `dataset_stats(receipts: Iterable[Receipt]) -> pd.DataFrame` : colonnes `key, split, width, height, n_lines, n_chars, has_company, has_date, has_address, has_total`.
- Disposition locale (fixe) : `{root}/{source_split}/images/{key}.jpg` et `{root}/{source_split}/annotations/{key}.json`. Le JSON contient les clés `key, width, height, words, bboxes, entities`.

- [ ] **Step 1 : Écrire les tests qui échouent** (`tests/test_dataset.py`)

```python
def test_validate_annotation_accepts_valid(): assert validate_annotation(VALID) == []
def test_validate_annotation_detects_length_mismatch():  # 2 words, 1 bbox
    assert any("length" in p for p in validate_annotation(MISMATCH))
def test_validate_annotation_flags_degenerate_box():     # bbox [10, 0, 10, 5]
    assert any("degenerate" in p for p in validate_annotation(DEGENERATE))
def test_make_splits_is_deterministic_and_disjoint():
    df = make_splits([f"T{i:03d}" for i in range(100)], [f"S{i:03d}" for i in range(50)])
    assert df.split.value_counts().to_dict() == {"train": 85, "test": 50, "val": 15}
    assert df.equals(make_splits([f"T{i:03d}" for i in range(100)], [f"S{i:03d}" for i in range(50)]))
    assert df.key.is_unique and set(df[df.split == "val"].source_split) == {"train"}
def test_load_receipts_roundtrip(tmp_path):  # 2 tickets écrits avec write_receipt + manifest
    r = load_receipts("train", root=tmp_path / "sroie", manifest=tmp_path / "splits.csv")[0]
    assert r.reference_text == "SHOP SDN BHD\nTOTAL 9.00"
    assert r.boxes[0] == (0, 0, 40, 10)        # bbox [0,0,999,10] bornée à width=40
def test_dataset_stats_columns(): ...          # colonnes exactes listées ci-dessus
```

- [ ] **Step 2 : Lancer, constater l'échec** : `pytest tests/test_dataset.py -q` → ImportError.

- [ ] **Step 3 : Implémenter `dataset.py`**

Règles de validation (le reste est laissé à l'implémenteur) :
- Problèmes bloquants : `len(words) != len(bboxes)`, aucun mot, boîte dégénérée (x0 ≥ x1 ou y0 ≥ y1).
- Une boîte qui sort de l'image n'est **pas** un problème : elle est bornée au chargement.
- Une entité manquante n'est pas un problème non plus : le champ n'est simplement pas évalué.
- `make_splits` : tirer `round(len(train) * val_fraction)` clés via `random.Random(seed).sample(sorted(train_keys), k)`. Le tirage porte sur **toutes** les clés train officielles, **avant** l'exclusion des annotations invalides (les clés exclues sont ensuite retirées de la partition où elles tombent) : val reste identique à `val_keys` de la v0 et les résultats v0 restent comparables.

- [ ] **Step 4 : Lancer, constater le succès** : `pytest tests/test_dataset.py -q` → 6 passed.

- [ ] **Step 5 : Écrire `scripts/download_sroie.py`**

Le script, lancé par `python scripts/download_sroie.py`, procède ainsi :
1. Lire la révision via `HfApi().dataset_info("jsdnrs/ICDAR2019-SROIE").sha`.
2. Charger chaque split avec `load_dataset(..., split=s, revision=sha)`, puis `cast_column("image", datasets.Image(decode=False))`. On écrit ainsi les **octets JPEG d'origine**, sans ré-encodage.
3. Lire la largeur et la hauteur depuis `image_size`.
4. Valider chaque annotation, écrire les tickets valides et consigner les autres dans `excluded.csv` (`key, source_split, reason`).
5. Écrire `splits.csv` avec `make_splits` (tirage de val sur toutes les clés train avant exclusion, cf. Step 3), puis `sroie_source.json` (`repo, revision, downloaded_at, license: "CC-BY-4.0", counts`).

- [ ] **Step 6 : Exécuter et vérifier** : le script affiche environ 626 train et 361 test avant exclusion. Ensuite, `python -c "from receiptvision.dataset import load_receipts; print(len(load_receipts('val')))"` → environ 94. Le notebook 01 s'exécute de bout en bout.

- [ ] **Step 7 : Commit** : `git add src/receiptvision/dataset.py scripts/download_sroie.py tests/test_dataset.py data/manifests data/README.md notebooks/01_dataset_exploration.ipynb`, puis `git commit -m "feat: SROIE download, loader and ticket-level splits"`.

---

### Task 3 : Contrat OCR et adaptateur Tesseract

**Files :**
- Create : `src/receiptvision/ocr/__init__.py`, `src/receiptvision/ocr/base.py`, `tests/test_ocr_base.py`, `tests/test_tesseract_engine.py`
- Move + rewrite : `src/receiptvision/ocr_tesseract.py` → `src/receiptvision/ocr/tesseract_engine.py`
- Modify : `src/receiptvision/app.py` (utilise `get_engine("tesseract")`, `result.lines`, `result.text`)

**Interfaces :**
- Consumes : `receiptvision.types.Box`.
- Produces (`ocr/base.py`) :
  - `@dataclass(frozen=True) class OcrLine` : `text: str`, `score: float` (0–1, `-1.0` si inconnu), `box: Box`.
  - `@dataclass(frozen=True) class OcrResult` : `engine: str`, `lines: tuple[OcrLine, ...]`, `elapsed_s: float`, et la propriété `text` (`"\n".join(l.text for l in lines)`).
  - `class OcrEngine(Protocol)` : `name: str` ; `recognize(self, image: np.ndarray) -> OcrResult` ; `version(self) -> str`.
- Produces (`ocr/__init__.py`) : `get_engine(name: str, **kwargs) -> OcrEngine` reconnaît `"tesseract"` et `"paddleocr"` (import paresseux) et lève `ValueError` pour tout autre nom.
- Produces (`ocr/tesseract_engine.py`) : `TesseractEngine(lang: str = "eng", psm: int = 6, tesseract_cmd: str | None = config.TESSERACT_CMD)` et `group_words_into_lines(data: dict[str, list]) -> list[OcrLine]`.

- [ ] **Step 1 : Écrire les tests qui échouent**

```python
def test_group_words_into_lines_merges_same_line():
    # TOTAL (conf 90, line 1, 10,5,40,10) ; 9.00 (conf 80, line 1, 60,6,30,10) ; "" ; THANK (conf -1, line 2)
    lines = group_words_into_lines(DATA)
    assert [l.text for l in lines] == ["TOTAL 9.00", "THANK"]
    assert lines[0].box == (10, 5, 90, 16)
    assert lines[0].score == pytest.approx(0.85) and lines[1].score == -1.0
def test_ocr_result_text_joins_lines(): assert OcrResult("x", (L1, L2), 0.1).text == "A\nB"
def test_get_engine_unknown_raises(): pytest.raises(ValueError, get_engine, "nope")
@pytest.mark.tesseract
def test_tesseract_reads_rendered_text(require_tesseract):
    # image blanche 120x500, cv2.putText("TOTAL 12.50", (10, 70), FONT_HERSHEY_SIMPLEX, 1.5, 0, 3)
    res = TesseractEngine().recognize(img)
    assert "TOTAL" in res.text.upper() and "12.50" in res.text and res.elapsed_s > 0
    assert TesseractEngine().version().startswith("5")
```

- [ ] **Step 2 : Lancer, constater l'échec** : `pytest tests/test_ocr_base.py tests/test_tesseract_engine.py -q`.

- [ ] **Step 3 : Implémenter**
  - Regrouper les mots par `(block_num, par_num, line_num)` dans l'ordre d'apparition. Le score d'une ligne est la moyenne des `conf / 100` positifs, ou `-1.0` s'il n'y en a aucun.
  - `recognize` : convertir BGR → RGB si l'image a 3 canaux, faire **un seul** appel `image_to_data(config=f"--oem 3 --psm {psm}")` chronométré avec `time.perf_counter`.
  - `version()` renvoie `str(pytesseract.get_tesseract_version())`.

- [ ] **Step 4 : Lancer, constater le succès** (4 passed). Vérifier aussi l'app à la main.

- [ ] **Step 5 : Commit** : `git commit -m "feat: OCR engine contract and single-pass Tesseract adapter"`

---

### Task 4 : Adaptateur PaddleOCR

**Files :**
- Create : `src/receiptvision/ocr/paddle_engine.py`, `tests/test_paddle_engine.py`, `scripts/probe_paddle.py`
- Modify : `requirements-paddle.txt` (version exacte épinglée après installation), `models/README.md` (modèles, version, licence Apache-2.0)

**Interfaces :**
- Consumes : `OcrLine`, `OcrResult` (Task 3).
- Produces :
  - `PaddleOcrEngine(det_model: str = "PP-OCRv5_mobile_det", rec_model: str = "en_PP-OCRv5_mobile_rec", device: str = "cpu")`. Le constructeur appelle `PaddleOCR(text_detection_model_name=…, text_recognition_model_name=…, use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False, device=device)`.
  - `to_bgr3(image: np.ndarray) -> np.ndarray`
  - `parse_paddle_result(res_json: dict) -> list[OcrLine]` : accepte `{"res": {...}}` comme `{...}` et utilise `rec_texts`, `rec_scores`, `rec_boxes`.

- [ ] **Step 1 : Installer et sonder l'API réelle**

```powershell
python -m pip install paddlepaddle==3.2.0 -i https://www.paddlepaddle.org.cn/packages/stable/cpu/
python -m pip install "paddleocr>=3.0,<4.0"
python scripts/probe_paddle.py   # affiche paddleocr.__version__, res.json.keys(), un extrait de rec_texts et rec_boxes
```

Le script de sonde vérifie trois choses : l'imbrication réelle de `res.json`, que `predict()` sur un ndarray BGR donne les mêmes `rec_texts` que sur le chemin du fichier, et la version installée. Épingler ensuite `paddleocr==<version>` et `paddlepaddle==3.2.0` dans `requirements-paddle.txt`.

- [ ] **Step 2 : Écrire les tests qui échouent**

```python
def test_parse_paddle_result_nested_and_flat():
    flat = {"rec_texts": ["TOTAL", "9.00"], "rec_scores": [0.98, 0.91], "rec_boxes": [[1, 2, 30, 12], [40, 2, 60, 12]]}
    for payload in (flat, {"res": flat}):
        lines = parse_paddle_result(payload)
        assert [l.text for l in lines] == ["TOTAL", "9.00"] and lines[1].box == (40, 2, 60, 12)
def test_parse_paddle_result_empty(): assert parse_paddle_result({"rec_texts": [], "rec_scores": [], "rec_boxes": []}) == []
def test_to_bgr3_converts_gray_and_bgra():
    assert to_bgr3(np.zeros((10, 20), np.uint8)).shape == (10, 20, 3)
    assert to_bgr3(np.zeros((10, 20, 4), np.uint8)).shape == (10, 20, 3)
@pytest.mark.paddle
def test_paddle_reads_rendered_text(): ...  # même image que Task 3 ; pytest.importorskip("paddleocr")
```

- [ ] **Step 3 : Lancer, constater l'échec.** **Step 4 : Implémenter** (`paddleocr` importé dans `__init__` seulement ; `version()` renvoie `f"paddleocr {v} / {det_model} + {rec_model}"`). **Step 5 : Lancer** `pytest tests/test_paddle_engine.py -q` → 4 passed.

- [ ] **Step 6 : Commit** : `git commit -m "feat: PaddleOCR 3.x adapter pinned to PP-OCRv5 mobile"`

---

### Task 5 : Métriques de transcription

**Files :** Modify `src/receiptvision/metrics.py` ; Create `tests/test_metrics.py`

**Interfaces :**
- Produces :
  - `normalize_text(text: str | None) -> str` : NFKC, majuscules, tout espacement (retours à la ligne compris) réduit à un seul espace, puis strip.
  - `text_metrics(reference: str, hypothesis: str) -> dict[str, float]` : renvoie les clés `cer` et `wer`, calculées sur les textes normalisés. Lève `ValueError` si la référence normalisée est vide, et renvoie `{"cer": 1.0, "wer": 1.0}` si l'hypothèse normalisée est vide.
  - `summarize(df: pd.DataFrame, group_cols: list[str], value_cols: list[str]) -> pd.DataFrame` : colonnes aplaties `<col>_mean`, `<col>_std`, `<col>_median`, avec les NaN ignorés.

- [ ] **Step 1 : Écrire les tests qui échouent**

```python
def test_normalize_text_case_and_whitespace(): assert normalize_text("  Total\n\t9.00 ") == "TOTAL 9.00"
def test_metrics_identical_after_normalization(): assert text_metrics("TOTAL 9.00", "total   9.00") == {"cer": 0.0, "wer": 0.0}
def test_metrics_known_values():
    assert text_metrics("ABCD", "ABXD")["cer"] == pytest.approx(0.25)
    assert text_metrics("A B", "A C")["wer"] == pytest.approx(0.5)
def test_empty_hypothesis_scores_one(): assert text_metrics("ABC", "  ") == {"cer": 1.0, "wer": 1.0}
def test_empty_reference_raises(): pytest.raises(ValueError, text_metrics, " ", "A")
def test_summarize_groups(): ...  # 2 groupes → cer_mean attendus ; une valeur NaN ignorée
```

- [ ] **Step 2 : Échec → Step 3 : Implémenter → Step 4 :** `pytest tests/test_metrics.py -q` → 6 passed. Le CER n'est pas plafonné à 1 (les insertions comptent) ; c'est à documenter dans le docstring.

- [ ] **Step 5 : Commit** : `git commit -m "feat: documented text normalization and CER/WER metrics"`

---

### Task 6 : Runner d'expériences E1–E4

**Files :** Create `src/receiptvision/experiments.py`, `scripts/run_ocr.py`, `tests/test_experiments.py`

**Interfaces :**
- Consumes : `Receipt`, `load_receipts` (T2) ; `OcrEngine`, `get_engine` (T3) ; `preprocess_image` ; `text_metrics`, `summarize` (T5).
- Produces :
  - `@dataclass(frozen=True) class RunConfig` : `engine: str`, `preprocess: str`, `split: str`, `limit: int | None = None`.
  - `experiment_id(cfg: RunConfig) -> str` → `f"{engine}__{preprocess}__{split}"`, avec le suffixe `__n{limit}` si `limit` est défini.
  - `run_ocr_experiment(receipts: Sequence[Receipt], engine: OcrEngine, cfg: RunConfig, results_dir: Path = RESULTS_DIR) -> pd.DataFrame`
  - `collect_environment(engine: OcrEngine) -> dict` : commit (`git rev-parse HEAD`, ou `"unknown"`), drapeau `dirty`, version de Python, versions de numpy, opencv, pytesseract et paddleocr (si importables), et `engine.version()`.
  - `check_split_allowed(split: str, confirm_test: bool) -> None` : lève `ValueError` si `split == "test"` et que `confirm_test` est faux.
- Artefacts (schéma figé ; Task 8 les relit) :
  - `results/predictions/{exp_id}.jsonl` (ignoré par Git) : une ligne JSON par ticket `{"key", "text", "lines": [{"text", "score", "box"}], "t_preprocess_s", "t_ocr_s", "error"}`.
  - `results/tables/{exp_id}.csv` : `key, split, engine, preprocess, cer, wer, t_preprocess_s, t_ocr_s, n_lines, error`.
  - `results/runs/{exp_id}.json` : `config`, `environment`, `n`, `n_failed`, `summary{cer_mean, cer_std, cer_median, wer_mean, wer_std, wer_median, t_ocr_mean}`, `started_at`, `finished_at`.

- [ ] **Step 1 : Écrire les tests qui échouent** (avec un `FakeEngine` qui renvoie un texte fixe par ticket et lève une exception pour le ticket `"BAD"`)

```python
def test_run_writes_three_artifacts(tmp_path): ...       # jsonl, csv, json présents ; colonnes du CSV exactes
def test_failed_image_is_recorded_not_fatal(tmp_path):
    df = run_ocr_experiment([OK, BAD], FakeEngine(), CFG, tmp_path)
    assert df.set_index("key").loc["BAD", "error"] != "" and np.isnan(df.set_index("key").loc["BAD", "cer"])
def test_summary_excludes_failed(tmp_path):
    run = json.loads((tmp_path / "runs" / f"{experiment_id(CFG)}.json").read_text())
    assert run["n"] == 2 and run["n_failed"] == 1 and run["summary"]["cer_mean"] == pytest.approx(0.0)
def test_check_split_allowed_blocks_test(): pytest.raises(ValueError, check_split_allowed, "test", False)
def test_experiment_id_format(): assert experiment_id(RunConfig("tesseract", "original", "val", 20)) == "tesseract__original__val__n20"
```

- [ ] **Step 2 : Échec → Step 3 : Implémenter.**
  - Un appel `engine.recognize` **non chronométré** sert d'échauffement sur le premier ticket, pour exclure le chargement des modèles de la latence.
  - `t_preprocess_s` et `t_ocr_s` sont mesurés séparément.
  - L'erreur est consignée sous la forme `repr(exc)`.
  - CLI : `python scripts/run_ocr.py --engine {tesseract,paddleocr} --preprocess <modes…> --split val [--limit N] [--confirm-test]`, avec boucle sur les modes et engine construit une seule fois.

- [ ] **Step 4 :** `pytest tests/test_experiments.py -q` → 5 passed.

- [ ] **Step 5 : Smoke test réel** : `python scripts/run_ocr.py --engine tesseract --preprocess original --split val --limit 10` → trois artefacts créés, `n_failed == 0`.

- [ ] **Step 6 : Commit** : `git commit -m "feat: reproducible OCR experiment runner with run metadata"`

---

### Task 7 : Ablations sur val, agrégation et figures (E1–E4)

**Files :** Create `src/receiptvision/reporting.py`, `scripts/make_report.py`, `tests/test_reporting.py`, `notebooks/02_error_analysis.ipynb` ; Modify `results/README.md`

**Interfaces :**
- Consumes : les artefacts de Task 6.
- Produces :
  - `load_runs(results_dir: Path, split: str) -> pd.DataFrame` : une ligne par run, colonnes `exp_id, engine, preprocess, n, n_failed, cer_mean, cer_std, wer_mean, wer_std, t_ocr_mean, commit`.
  - `per_image_delta(results_dir: Path, split: str, engine: str, base: str, variant: str) -> tuple[pd.DataFrame, dict]` : le tableau `key, cer_base, cer_variant, delta` et le dict `{n, n_improved, n_degraded, median_delta, wilcoxon_p}` (scipy). Sert à tester H1 : le prétraitement améliore certains tickets, pas tous.
  - `plot_cer_by_condition(runs: pd.DataFrame, out: Path) -> None` : barres groupées moteur × prétraitement, avec barres d'erreur = écart-type.
  - `plot_quality_vs_latency(runs: pd.DataFrame, out: Path) -> None`
  - `worst_images(results_dir: Path, exp_id: str, n: int = 20) -> pd.DataFrame`

- [ ] **Step 1 : Tests qui échouent** :
  - `test_load_runs_reads_two_runs(tmp_path)` : deux JSON factices donnent deux lignes avec les colonnes exactes.
  - `test_per_image_delta_counts` : 3 tickets avec des deltas −0.1, 0, +0.2 donnent `n_improved == 1` et `n_degraded == 1`.
  - `test_plots_write_files(tmp_path)` : backend Agg, fichiers non vides.
- [ ] **Step 2 : Échec → Step 3 : Implémenter → Step 4 : Succès** (3 passed).
- [ ] **Step 5 : Réglages autorisés, sur val uniquement** : `--psm` ∈ {4, 6} pour Tesseract et `blockSize` ∈ {15, 31, 51} pour le seuillage. La largeur des images SROIE varie de 436 à 4 960 px, ce qui rend discutable un bloc fixe de 31. Retenir le meilleur réglage sur val et le noter dans `docs/methodology.md` § Configuration gelée.
- [ ] **Step 6 : Lancer la matrice complète sur val** : 2 moteurs × 3 modes, puis `python scripts/make_report.py --split val`. Cela produit `results/tables/summary_val.csv`, `preprocess_delta_val.csv` et les figures `results/figures/cer_by_condition_val.png` et `quality_vs_latency_val.png`.
- [ ] **Step 7 : Analyse d'erreurs manuelle** (méthodologie §7) dans le notebook 02 sur `worst_images`. Catégories à relever : caractères confondus, petits caractères, rotation, contraste, segmentation.
- [ ] **Step 8 : Commit** : `git commit -m "feat: run aggregation, paired preprocessing analysis and figures (val)"`

---

### Task 8 : Évaluation de l'extraction de champs (E5)

**Files :** Create `src/receiptvision/field_eval.py`, `scripts/eval_fields.py`, `tests/test_field_eval.py`

**Interfaces :**
- Consumes : `Receipt.entities`, `Receipt.reference_text` ; `extract_key_fields(text: str) -> dict[str, str | None]` (signature existante, inchangée) ; le JSONL de Task 6.
- Produces :
  - `normalize_field(name: str, value: str | None) -> str | None`
  - `score_receipt(gold: Mapping[str, str | None], pred: Mapping[str, str | None]) -> dict[str, str]`. Un champ absent de `gold` est traité comme `None`. Valeurs possibles par champ : `"tp"`, `"fp"`, `"fn"`, `"wrong"` ou `"tn"`.
  - `load_prediction_texts(jsonl: Path) -> dict[str, str]`
  - `evaluate_extraction(receipts: Sequence[Receipt], texts: Mapping[str, str]) -> pd.DataFrame` : colonnes `key, field, gold, pred, outcome`.
  - `field_report(outcomes: pd.DataFrame) -> pd.DataFrame` : index `field`, colonnes `n_gold, exact_match, precision, recall, f1`.
- Règles (à documenter dans `docs/methodology.md`) :
  - **Tous les champs** : NFKC, majuscules, espaces réduits. Vide → `None`.
  - **date** : convertie en `YYYY-MM-DD` si elle se lit sous la forme `DD[/-.]MM[/-.]YY(YY)`, `YYYY-MM-DD` ou `DD MON YYYY`. Une année à 2 chiffres devient 20YY. Sinon, la chaîne normalisée est gardée telle quelle.
  - **total** : on retire `RM`, `$`, les espaces et les séparateurs de milliers. Une virgule décimale suivie de 2 chiffres devient un point. Résultat `f"{x:.2f}"`.
  - **Décompte des issues** : une prédiction fausse (`wrong`) compte à la fois en FP et en FN. On a donc `exact_match = tp / n_gold`, `precision = tp / (tp + fp + wrong)` et `recall = tp / (tp + fn + wrong)`.

- [ ] **Step 1 : Tests qui échouent**

```python
def test_normalize_total():
    assert normalize_field("total", "RM 1,234.50") == "1234.50"
    assert normalize_field("total", "9") == "9.00" and normalize_field("total", "9,00") == "9.00"
def test_normalize_date():
    assert normalize_field("date", "25/12/2018") == normalize_field("date", "25-12-18") == "2018-12-25"
    assert normalize_field("date", "12 MAR 2018") == "2018-03-12"
    assert normalize_field("date", "garbage") == "GARBAGE"
def test_normalize_company_case_whitespace(): assert normalize_field("company", " Book  Ta .k ") == "BOOK TA .K"
def test_score_receipt_outcomes():
    gold = {"company": "A", "date": "01/01/2019", "address": "X", "total": None}
    pred = {"company": "a", "date": None, "address": "Y", "total": "5.00"}
    assert score_receipt(gold, pred) == {"company": "tp", "date": "fn", "address": "wrong", "total": "fp"}
def test_field_report_precision_recall(): ...  # 2 tp, 1 wrong, 1 fn pour "total" → precision 2/3, recall 2/4, exact_match 2/4
```

- [ ] **Step 2 : Échec → Step 3 : Implémenter → Step 4 : Succès** (5 passed).
- [ ] **Step 5 : Mesurer la baseline actuelle sur val, avant toute modification de l'extraction.**
  - Commandes : `python scripts/eval_fields.py --source gold --split val`, puis `--source results/predictions/<meilleur_exp>.jsonl`.
  - Sorties : `results/tables/fields_gold_val.csv` et `fields_<exp_id>.csv`.
  - La source `gold` (texte de référence) isole les erreurs d'extraction des erreurs d'OCR.
- [ ] **Step 6 : Commit** : `git commit -m "feat: field-level extraction evaluation with documented normalization"`

---

### Task 9 : Heuristiques d'extraction améliorées

**Files :** Modify `src/receiptvision/extract_fields.py` ; Create `tests/test_extract_fields.py`

**Interfaces :**
- Produces : `extract_key_fields(text: str) -> dict[str, str | None]`. Signature inchangée ; les clés sont exactement `config.FIELDS`.
- Décisions (à affiner **sur val uniquement** avec Task 8) :
  - **company** : parmi les 6 premières lignes, la première qui contient un indice d'entreprise (`SDN`, `BHD`, `S/B`, `ENTERPRISE`, `TRADING`, `RESTAURANT`, `RESTORAN`, `STATIONERY`, `HARDWARE`, `MART`, `STORE`, `PLT`, `LTD`). À défaut, la première ligne qui a au moins 3 lettres et n'est ni une date, ni un téléphone, ni uniquement des chiffres.
  - **address** : jusqu'à 4 lignes après la ligne `company`.
    - Ignorer les lignes d'immatriculation de type `(789417-W)`.
    - S'arrêter sur une ligne qui commence par `TEL|PHONE|FAX|GST|INVOICE|RECEIPT|DOC|DATE|CASHIER|EMAIL|WWW` ou qui contient une date.
    - Ne retenir le bloc que s'il contient un code postal à 5 chiffres ou un indice d'adresse (`JALAN`, `JLN`, `TAMAN`, `LOT`, `NO.`, `KUALA LUMPUR`, `SELANGOR`, `JOHOR`). Lignes jointes par un espace.
  - **date** : motifs existants, plus `DD MON YYYY` (JAN…DEC). On prend la première occurrence.
  - **total** :
    - Priorité des mots-clés : `ROUNDED TOTAL`/`TOTAL ROUNDED` > `GRAND TOTAL` > `TOTAL AMOUNT` > `NET(T) TOTAL` > `TOTAL`.
    - Exclure `SUB-?TOTAL` et `TOTAL (QTY|QUANTITY|ITEM|DISC|SAVING|GST|TAX|EXCL)`.
    - Le montant est pris sur la même ligne, sinon sur la ligne suivante si elle ne contient qu'un montant.

- [ ] **Step 1 : Tests qui échouent** (texte synthétique `HEADER`) :

```text
TAN WOON YANN
BOOK TA .K (TAMAN DAYA) SDN BHD
(789417-W)
NO.53 55,57 & 59, JALAN SAGU 18,
TAMAN DAYA,
81100 JOHOR BAHRU,
JOHOR.
TEL: 07-3507405
```

```python
def test_company_skips_cashier_line(): assert extract_key_fields(HEADER)["company"] == "BOOK TA .K (TAMAN DAYA) SDN BHD"
def test_address_block_joined():
    assert extract_key_fields(HEADER)["address"] == "NO.53 55,57 & 59, JALAN SAGU 18, TAMAN DAYA, 81100 JOHOR BAHRU, JOHOR."
def test_total_on_next_line(): assert extract_key_fields("TOTAL\n9.00")["total"] == "9.00"
def test_subtotal_and_cash_ignored():
    assert extract_key_fields("SUBTOTAL 8.49\nROUNDING 0.01\nTOTAL 8.50\nCASH 10.00\nCHANGE 1.50")["total"] == "8.50"
def test_total_qty_excluded(): assert extract_key_fields("TOTAL QTY: 2\nTOTAL INCL. GST 31.00")["total"] == "31.00"
def test_date_variants():
    assert extract_key_fields("DATE: 25/12/2018 08:13:39 PM")["date"] == "25/12/2018"
    assert extract_key_fields("12 MAR 2018 10:00")["date"] == "12 MAR 2018"
def test_no_address_hint_gives_none(): assert extract_key_fields("SHOP ABC SDN BHD\nTEL: 03-1234\nTOTAL 5.00")["address"] is None
def test_empty_text_all_none(): assert extract_key_fields("") == {f: None for f in FIELDS}
```

- [ ] **Step 2 : Échec → Step 3 : Implémenter → Step 4 : Succès** (8 passed).
- [ ] **Step 5 : Mesurer sur val** (sources `gold` et meilleur OCR) et consigner l'écart avant/après dans `results/README.md`. Itérer sur les règles **uniquement** à partir des erreurs de val.
- [ ] **Step 6 : Commit** : `git commit -m "feat: improved rule-based field extraction (company, address, date, total)"`

---

### Task 10 : Application Streamlit

**Files :** Create `src/receiptvision/app_helpers.py`, `tests/test_app_helpers.py` ; Modify `src/receiptvision/app.py`

**Interfaces :**
- Consumes : `get_engine`, `OcrResult`, `OcrLine`, `preprocess_image`, `extract_key_fields`, `config.FIELDS`.
- Produces :
  - `available_engines() -> list[str]` : `"tesseract"` si le binaire est trouvé, `"paddleocr"` si le paquet est importable.
  - `draw_lines(image: np.ndarray, lines: Sequence[OcrLine], color: tuple[int, int, int] = (40, 180, 90)) -> np.ndarray` : copie BGR à 3 canaux, l'entrée n'est pas modifiée.
  - `fields_status(fields: dict[str, str | None]) -> list[dict]` : liste de `{"field", "value", "status": "trouvé" | "non trouvé"}`.
  - `build_export(result: OcrResult, fields: dict, preprocess: str, filename: str) -> dict` : clés `source_file, engine, preprocess, elapsed_s, text, lines, fields`.
  - `export_csv(export: dict) -> str` : en-tête `source_file,engine,preprocess,company,date,address,total`, puis une ligne ; `None` y devient une chaîne vide.
- UI :
  - sélecteurs moteur (limités à `available_engines()`), prétraitement et langue Tesseract ;
  - moteur mis en cache avec `st.cache_resource` ;
  - affichage de la latence, de l'image annotée, du texte et du tableau des champs avec leur statut ;
  - boutons d'export JSON et CSV ;
  - les avertissements « champs heuristiques à vérifier » restent affichés.

- [ ] **Step 1 : Tests qui échouent** :
  - `test_draw_lines_gray_input_returns_bgr_copy` : la forme `(h, w, 3)` est vérifiée et l'entrée n'est pas modifiée.
  - `test_fields_status_marks_missing`
  - `test_build_export_is_json_serializable` : `json.dumps` passe.
  - `test_export_csv_header_and_none`
- [ ] **Step 2 : Échec → Step 3 : Implémenter → Step 4 : Succès** (4 passed).
- [ ] **Step 5 : Vérification manuelle** : `streamlit run src/receiptvision/app.py`. Téléverser un ticket de val avec chacun des deux moteurs et les trois prétraitements, et vérifier les exports JSON et CSV.
- [ ] **Step 6 : Commit** : `git commit -m "feat: Streamlit demo with engine choice, field status and CSV export"`

---

### Task 11 : Gel de la configuration et évaluation finale sur test

Aucun code nouveau dans cette tâche : c'est une procédure.

- [ ] **Step 1 :** Compléter `docs/methodology.md` § « Configuration gelée ». Y consigner `psm`, `blockSize`, les modèles Paddle et leur version, la version de l'extraction (hash de commit), la graine, les partitions et la révision SROIE.
- [ ] **Step 2 :** `pytest -q` entièrement vert, puis `git tag exp-freeze-v1`.
- [ ] **Step 3 :** Pour chaque moteur, lancer `python scripts/run_ocr.py --engine <e> --preprocess original gray_clahe adaptive_threshold --split test --confirm-test`.
- [ ] **Step 4 :** Lancer `python scripts/make_report.py --split test`, puis `python scripts/eval_fields.py --source gold --split test` et `--source <meilleur pipeline choisi sur val>`. Le meilleur pipeline est choisi **sur val**, pas sur test.
- [ ] **Step 5 :** Rédiger `results/README.md` : tableaux E1–E5 (moyenne ± écart-type), réponse à la question expérimentale principale, statut de H1/H2, limites (domaine malaisien, anglais uniquement). Commit : `git commit -m "docs: frozen configuration and final test results"`.

---

## Partie B — Extension CRNN (E6)

### Task 12 : Crops de lignes et codec de caractères

**Files :** Create `src/receiptvision/models/crops.py`, `src/receiptvision/models/charset.py`, `scripts/make_crops.py`, `tests/test_crops.py`, `tests/test_charset.py`

**Interfaces :**
- Consumes : `load_receipts`, `Receipt`, `normalize_text`, `config.CROPS_DIR`.
- Produces :
  - `crop_line(image: np.ndarray, box: Box, pad: int = 2) -> np.ndarray | None` : crop en niveaux de gris, borné à l'image ; `None` si la largeur ou la hauteur fait moins de 4 px.
  - `export_crops(receipts: Iterable[Receipt], out_dir: Path) -> pd.DataFrame`. Les crops sont écrits dans `{out_dir}/{split}/{key}_{i:03d}.png`, et `{out_dir}/labels.csv` contient les colonnes `path, text, key, split`. Le texte vaut `normalize_text(line)` et les lignes vides sont ignorées.
  - `class CharsetCodec` :
    - `BLANK = 0` ;
    - `__init__(self, chars: str)` : caractères uniques triés, le caractère `i` reçoit l'indice `i + 1` ;
    - `from_texts(cls, texts) -> CharsetCodec` ;
    - `encode(self, text: str) -> list[int]` : les caractères inconnus sont ignorés ;
    - `decode_greedy(self, indices: Sequence[int]) -> str` : fusionne les répétitions et retire les blancs ;
    - propriété `num_classes` = `len(chars) + 1` ;
    - `to_json(self) -> str` et `from_json(cls, s) -> CharsetCodec`.
- Le charset est construit **uniquement à partir des crops train**.

- [ ] **Step 1 : Tests qui échouent** :
  - `test_crop_line_clamps_out_of_bounds_box`
  - `test_crop_line_degenerate_returns_none`
  - `test_export_crops_no_key_leak(tmp_path)` : les ensembles de `key` des crops train, val et test sont disjoints, et le nombre de lignes de `labels.csv` est égal au nombre de crops.
  - `test_codec_decode_greedy` : avec `CharsetCodec("AB")`, `decode_greedy([1, 1, 0, 1, 2, 2])` vaut `"AAB"`.
  - `test_codec_encode_skips_unknown` : `encode("AZB")` vaut `[1, 2]`.
  - `test_codec_json_roundtrip`
- [ ] **Step 2 : Échec → Step 3 : Implémenter → Step 4 : Succès** (6 passed).
- [ ] **Step 5 :** `python scripts/make_crops.py`. Il affiche le nombre de crops par split et la taille du charset ; on attend environ 25–30 k crops train.
- [ ] **Step 6 : Commit** : `git commit -m "feat: SROIE line crops and CTC charset codec"`

---

### Task 13 : Dataset PyTorch et entraînement du CRNN

**Files :** Create `src/receiptvision/models/training.py`, `scripts/train_crnn.py`, `tests/test_crnn_training.py` ; Modify `requirements-training.txt` (note CUDA)

**Interfaces :**
- Consumes : `CRNN(num_classes, hidden_size)` existant (entrée `[B, 1, 32, W]`, sorties `log_probs [T, B, C]` et `input_lengths`, avec T = W/4) ; `CharsetCodec` ; `text_metrics`.
- Produces :
  - `class LineCropDataset(torch.utils.data.Dataset)` :
    - `__init__(self, labels_csv: Path, split: str, codec: CharsetCodec, height: int = 32, max_width: int = 1024)` ;
    - chaque élément vaut `(image [1, 32, W] float dans [0, 1], target LongTensor, text)` ;
    - largeur : `W = min(max_width, max(resized_w, 32, 8 * len(target)))`, ce qui garantit T ≥ 2L ;
    - le crop est redimensionné à la hauteur 32 en gardant le ratio, avec un remplissage blanc à droite.
  - `collate_crops(batch) -> tuple[Tensor, Tensor, Tensor, list[str]]` : `images [B, 1, 32, Wmax]` complétées avec 1.0, `targets` concaténées, `target_lengths` et `texts`.
  - `greedy_decode_batch(log_probs: Tensor, codec: CharsetCodec) -> list[str]`
  - `@dataclass class TrainConfig` : `labels_csv: Path`, `out_path: Path = MODELS_DIR / "crnn_best.pt"`, `epochs: int = 30`, `batch_size: int = 32`, `lr: float = 1e-3`, `patience: int = 5`, `seed: int = 42`, `hidden_size: int = 256`, `device: str = "cuda" if torch.cuda.is_available() else "cpu"`.
  - `train_crnn(cfg: TrainConfig) -> dict` :
    - entraînement avec `nn.CTCLoss(blank=0, zero_infinity=True)`, AdamW et gradient clipping à 5 ;
    - CER moyen sur val à chaque époque, early stopping sur ce CER ;
    - checkpoint contenant `{"state_dict", "charset", "config", "epoch", "val_cer"}` ;
    - historique dans `results/tables/crnn_history.csv` et `results/runs/crnn_train.json` (même section `environment` que Task 6).

- [ ] **Step 1 : Installer torch CUDA dans le venv** : `pip install torch torchvision --index-url https://download.pytorch.org/whl/cu126`, puis vérifier que `python -c "import torch; print(torch.cuda.is_available())"` affiche `True` (RTX 3050 Ti, 4 Go). Si ce n'est pas le cas, entraîner sur CPU avec moins d'époques ou passer par Colab, et le noter dans le rapport.
- [ ] **Step 2 : Tests qui échouent** (`pytest.importorskip("torch")`) :
  - `test_crnn_forward_shapes` : `[2, 1, 32, 128]` donne `log_probs.shape[:2] == (32, 2)` et `input_lengths` vaut 32 partout.
  - `test_dataset_width_allows_ctc` : avec le label `"AAAA"` sur un crop de 10×32, on obtient W ≥ 32, donc T ≥ 8.
  - `test_collate_pads_and_lengths` : `target_lengths.sum() == len(targets)` et largeur commune.
  - `test_train_one_epoch_writes_checkpoint(tmp_path)` : 8 crops synthétiques, `epochs=1` ; les clés du checkpoint sont exactes et `val_cer` est fini.
- [ ] **Step 3 : Échec → Step 4 : Implémenter → Step 5 : Succès** (4 passed).
- [ ] **Step 6 : Entraîner** : `python scripts/train_crnn.py --epochs 30`. Ne choisir le checkpoint que sur **val**. Noter la durée et le matériel. Ajouter à `docs/references.md` Shi et al. (2016, CRNN, *IEEE TPAMI*) et Graves et al. (2006, CTC, *ICML*).
- [ ] **Step 7 : Commit** : `git commit -m "feat: CRNN line-crop dataset and CTC training loop"` (sans le `.pt`, qui est ignoré).

---

### Task 14 : Évaluation E6 au niveau des crops

**Files :** Create `src/receiptvision/crop_eval.py`, `scripts/eval_crops.py`, `tests/test_crop_eval.py`

**Interfaces :**
- Consumes : `labels.csv` (T12), le checkpoint (T13), `text_metrics`, `normalize_text`.
- Produces :
  - `class CropRecognizer(Protocol)` : `name: str` ; `recognize_crop(self, crop: np.ndarray) -> str`.
  - `CrnnRecognizer(checkpoint: Path, device: str = "cpu")`
  - `TesseractCropRecognizer(psm: int = 7)`
  - `PaddleCropRecognizer(model_name: str = "en_PP-OCRv5_mobile_rec")` : s'appuie sur `paddleocr.TextRecognition`. Vérifier d'abord la clé de sortie (`rec_text`) avec le script de sonde de Task 4.
  - `evaluate_crops(recognizer: CropRecognizer, labels: pd.DataFrame, crops_root: Path) -> pd.DataFrame` : colonnes `path, key, ref, hyp, cer, wer, t_s`.
  - `summarize_crop_eval(df: pd.DataFrame) -> dict` : clés `n, cer_mean, cer_corpus, wer_mean, line_accuracy, t_mean`. `cer_corpus` est la somme des éditions divisée par la somme des caractères de référence ; `line_accuracy` est la proportion de crops où hypothèse et référence normalisées sont égales.

- [ ] **Step 1 : Tests qui échouent** (avec un `FakeRecognizer`) :
  - `test_evaluate_crops_columns(tmp_path)`
  - `test_summarize_crop_eval_corpus_vs_mean` : avec les références `"AB"` et `"ABCDEFGHIJ"` et les hypothèses `""` et `"ABCDEFGHIJ"`, on attend `cer_mean == 0.5` et `cer_corpus == pytest.approx(2/12)`.
  - `test_tesseract_crop_recognizer` : marqueur `tesseract`, crop rendu `"TOTAL"`.
- [ ] **Step 2 : Échec → Step 3 : Implémenter → Step 4 : Succès** (3 passed).
- [ ] **Step 5 :** Lancer sur val pour les 3 reconnaisseurs, puis une seule fois sur test (`--confirm-test`) après le gel du checkpoint. Sorties : `results/tables/e6_crops_{split}.csv` et `results/runs/e6_<recognizer>_{split}.json`.
- [ ] **Step 6 : Commit** : `git commit -m "feat: crop-level E6 comparison (CRNN vs Tesseract vs PaddleOCR rec)"`

Optionnel, hors plan (YAGNI tant que E6 n'est pas terminé) : un pipeline hybride détection PaddleOCR + reconnaissance CRNN, évalué au niveau de la page.

---

## Calendrier et répartition

**Hypothèse : rendu fin janvier 2027 (9 semaines) — à ajuster dès que l'échéance réelle est connue.** Les rôles reprennent ceux du README §9 : M1 Dataset, M2 Image, M3 OCR & éval, M4 App & intégration.

| Semaine | Dates | Tâches (responsable) | Jalon |
|---|---|---|---|
| S1 | 30/11 – 06/12 | T1 (M4, jours 1–2, puis tout le monde installe l'environnement) · T2 (M1) · T5 (M1) · début T3 (M3) | **J1** : dataset et partitions en place |
| S2 | 07/12 – 13/12 | T3 (M3) · T4 (M2) · T6 (M3 + M4) · squelette T10 (M4) | — |
| S3 | 14/12 – 20/12 | E1–E4 sur val (T6) · T7 (M2) · T8 (M1) | **J2** : baselines val |
| S4–S5 | 21/12 – 03/01 (vacances, charge réduite) | T9 (M3) · T10 (M4) · T12 (M1) | **J3** : ablations analysées |
| S6 | 04/01 – 10/01 | E5 val (M3) · T13 entraînement GPU (M2) | **J4** : extraction évaluée |
| S7 | 11/01 – 17/01 | **T11 gel + test** (tous) · T13 suite (M2) · T14 sur val (M3) | — |
| S8 | 18/01 – 24/01 | T14 sur test (M2 + M3) · figures finales (M2) | **J5** : CRNN comparé |
| S9 | 25/01 – 31/01 | Rapport, démo, relecture croisée, README résultats (tous) | **J6** : rendu |

**Dépendances :**
- T1 précède tout le reste.
- T2 débloque T6, T8 et T12. T3 débloque T4, T6 et T10. T5 débloque T6, T8 et T14.
- Chaînes : T6 → T7 → T11 ; T8 → T9 → T11 ; T12 → T13 → T14.

Le chemin critique est **T1 → T2/T3 → T6 → T7 → T11**. La partie B peut glisser sans mettre le MVP en danger.

**Règles d'équipe :**
- Une branche par tâche (`feat/t<N>-<nom>`), PR relue par un autre membre, CI verte avant merge.
- Chaque membre committe son propre code, ce que le README exige.
- Aucun chiffre de test avant T11.
