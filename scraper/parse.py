"""Parse source values without numerical coercion or imputation."""

from urllib.parse import urljoin, urlparse, parse_qs
from bs4 import BeautifulSoup

FIELDS = {
    "name": "team_name_raw",
    "year": "season_year_raw",
    "wins": "wins_raw",
    "losses": "losses_raw",
    "ot-losses": "ot_losses_raw",
    "pct": "win_pct_raw",
    "gf": "goals_for_raw",
    "ga": "goals_against_raw",
    "diff": "goal_difference_raw",
}


def parse_page(html, url):
    soup = BeautifulSoup(html, "html.parser")
    records = []
    for index, row in enumerate(soup.select("tr.team"), 1):
        record = {"source_url": url, "source_row": index}
        for selector, field in FIELDS.items():
            cell = row.select_one("td." + selector)
            if cell is None:
                raise ValueError(f"Missing {selector} at {url}, row {index}")
            record[field] = cell.get_text(strip=True)
        records.append(record)
    if not records:
        raise ValueError(f"No team records found at {url}")
    return records


def page_urls(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    numbers = {1}
    for link in soup.select(".pagination a[href]"):
        url = urljoin(base_url, link["href"])
        if urlparse(url).netloc != urlparse(base_url).netloc:
            raise ValueError("Pagination links must remain on the source host")
        page = parse_qs(urlparse(url).query).get("page_num", ["1"])[0]
        numbers.add(int(page))
    return [f"{base_url}?page_num={number}" for number in range(1, max(numbers) + 1)]
