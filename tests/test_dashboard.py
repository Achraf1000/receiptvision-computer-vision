from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PAGE = Path(__file__).resolve().parents[1] / "src" / "pages" / "1_Tableau_de_bord.py"
RESULTS = Path(__file__).resolve().parents[1] / "results" / "tables" / "tesseract_psm6_val.csv"


@pytest.mark.skipif(not RESULTS.exists(), reason="résultats val absents")
def test_dashboard_renders_committed_results():
    at = AppTest.from_file(str(PAGE), default_timeout=60).run()
    assert not at.exception
    at.multiselect[0].set_value(["tesseract_psm6_val"]).run()
    assert not at.exception
    summary = at.dataframe[0].value
    assert summary.loc["original", "CER moyen"] == pytest.approx(0.138, abs=1e-3)
    effect = at.dataframe[1].value.set_index("prétraitement")
    # Chiffres publiés dans results/README.md (tolérance de ±0.01).
    assert effect.loc["gris + CLAHE", ["tickets améliorés", "tickets dégradés"]].tolist() == [25, 36]
    assert effect.loc["seuillage adaptatif", ["tickets améliorés", "tickets dégradés"]].tolist() == [13, 73]
