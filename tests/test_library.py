from disc.library import parse_track_number
from disc.ui.main_window import format_duration


def test_parse_track_number_accepts_simple_and_total_forms():
    assert parse_track_number("7") == 7
    assert parse_track_number("7/12") == 7


def test_parse_track_number_rejects_missing_or_invalid_values():
    assert parse_track_number("") is None
    assert parse_track_number("disc one") is None
    assert parse_track_number("0/12") is None


def test_format_duration():
    assert format_duration(125.9) == "2:05"
    assert format_duration(None) == "—"
