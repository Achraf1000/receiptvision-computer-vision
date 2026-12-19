"""Tableau de bord : performance et fiabilité des moteurs OCR, lues dans les résultats enregistrés.

Aucun OCR n'est relancé ici : la page agrège results/tables/*.csv (une ligne par ticket et par
prétraitement) et results/runs/*.json (métadonnées). Un nouveau run (PaddleOCR, CRNN...) apparaît
automatiquement dès que son CSV est écrit par run_experiment.py.
"""
from __future__ import annotations

import json

import altair as alt
import pandas as pd
import streamlit as st

from config import FIELDS, RESULTS_DIR

MODE_LABELS = {"original": "original", "gray_clahe": "gris + CLAHE", "adaptive_threshold": "seuillage adaptatif"}
# Seuils d'affichage choisis par nous (pas une norme) pour répartir les tickets par qualité de lecture.
QUALITY_BINS = [-0.001, 0.10, 0.30, float("inf")]
QUALITY_LABELS = ["fiable (< 0.10)", "moyen (0.10–0.30)", "difficile (> 0.30)"]
TOLERANCE = 0.01  # écart de CER en dessous duquel deux prétraitements sont jugés équivalents


def load_results() -> tuple[pd.DataFrame, dict]:
    frames, meta = [], {}
    for path in sorted((RESULTS_DIR / "tables").glob("*.csv")):
        frame = pd.read_csv(path)
        frame["experience"] = path.stem
        frames.append(frame)
        run = RESULTS_DIR / "runs" / f"{path.stem}.json"
        if run.exists():
            meta[path.stem] = json.loads(run.read_text(encoding="utf-8"))
    return (pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()), meta


st.set_page_config(page_title="ReceiptVision — tableau de bord", page_icon="📊", layout="wide")
st.title("📊 Tableau de bord des expériences")
st.caption(
    "Statistiques calculées sur les runs enregistrés dans results/ : validation (94 tickets, réglages) et test officiel (347 tickets, évaluation unique, configuration figée)."
)

data, meta = load_results()
if data.empty:
    st.info("Aucun résultat enregistré. Lancez d'abord : python src/run_experiment.py --split val")
    st.stop()

experiences = sorted(data["experience"].unique())
chosen = st.multiselect("Expériences affichées", experiences, default=experiences)
data = data[data["experience"].isin(chosen)].copy()
if data.empty:
    st.stop()
# Nom court (prétraitement seul) tant qu'une seule expérience est affichée, pour des axes lisibles.
mode_label = data["preprocess"].map(MODE_LABELS).fillna(data["preprocess"])
data["configuration"] = mode_label if len(chosen) == 1 else data["experience"] + " · " + mode_label
ok = data[data["error"].isna()].copy()

# --- Synthèse par configuration -------------------------------------------------------------
by_conf = ok.groupby("configuration")
summary = pd.DataFrame({
    "tickets": data.groupby("configuration").size(),
    "échecs": data.groupby("configuration")["error"].agg(lambda s: int(s.notna().sum())),
    "CER moyen": by_conf["cer"].mean(),
    "CER médian": by_conf["cer"].median(),
    "écart-type CER": by_conf["cer"].std(),
    "WER moyen": by_conf["wer"].mean(),
    "temps OCR moyen (s)": by_conf["t_ocr_s"].mean(),
    "temps OCR p95 (s)": by_conf["t_ocr_s"].quantile(0.95),
})
for field in FIELDS:
    summary[f"exact-match {field}"] = by_conf[f"match_{field}"].mean()

best = summary["CER moyen"].idxmin()
k1, k2, k3, k4 = st.columns(4)
k1.metric("Tickets évalués par configuration", int(summary["tickets"].max()))
k2.metric("Meilleure configuration (CER)", best.split(" · ")[-1])
k3.metric("CER moyen de la meilleure", f"{summary.loc[best, 'CER moyen']:.3f}")
k4.metric("Taux d'échec global", f"{data['error'].notna().mean():.1%}")

st.subheader("Synthèse par configuration")
st.dataframe(summary.round(3), width="stretch")

# --- Performance ----------------------------------------------------------------------------
st.subheader("Performance")
left, right = st.columns(2)
with left:
    st.markdown("**Erreur de transcription par ticket (CER, plus bas = mieux)**")
    st.altair_chart(
        alt.Chart(ok).mark_boxplot(extent="min-max").encode(
            x=alt.X("configuration:N", title=None, axis=alt.Axis(labelAngle=0, labelLimit=320)),
            y=alt.Y("cer:Q", title="CER"),
            color=alt.Color("configuration:N", legend=None),
        ),
        width="stretch",
    )
