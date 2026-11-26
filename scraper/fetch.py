import asyncio
import httpx
from scraper.parse import page_urls, parse_page

BASE_URL = "https://www.scrapethissite.com/pages/forms/"


async def fetch_page(client, url, semaphore):
    for attempt in range(3):
        try:
            async with semaphore:
                await asyncio.sleep(0.3)
                response = await client.get(url)
                response.raise_for_status()
                return response.text
        except (httpx.TimeoutException, httpx.TransportError, httpx.HTTPStatusError) as exc:
            if isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code not in (
                429,
                500,
                502,
                503,
                504,
            ):
                raise
            if attempt == 2:
                raise
            await asyncio.sleep(2**attempt)


async def scrape():
    semaphore = asyncio.Semaphore(3)
    async with httpx.AsyncClient(
        timeout=30, follow_redirects=True, headers={"User-Agent": "HockeyPortfolio/1.0 (educational scraper)"}
    ) as client:
        first = await fetch_page(client, BASE_URL, semaphore)
        urls = page_urls(first, BASE_URL)
        pages = [first] + await asyncio.gather(*(fetch_page(client, url, semaphore) for url in urls[1:]))
        records = [record for url, html in zip(urls, pages) for record in parse_page(html, url)]
        keys = [(r["team_name_raw"], r["season_year_raw"]) for r in records]
        if len(set(keys)) != len(keys):
            raise ValueError("Duplicate team-season source records detected")
        return records, len(urls)
