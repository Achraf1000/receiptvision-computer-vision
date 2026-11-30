"""Chargement de SROIE (version nettoyée Hugging Face) et partition train/val/test par ticket."""
from __future__ import annotations

import random
from typing import Any, Iterator, Optional

import cv2
import numpy as np

from config import HF_CACHE_DIR, SEED, SROIE_REPO, VAL_FRACTION

SPLITS = ("train", "val", "test")


def val_keys(train_keys: list[str], fraction: float = VAL_FRACTION, seed: int = SEED) -> set[str]:
    """Tire la validation dans le train officiel, au niveau du ticket, de façon déterministe."""
    keys = sorted(train_keys)
    return set(random.Random(seed).sample(keys, round(len(keys) * fraction)))


def iter_sroie(split: str, limit: Optional[int] = None) -> Iterator[dict[str, Any]]:
    """Itère sur les tickets : key, image (BGR), reference (lignes annotées), entities."""
    if split not in SPLITS:
        raise ValueError(f"Split inconnu : {split} (attendu : {SPLITS})")
    from datasets import load_dataset  # import local : seul ce module a besoin de `datasets`

    dataset = load_dataset(SROIE_REPO, split="test" if split == "test" else "train", cache_dir=str(HF_CACHE_DIR))
    if split != "test":
        held_out = val_keys(dataset["key"])
        keep = (lambda k: k in held_out) if split == "val" else (lambda k: k not in held_out)
        dataset = dataset.filter(lambda row: keep(row["key"]))
    if limit is not None:
        dataset = dataset.select(range(min(limit, len(dataset))))

    for row in dataset:
        rgb = np.asarray(row["image"].convert("RGB"))
        yield {
            "key": row["key"],
            "image": cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR),
            "reference": "\n".join(row["words"]),  # annotations SROIE = segments de ligne
            "entities": row["entities"] or {},
        }
