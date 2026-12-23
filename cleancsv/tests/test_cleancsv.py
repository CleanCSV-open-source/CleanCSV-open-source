import pytest

from cleancsv import clean_bytes, parse_date
from cleancsv.cli import main


def test_day_first_and_month_first():
    assert parse_date("03/04/2026") == "2026-04-03"
    assert parse_date("03/04/2026", day_first=False) == "2026-03-04"


def test_impossible_date_is_not_guessed():
    assert parse_date("31/02/2026") is None


def test_removes_blank_rows_duplicates_and_extra_spaces():
    text, report = clean_bytes(b"name,city\n Ada ,  Rome\n,\nAda,Rome\n")
    assert text == "name,city\nAda,Rome\n"
    assert report.blank_rows_removed == 1
    assert report.duplicates_removed == 1


def test_same_date_in_two_formats_is_a_duplicate():
    raw = b"name,joined\nAda,03/04/2026\nAda,2026-04-03\n"
    text, _ = clean_bytes(raw, date_columns=["joined"])
    assert text == "name,joined\nAda,2026-04-03\n"


def test_keep_duplicates():
    text, _ = clean_bytes(b"a,b\n1,2\n1,2\n", keep_duplicates=True)
    assert text == "a,b\n1,2\n1,2\n"


def test_windows_encoding_and_semicolons():
    raw = "nome;città\nNiccolò;Forlì\n".encode("cp1252")
    text, report = clean_bytes(raw)
    assert text == "nome,città\nNiccolò,Forlì\n"
    assert report.encoding == "cp1252"


def test_unrecognised_date_is_kept_and_reported():
    text, report = clean_bytes(b"id,day\n1,soon\n", date_columns=["day"])
    assert "soon" in text
    assert report.unparsed_dates == ["row 2: soon"]


@pytest.mark.parametrize("raw", [b"", b"  \n", b"a,b\n1,2,3\n"])
def test_bad_input_raises(raw):
    with pytest.raises(ValueError):
        clean_bytes(raw)


def test_missing_date_column_raises():
    with pytest.raises(ValueError, match="not found"):
        clean_bytes(b"a,b\n1,2\n", date_columns=["day"])


def test_cli_writes_output_and_protects_input(tmp_path):
    source, target = tmp_path / "in.csv", tmp_path / "out.csv"
    source.write_bytes(b"a,b\n1,2\n1,2\n")
    assert main([str(source), str(target)]) == 0
    assert target.read_text() == "a,b\n1,2\n"
    assert main([str(source), str(source)]) == 1
    assert source.read_bytes() == b"a,b\n1,2\n1,2\n"
