"""Prototype Streamlit : téléverser un ticket et visualiser une baseline OCR."""
from __future__ import annotations

import importlib.util

import cv2
import numpy as np
import streamlit as st

from data_preprocessing import preprocess_image
from extract_fields import extract_key_fields
from ocr_tesseract import run_tesseract

st.set_page_config(page_title="ReceiptVision", page_icon="🧾", layout="wide")
st.title("🧾 ReceiptVision")
st.caption("Prototype académique — prétraitement d'image et reconnaissance OCR de tickets")
st.warning(
    "Prototype : les champs affichés sont proposés par des règles et doivent être vérifiés."
)

uploaded = st.file_uploader("Importer une image de ticket (JPG, PNG)", type=["jpg", "jpeg", "png"])
mode = st.selectbox(
    "Prétraitement",
    options=["original", "gray_clahe", "adaptive_threshold"],
    format_func={
        "original": "Image originale",
        "gray_clahe": "Niveaux de gris + CLAHE",
        "adaptive_threshold": "Seuillage adaptatif",
    }.get,
)
engines = ["Tesseract"] + (["PaddleOCR"] if importlib.util.find_spec("paddleocr") else [])
engine = st.selectbox("Moteur OCR", engines)
lang = st.selectbox("Langue Tesseract installée", ["eng", "fra", "ara", "eng+fra"]) if engine == "Tesseract" else "eng"

if uploaded is not None:
    raw = np.frombuffer(uploaded.getvalue(), dtype=np.uint8)
    image = cv2.imdecode(raw, cv2.IMREAD_COLOR)
    if image is None:
        st.error("Impossible de lire l'image. Essayez un fichier JPG ou PNG valide.")
        st.stop()

    processed = preprocess_image(image, mode)
    left, right = st.columns(2)
    with left:
        st.subheader("Image analysée")
        if processed.ndim == 2:
            st.image(processed, clamp=True, width="stretch")
        else:
            st.image(cv2.cvtColor(processed, cv2.COLOR_BGR2RGB), width="stretch")

    try:
        if engine == "Tesseract":
            result = run_tesseract(processed, lang=lang)
        else:
            from ocr_paddle import run_paddle

            with st.spinner("PaddleOCR (le premier appel charge les modèles)..."):
                result = run_paddle(processed)
    except Exception as exc:  # message utile en cas de Tesseract absent / langue manquante
        st.error(f"Échec OCR : {exc}")
        st.info("Vérifiez que le moteur choisi (et, pour Tesseract, le fichier de langue) est installé.")
        st.stop()

    annotated = cv2.cvtColor(processed, cv2.COLOR_GRAY2BGR) if processed.ndim == 2 else processed.copy()
    for word in result["words"]:
        x, y = word["left"], word["top"]
        w, h = word["width"], word["height"]
        cv2.rectangle(annotated, (x, y), (x + w, y + h), (40, 180, 90), 1)

    with right:
        st.subheader("Zones textuelles détectées")
        st.image(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB), width="stretch")

    st.caption(f"Moteur : {engine} · temps OCR : {result['elapsed_s']:.2f} s")
    st.subheader("Texte reconnu")
    st.text_area("Sortie OCR", result["text"], height=220)
    st.subheader("Champs proposés (baseline heuristique)")
    fields = extract_key_fields(result["text"])
    st.table([{"champ": k, "valeur": v or "", "statut": "trouvé" if v else "non trouvé"} for k, v in fields.items()])

    st.download_button(
        "Exporter le résultat JSON",
        data=__import__("json").dumps({"engine": engine, "preprocess": mode, "elapsed_s": result["elapsed_s"], "text": result["text"], "fields": fields, "words": result["words"]}, ensure_ascii=False, indent=2),
        file_name="receiptvision_result.json",
        mime="application/json",
    )
else:
    st.info("Importez un ticket pour lancer le prototype.")
