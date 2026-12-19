"""Chargement de SROIE et partition train/val/test par ticket.

Source : rth/sroie-2019-v2 (téléchargement officiel ICDAR, doublons retirés), révision épinglée.
La v0 utilisait jsdnrs/ICDAR2019-SROIE, dont le texte des lignes est tronqué à la première virgule
(« 12, JALAN TAMPOI 7/4,... » devient « 12 ») : la référence était incomplète et le CER surestimé.
La v2 n'a pas d'identifiant : les clés SROIE viennent de data/manifests/sroie_v2_keys.csv
(produit par sroie_manifest.py), ce qui garde exactement la même partition val qu'en v0.
"""
from __future__ import annotations

import random
from typing import Any, Iterator, Optional

import cv2
import numpy as np
import pandas as pd

from config import DATA_DIR, HF_CACHE_DIR, SEED, SROIE_REPO, SROIE_REVISION, VAL_FRACTION

SPLITS = ("train", "val", "test")
V2_DIR = DATA_DIR / "raw" / "sroie_v2"
MANIFEST = DATA_DIR / "manifests" / "sroie_v2_keys.csv"


def val_keys(train_keys: list[str], fraction: float = VAL_FRACTION, seed: int = SEED) -> set[str]:
    """Tire la validation dans le train officiel, au niveau du ticket, de façon déterministe."""
    keys = sorted(train_keys)
    return set(random.Random(seed).sample(keys, round(len(keys) * fraction)))


def load_v2(source: str):
    """Split officiel (« train » ou « test ») de SROIE v2, téléchargé une fois dans data/raw/sroie_v2/."""
    from datasets import load_dataset
    from huggingface_hub import hf_hub_download

    path = V2_DIR / "data" / f"{source}-00000-of-00001.parquet"
    if not path.exists():
        hf_hub_download(SROIE_REPO, f"data/{path.name}", repo_type="dataset", revision=SROIE_REVISION, local_dir=V2_DIR)
    return load_dataset("parquet", data_files=str(path), split="train", cache_dir=str(HF_CACHE_DIR))


def split_indices(split: str) -> list[tuple[int, str]]:
    """(indice dans le split officiel v2, clé SROIE) des tickets de `split`."""
    if split not in SPLITS:
        raise ValueError(f"Split inconnu : {split} (attendu : {SPLITS})")
    source = "test" if split == "test" else "train"
    manifest = pd.read_csv(MANIFEST)
    pairs = [(int(i), k) for i, k in manifest.loc[manifest["split"] == source, ["index", "key"]].itertuples(index=False)]
    if split == "test":
        return pairs
    held_out = val_keys([k for _, k in pairs])
    return [(i, k) for i, k in pairs if (k in held_out) == (split == "val")]


def reading_order_text(texts: list[str], boxes: list[tuple[int, int, int, int]]) -> str:
    """Segments annotés regroupés en lignes horizontales (gauche -> droite), comme les sorties OCR.

    SROIE annote libellé et montant comme deux segments (« TOTAL : » et « 4.25 ») dont l'ordre dans le
    fichier n'est pas toujours celui de la lecture ; sans ce regroupement, le CER pénaliserait l'ordre.
    """
    from ocr_paddle import parse_paddle_result
    from ocr_tesseract import words_to_text

    return words_to_text(parse_paddle_result({"rec_texts": texts, "rec_scores": [1.0] * len(texts), "rec_boxes": boxes}))


def iter_sroie(split: str, limit: Optional[int] = None) -> Iterator[dict[str, Any]]:
    """Itère sur les tickets : key, image (BGR), reference (lignes annotées), entities, lines (texte, boîte)."""
    pairs = split_indices(split)[:limit]
    dataset = load_v2("test" if split == "test" else "train").select([i for i, _ in pairs])
    for (_, key), row in zip(pairs, dataset):
        objects = row["objects"]
        boxes = [(min(xs), min(ys), max(xs), max(ys)) for xs, ys in objects["bbox"]]
        rgb = np.asarray(row["image"].convert("RGB"))
        yield {
            "key": key,
            "image": cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR),
            "reference": reading_order_text(objects["text"], boxes),
            "entities": objects["entities"] or {},
            "lines": list(zip(objects["text"], boxes)),
        }
