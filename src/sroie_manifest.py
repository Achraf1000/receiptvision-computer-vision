"""Associe chaque ticket de SROIE v2 (rth/sroie-2019-v2, sans identifiant) à sa clé SROIE officielle.

Pourquoi : la version jsdnrs/ICDAR2019-SROIE (v0) tronque le texte des lignes à la première virgule ;
la v2 a le texte complet mais pas de clé. On récupère les clés pour garder exactement la même
partition val qu'en v0. Appariement : (company, date, total, taille d'image), puis, en cas
d'ex-aequo, l'image la plus proche pixel à pixel. Sortie : data/manifests/sroie_v2_keys.csv.

Usage (une fois) : python src/sroie_manifest.py
"""
from __future__ import annotations

import collections

import numpy as np
import pandas as pd

from config import DATA_DIR, HF_CACHE_DIR
from sroie import MANIFEST, load_v2

V0_REPO = "jsdnrs/ICDAR2019-SROIE"  # version v0, qui porte les clés officielles


def _thumb(image) -> np.ndarray:
    return np.asarray(image.convert("L").resize((64, 128)), dtype=np.float32)


def main() -> None:
    from datasets import load_dataset

    rows = []
    for split in ("train", "test"):
        old = load_dataset(V0_REPO, split=split, cache_dir=str(HF_CACHE_DIR))
        new = load_v2(split)
        new_images = new["image"]
        sig = lambda e, size: (e.get("company"), e.get("date"), e.get("total"), tuple(size))  # noqa: E731
        candidates = collections.defaultdict(list)
        for i, (obj, image) in enumerate(zip(new["objects"], new_images)):
            candidates[sig(obj["entities"], image.size)].append(i)
        used = set()
        for row in old:
            free = [i for i in candidates.get(sig(row["entities"], row["image"].size), []) if i not in used]
            if not free:
                continue  # doublon retiré de la v2
            if len(free) > 1:
                ref = _thumb(row["image"])
                free.sort(key=lambda i: float(np.abs(_thumb(new_images[i]) - ref).mean()))
            used.add(free[0])
            rows.append({"split": split, "index": free[0], "key": row["key"]})
        print(split, "v2 :", len(new), "| apparié :", len(used), "| sans clé :", len(new) - len(used))
    (DATA_DIR / "manifests").mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).sort_values(["split", "index"]).to_csv(MANIFEST, index=False)
    print("écrit :", MANIFEST)


if __name__ == "__main__":
    main()
