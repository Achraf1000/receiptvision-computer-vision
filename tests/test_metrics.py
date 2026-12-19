import pytest

from metrics import field_match, normalize_field, normalize_text, text_metrics


def test_normalize_text_case_and_whitespace():
    assert normalize_text("  Total\n\t9.00 ") == "TOTAL 9.00"


def test_metrics_ignore_case_and_spacing():
    assert text_metrics("TOTAL 9.00", "total   9.00") == {"cer": 0.0, "wer": 0.0}


def test_metrics_known_values():
    assert text_metrics("ABCD", "ABXD")["cer"] == pytest.approx(0.25)
    assert text_metrics("A B", "A C")["wer"] == pytest.approx(0.5)


def test_empty_hypothesis_scores_one():
    assert text_metrics("ABC", "  ") == {"cer": 1.0, "wer": 1.0}


def test_empty_reference_raises():
    with pytest.raises(ValueError):
        text_metrics(" ", "A")


def test_normalize_total():
    assert normalize_field("total", "RM 1,234.50") == "1234.50"
    assert normalize_field("total", "9") == "9.00"
    assert normalize_field("total", "9,00") == "9.00"


def test_field_match():
    assert field_match("company", "Book Ta .K", "BOOK  TA .K")
    assert not field_match("date", "25/12/2018", None)
    assert not field_match("total", None, None)  # pas de vérité terrain : jamais un succès


def test_normalize_date_iso():
    assert normalize_field("date", "25/12/2018") == normalize_field("date", "25-12-18") == "2018-12-25"
    assert normalize_field("date", "12 MAR 2018") == normalize_field("date", "12-MAR-18") == "2018-03-12"
    assert normalize_field("date", "2018-03-12") == "2018-03-12"
    assert normalize_field("date", "garbage") == "GARBAGE"


def test_company_and_address_ignore_spacing():
    # Le découpage en lignes change l'espacement autour des virgules : il n'est pas compté comme une erreur.
    assert field_match("address", "27, JALAN DEDAP 13, TAMAN JOHOR JAYA", "27,JALAN DEDAP 13, TAMAN JOHOR JAYA")
    assert not field_match("address", "27, JALAN DEDAP 13", "27, JALAN DEDAP 15")
