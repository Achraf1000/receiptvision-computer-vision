"""Prototype Streamlit : téléverser un ticket et visualiser une baseline OCR."""
from __future__ import annotations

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
    "Version initiale : seul le moteur Tesseract est branché. Les champs affichés sont des "
    "propositions heuristiques et doivent être vérifiés."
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
lang = st.selectbox("Langue Tesseract installée", ["eng", "fra", "ara", "eng+fra"])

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
            st.image(processed, clamp=True, use_container_width=True)
        else:
            st.image(cv2.cvtColor(processed, cv2.COLOR_BGR2RGB), use_container_width=True)

    try:
        result = run_tesseract(processed, lang=lang)
    except Exception as exc:  # message utile en cas de Tesseract absent / langue manquante
        st.error(f"Échec OCR : {exc}")
        st.info("Vérifiez que Tesseract 5 et le fichier de langue choisi sont installés.")
        st.stop()

    annotated = cv2.cvtColor(processed, cv2.COLOR_GRAY2BGR) if processed.ndim == 2 else processed.copy()
    for word in result["words"]:
        x, y = word["left"], word["top"]
        w, h = word["width"], word["height"]
        cv2.rectangle(annotated, (x, y), (x + w, y + h), (40, 180, 90), 1)

    with right:
        st.subheader("Zones textuelles détectées")
        st.image(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB), use_container_width=True)

    st.subheader("Texte reconnu")
    st.text_area("Sortie OCR", result["text"], height=220)
    st.subheader("Champs proposés (baseline heuristique)")
    fields = extract_key_fields(result["text"])
    st.json(fields)

    st.download_button(
        "Exporter le résultat JSON",
        data=__import__("json").dumps({"text": result["text"], "fields": fields, "words": result["words"]}, ensure_ascii=False, indent=2),
        file_name="receiptvision_result.json",
        mime="application/json",
    )
else:
    st.info("Importez un ticket pour lancer le prototype.")
