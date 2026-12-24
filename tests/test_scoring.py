import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "LinguAlyzer_Final_Polished"))
from checks import (  # noqa: E402
    arabic_ratio,
    consistency_score,
    extract_numbers,
    extract_placeholders,
    length_ratio,
    parse_glossary,
    score_total,
    terminology_score,
)

GLOSSARY = {"settings": "الإعدادات", "account": "الحساب", "save": "حفظ"}


def test_perfect_components_score_100():
    assert score_total(1.0, 1.0, 1.0, 1.0, 1.0, 1.0) == 100


def test_zero_components_keep_only_length_floor():
    # Length ratio 1.0 is in range, so the 7% length component still counts.
    assert score_total(0.0, 0.0, 0.0, 1.0, 0.0, 0.0) == 7


def test_out_of_range_length_is_penalized_not_zeroed():
    in_range = score_total(1.0, 1.0, 1.0, 1.0, 1.0, 1.0)
    too_long = score_total(1.0, 1.0, 1.0, 3.0, 1.0, 1.0)
    too_short = score_total(1.0, 1.0, 1.0, 0.2, 1.0, 1.0)
    assert too_long == too_short == in_range - 3


def test_semantic_weight_dominates():
    assert score_total(0.0, 1.0, 1.0, 1.0, 1.0, 1.0) == 50


def test_terminology_all_matched():
    score, matched, missed = terminology_score(
        "Open Settings to save your account", "افتح الإعدادات لحفظ الحساب", GLOSSARY
    )
    assert score == 1.0
    assert len(matched) == 3
    assert missed == []


def test_terminology_partial_and_missed_terms_reported():
    score, matched, missed = terminology_score(
        "Open Settings and save", "افتح الإعدادات وخزّن", GLOSSARY
    )
    assert score == 0.5
    assert matched == [("settings", "الإعدادات")]
    assert missed == [("save", "حفظ")]


def test_terminology_no_glossary_term_in_source_scores_full():
    score, matched, missed = terminology_score("Hello there", "مرحبًا", GLOSSARY)
    assert score == 1.0
    assert matched == missed == []


def test_terminology_source_match_is_case_insensitive():
    score, _, _ = terminology_score("SETTINGS", "الإعدادات", GLOSSARY)
    assert score == 1.0


def test_empty_text_edge_cases():
    assert arabic_ratio("") == 0.0
    assert arabic_ratio("123 !!!") == 0.0
    assert extract_placeholders("") == []
    assert extract_numbers("") == []
    assert length_ratio("", "") == 0.0
    assert consistency_score("", "", extract_placeholders) == 1.0


def test_duplicate_placeholders_must_match_in_count():
    assert extract_placeholders("{name} and {name}") == ["{name}", "{name}"]
    assert consistency_score("{name} {name}", "{name}", extract_placeholders) == 0.0
    assert consistency_score("{name} {name}", "{name} و{name}", extract_placeholders) == 1.0


def test_placeholder_formats():
    text = "Hi {name}, %s files for ${user} <b>now</b>"
    # ${user} is captured both as a ${...} token and as its inner {user} token.
    assert extract_placeholders(text) == ["${user}", "%s", "</b>", "<b>", "{name}", "{user}"]


def test_arabic_indic_and_persian_numerals():
    assert extract_numbers("العدد ٤٢") == ["42"]
    assert extract_numbers("عدد ۴۲") == ["42"]
    assert consistency_score("42 items", "٤٢ عنصرًا", extract_numbers) == 1.0
    assert consistency_score("42 items", "٤٣ عنصرًا", extract_numbers) == 0.0


def test_parse_glossary_skips_malformed_lines():
    text = "settings = الإعدادات\nno separator here\n= orphan\nsave=\naccount=الحساب"
    assert parse_glossary(text) == {"settings": "الإعدادات", "account": "الحساب"}
    assert parse_glossary("") == {}
