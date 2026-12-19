from config import FIELDS
from extract_fields import extract_key_fields

HEADER = """TAN WOON YANN
BOOK TA .K (TAMAN DAYA) SDN BHD
(789417-W)
NO.53 55,57 & 59, JALAN SAGU 18,
TAMAN DAYA,
81100 JOHOR BAHRU,
JOHOR.
TEL: 07-3507405"""


def test_company_skips_cashier_line():
    assert extract_key_fields(HEADER)["company"] == "BOOK TA .K (TAMAN DAYA) SDN BHD"


def test_company_joins_split_name_and_drops_registration():
    assert extract_key_fields("POPULAR BOOK\nCO. (M) SDN BHD\n(CO. NO. 113825-W)")["company"] == "POPULAR BOOK CO. (M) SDN BHD"
    assert extract_key_fields("AEON CO. (M) BHD (126926-H)\n3RD FLR")["company"] == "AEON CO. (M) BHD"


def test_address_block_joined():
    assert extract_key_fields(HEADER)["address"] == "NO.53 55,57 & 59, JALAN SAGU 18, TAMAN DAYA, 81100 JOHOR BAHRU, JOHOR."


def test_no_address_hint_gives_none():
    assert extract_key_fields("SHOP ABC SDN BHD\nTEL: 03-1234\nTOTAL 5.00")["address"] is None


def test_total_on_next_line():
    assert extract_key_fields("TOTAL\n9.00")["total"] == "9.00"


def test_subtotal_and_cash_ignored():
    assert extract_key_fields("SUBTOTAL 8.49\nROUNDING 0.01\nTOTAL 8.50\nCASH 10.00\nCHANGE 1.50")["total"] == "8.50"


def test_total_qty_excluded():
    assert extract_key_fields("TOTAL QTY: 2\nTOTAL INCL. GST 31.00")["total"] == "31.00"


def test_rounded_total_preferred():
    assert extract_key_fields("TOTAL 8.49\nROUNDED TOTAL (RM): 8.50")["total"] == "8.50"


def test_date_variants():
    assert extract_key_fields("DATE: 25/12/2018 08:13:39 PM")["date"] == "25/12/2018"
    assert extract_key_fields("12 MAR 2018 10:00")["date"] == "12 MAR 2018"


def test_empty_text_all_none():
    assert extract_key_fields("") == {f: None for f in FIELDS}


def test_address_stops_on_noisy_ocr_line():
    text = "ONE SEAFOOD SDN BHD\nNO.1, JALAN AIR HITAM\n43800 DENGKIL, SELANGOR,\n| TAX INVOICE"
    assert extract_key_fields(text)["address"] == "NO.1, JALAN AIR HITAM 43800 DENGKIL, SELANGOR,"
