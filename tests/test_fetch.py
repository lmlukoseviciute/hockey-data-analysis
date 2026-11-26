import asyncio
import httpx
import pytest
from scraper.fetch import fetch_page


def test_transient_http_error_retries(monkeypatch):
    calls = []

    def respond(request):
        calls.append(request)
        return httpx.Response(503 if len(calls) == 1 else 200, text="ok")

    async def no_wait(_):
        pass

    monkeypatch.setattr(asyncio, "sleep", no_wait)

    async def exercise():
        async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
            return await fetch_page(client, "https://example.test", asyncio.Semaphore(1))

    assert asyncio.run(exercise()) == "ok"
    assert len(calls) == 2


def test_permanent_http_error_fails_without_retry(monkeypatch):
    calls = []

    def respond(request):
        calls.append(request)
        return httpx.Response(404)

    async def no_wait(_):
        pass

    monkeypatch.setattr(asyncio, "sleep", no_wait)

    async def exercise():
        async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
            await fetch_page(client, "https://example.test", asyncio.Semaphore(1))

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(exercise())
    assert len(calls) == 1
