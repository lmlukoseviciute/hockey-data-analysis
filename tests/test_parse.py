from pathlib import Path
import pytest
from scraper.parse import parse_page, page_urls

HTML = (Path(__file__).parent / "fixtures/hockey_page.html").read_text()


def test_real_source_fields():
    rows = parse_page(HTML, "https://example.test/")
    assert len(rows) == 25
    assert rows[0]["team_name_raw"] == "Boston Bruins"
    assert rows[0]["ot_losses_raw"] == ""
    assert rows[0]["wins_raw"] == "44"


def test_pagination():
    urls = page_urls(HTML, "https://example.test/")
    assert urls[0] == "https://example.test/?page_num=1"
    assert len(urls) >= 2


def test_schema_drift_fails():
    with pytest.raises(ValueError, match="Missing"):
        parse_page(HTML.replace('class="wins"', 'class="changed"'), "test")


def test_empty_page_fails():
    with pytest.raises(ValueError, match="No team"):
        parse_page("<html/>", "test")
