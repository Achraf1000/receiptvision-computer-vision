"""Expérience : moteur OCR (Tesseract ou PaddleOCR) × prétraitements sur SROIE -> CER/WER, latence, exact-match des champs.

Exemples : python src/run_experiment.py --split val --limit 20
           python src/run_experiment.py --engine paddleocr --split val
Sorties : results/tables/<exp_id>.csv (par image) et results/runs/<exp_id>.json (métadonnées + résumé).
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import time
from datetime import datetime, timezone
from importlib.metadata import version

import pandas as pd
import pytesseract

from config import FIELDS, PREPROCESS_MODES, RESULTS_DIR, ROOT_DIR, SEED, SROIE_REPO, SROIE_REVISION, VAL_FRACTION
from data_preprocessing import preprocess_image
from extract_fields import extract_key_fields
from metrics import field_match, normalize_field, text_metrics
from ocr_tesseract import run_tesseract
from sroie import iter_sroie


def run_ocr(image, engine: str, psm: int) -> dict:
    if engine == "paddleocr":
        from ocr_paddle import run_paddle  # import paresseux : PaddleOCR est facultatif

        return run_paddle(image)
    return run_tesseract(image, psm=psm)


def evaluate_receipt(receipt: dict, mode: str, psm: int = 6, engine: str = "tesseract") -> dict:
    """Une ligne de résultats ; une erreur OCR est consignée au lieu d'interrompre le run."""
    row = {"key": receipt["key"], "preprocess": mode, "error": ""}
    try:
        start = time.perf_counter()
        image = preprocess_image(receipt["image"], mode)
        row["t_preprocess_s"] = time.perf_counter() - start
        result = run_ocr(image, engine, psm)
        row["t_ocr_s"] = result["elapsed_s"]
        row.update(text_metrics(receipt["reference"], result["text"]))
        fields = extract_key_fields(result["text"])
    except Exception as exc:  # noqa: BLE001 — on garde la trace et on continue
        row["error"] = repr(exc)
        return row

    for name in FIELDS:
        gold = receipt["entities"].get(name)
        row[f"pred_{name}"] = fields[name]
        row[f"match_{name}"] = float(field_match(name, gold, fields[name])) if normalize_field(name, gold) else None
    return row


def _num(value: float) -> float | None:
    """NaN (écart-type avec n=1, aucun champ de référence...) -> None, pour un JSON valide."""
    return None if value != value else float(value)


def summarize(df: pd.DataFrame) -> dict:
    """Un résumé par prétraitement ; un mode entièrement en échec donne n=0 et des métriques à None."""
    summary = {}
    for mode, rows in df.groupby("preprocess"):
        group = rows[rows["error"] == ""]
        summary[mode] = {
            "n": int(len(group)),
            "n_failed": int(len(rows) - len(group)),
            **{f"{m}_{s}": _num(getattr(group[m], s)()) for m in ("cer", "wer") for s in ("mean", "std", "median")},
            "t_ocr_mean_s": _num(group["t_ocr_s"].mean()),
            **{f"exact_match_{f}": _num(pd.to_numeric(group[f"match_{f}"]).mean()) for f in FIELDS},
        }
    return summary


def _or_unknown(fn):
    """Les métadonnées ne doivent jamais empêcher l'écriture des résultats."""
    try:
        return fn()
    except Exception:  # noqa: BLE001
        return "unknown"


def environment(engine: str = "tesseract") -> dict:
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=ROOT_DIR, capture_output=True, text=True, check=True).stdout.strip()

    return {
        "commit": _or_unknown(lambda: git("rev-parse", "HEAD")),
        "dirty": _or_unknown(lambda: bool(git("status", "--porcelain"))),
        "python": platform.python_version(),
        "tesseract": _or_unknown(lambda: str(pytesseract.get_tesseract_version())),
        **({"paddleocr": _or_unknown(lambda: __import__("ocr_paddle").paddle_version())} if engine == "paddleocr" else {}),
        "packages": {p: _or_unknown(lambda p=p: version(p)) for p in ("opencv-python", "pytesseract", "jiwer", "datasets", "pandas")},
        "dataset": SROIE_REPO,
        "dataset_revision": SROIE_REVISION,
        "seed": SEED,
        "val_fraction": VAL_FRACTION,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--engine", default="tesseract", choices=["tesseract", "paddleocr"])
    parser.add_argument("--split", default="val", choices=["train", "val", "test"])
    parser.add_argument("--modes", nargs="+", default=list(PREPROCESS_MODES), choices=PREPROCESS_MODES)
    parser.add_argument("--psm", type=int, default=6)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--confirm-test", action="store_true", help="obligatoire pour --split test")
    args = parser.parse_args()
    if args.split == "test" and not args.confirm_test:
        parser.error("Le test est réservé à l'évaluation finale : ajouter --confirm-test.")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit doit être >= 1.")
    if args.engine == "tesseract":
        try:
            pytesseract.get_tesseract_version()
        except Exception:  # noqa: BLE001
            parser.error("Tesseract introuvable : installer Tesseract 5 ou définir TESSERACT_CMD.")
    else:
        try:
            __import__("paddleocr")
        except ImportError:
            parser.error("PaddleOCR introuvable : pip install -r requirements-paddle.txt")

    exp_id = (f"tesseract_psm{args.psm}" if args.engine == "tesseract" else "paddleocr") + f"_{args.split}" + (f"_n{args.limit}" if args.limit else "")
    if args.modes != list(PREPROCESS_MODES):  # un sous-ensemble ne doit pas écraser les résultats complets
        exp_id += "_" + "-".join(args.modes)
    env = environment(args.engine)  # avant la boucle : décrit le code qui produit le run
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = []
    for i, receipt in enumerate(iter_sroie(args.split, args.limit), start=1):
        rows.extend(evaluate_receipt(receipt, mode, args.psm, args.engine) for mode in args.modes)
        print(f"\r{i} tickets traités", end="", flush=True)
    print()

    df = pd.DataFrame(rows)
    if df.empty or (df["error"] != "").all():
        raise SystemExit("Tous les OCR ont échoué (ou aucun ticket) : rien n'est écrit.")
    run = {
        "exp_id": exp_id,
        "config": vars(args),
        "started_at": started,
        "finished_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "environment": env,
        "summary": summarize(df),
    }
    for sub in ("tables", "runs", "predictions"):
        (RESULTS_DIR / sub).mkdir(parents=True, exist_ok=True)
    # Les champs extraits peuvent contenir des noms de personnes : ils restent dans results/predictions/ (non versionné).
    df.to_csv(RESULTS_DIR / "predictions" / f"{exp_id}.csv", index=False)
    df.drop(columns=[c for c in df if c.startswith("pred_")]).to_csv(RESULTS_DIR / "tables" / f"{exp_id}.csv", index=False)
    (RESULTS_DIR / "runs" / f"{exp_id}.json").write_text(json.dumps(run, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    print(pd.DataFrame(run["summary"]).T.round(3).to_string())


if __name__ == "__main__":
    main()