with right:
    st.markdown("**Temps OCR par ticket (secondes)**")
    st.altair_chart(
        alt.Chart(ok).mark_boxplot(extent="min-max").encode(
            x=alt.X("configuration:N", title=None, axis=alt.Axis(labelAngle=0, labelLimit=320)),
            y=alt.Y("t_ocr_s:Q", title="secondes"),
            color=alt.Color("configuration:N", legend=None),
        ),
        width="stretch",
    )

# --- Fiabilité ------------------------------------------------------------------------------
st.subheader("Fiabilité")
left, right = st.columns(2)
with left:
    st.markdown("**Champs extraits exactement justes**")
    match = summary[[f"exact-match {f}" for f in FIELDS]].reset_index().melt(
        id_vars="configuration", var_name="champ", value_name="taux"
    )
    match["champ"] = match["champ"].str.replace("exact-match ", "", regex=False)
    st.altair_chart(
        alt.Chart(match).mark_bar().encode(
            x=alt.X("champ:N", title=None, sort=list(FIELDS)),
            xOffset="configuration:N",
            y=alt.Y("taux:Q", title="part des tickets", axis=alt.Axis(format="%"), scale=alt.Scale(domain=[0, 1])),
            color=alt.Color("configuration:N", legend=alt.Legend(orient="bottom", title=None, columns=3, labelLimit=320)),
            tooltip=["configuration", "champ", alt.Tooltip("taux:Q", format=".0%")],
        ),
        width="stretch",
    )
with right:
    st.markdown("**Répartition des tickets par qualité de lecture**")
    ok["qualité"] = pd.cut(ok["cer"], QUALITY_BINS, labels=QUALITY_LABELS)
    quality = ok.groupby(["configuration", "qualité"], observed=False).size().rename("tickets").reset_index()
    quality["rang"] = quality["qualité"].cat.codes  # empile fiable → moyen → difficile
    st.altair_chart(
        alt.Chart(quality).mark_bar().encode(
            y=alt.Y("configuration:N", title=None, axis=alt.Axis(labelLimit=320)),
            x=alt.X("tickets:Q", stack="normalize", title="part des tickets", axis=alt.Axis(format="%")),
            color=alt.Color(
                "qualité:N",
                sort=QUALITY_LABELS,
                scale=alt.Scale(domain=QUALITY_LABELS, range=["#2E9E5B", "#E0A526", "#C8553D"]),
                legend=alt.Legend(orient="bottom", title=None, columns=3, labelLimit=320),
            ),
            order=alt.Order("rang:Q"),
            tooltip=["configuration", "qualité", "tickets"],
        ),
        width="stretch",
    )
    st.caption("Seuils d'affichage fixés par l'équipe : CER < 0.10 et CER > 0.30.")

# --- Effet du prétraitement ticket par ticket (hypothèse H1) --------------------------------
rows = []
for exp, group in ok.groupby("experience"):
    cer = group.pivot_table(index="key", columns="preprocess", values="cer")
    if "original" not in cer:
        continue
    for mode in [m for m in cer.columns if m != "original"]:
        delta = (cer[mode] - cer["original"]).dropna()
        rows.append({
            "expérience": exp,
            "prétraitement": MODE_LABELS.get(mode, mode),
            "tickets améliorés": int((delta < -TOLERANCE).sum()),
            "équivalents (±0.01)": int((delta.abs() <= TOLERANCE).sum()),
            "tickets dégradés": int((delta > TOLERANCE).sum()),
            "écart médian de CER": round(float(delta.median()), 3),
        })
if rows:
    st.subheader("Effet du prétraitement par rapport à l'image originale")
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    st.caption("Un prétraitement qui améliore certains tickets mais pas la majorité va dans le sens de H1.")

# --- Traçabilité ----------------------------------------------------------------------------
with st.expander("Métadonnées des runs (commit, versions, dataset)"):
    for exp in chosen:
        if exp in meta:
            st.markdown(f"**{exp}** — du {meta[exp].get('started_at', '?')} au {meta[exp].get('finished_at', '?')}")
            st.json(meta[exp].get("environment", {}), expanded=False)
