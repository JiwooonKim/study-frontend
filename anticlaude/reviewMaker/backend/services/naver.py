"""네이버 블로그 검색 API + 모바일 본문 파싱(실패 시 조용히 폴백)."""
from __future__ import annotations

import asyncio
import html
import re

import httpx

from config import AppError

SEARCH_URL = "https://openapi.naver.com/v1/search/blog.json"
_TAG = re.compile(r"<[^>]+>")


def clean(text: str) -> str:
    return html.unescape(_TAG.sub("", text)).strip()


async def search_blog(keyword: str, client_id: str, client_secret: str, display: int = 10) -> list[dict]:
    headers = {"X-Naver-Client-Id": client_id, "X-Naver-Client-Secret": client_secret}
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            resp = await client.get(
                SEARCH_URL, headers=headers, params={"query": keyword, "display": display, "sort": "sim"}
            )
    except httpx.HTTPError:
        raise AppError("네이버 검색 API에 연결하지 못했습니다. 네트워크를 확인해 주세요.", 502)
    if resp.status_code in (401, 403):
        raise AppError("네이버 Client ID/Secret이 올바르지 않거나 검색 API 권한이 없습니다.", 401)
    if resp.status_code != 200:
        raise AppError(f"네이버 검색 API 오류({resp.status_code})", 502)
    return [
        {
            "title": clean(it.get("title", "")),
            "link": it.get("link", ""),
            "description": clean(it.get("description", "")),
            "bloggername": it.get("bloggername", ""),
            "postdate": it.get("postdate", ""),
        }
        for it in resp.json().get("items", [])
    ]


def to_mobile_url(link: str) -> str | None:
    m = re.match(r"https?://(?:www\.)?blog\.naver\.com/([^/?#]+)/(\d+)", link)
    if m:
        return f"https://m.blog.naver.com/{m.group(1)}/{m.group(2)}"
    m = re.match(r"https?://(?:www\.)?blog\.naver\.com/PostView\.naver\?.*?blogId=([^&]+).*?logNo=(\d+)", link)
    if m:
        return f"https://m.blog.naver.com/{m.group(1)}/{m.group(2)}"
    if "m.blog.naver.com" in link:
        return link
    return None


_HEADING = re.compile(
    r'<div class="se-module se-module-text[^"]*se-title-text[^"]*".*?</div>\s*</div>|'
    r'<span class="se-fs-fs(?:24|28|32)[^"]*"[^>]*>(.*?)</span>',
    re.S,
)


async def fetch_headings(link: str) -> list[str] | None:
    """모바일 글에서 소제목 추출. 실패하면 None(호출 측이 요약문 폴백)."""
    url = to_mobile_url(link)
    if not url:
        return None
    try:
        async with httpx.AsyncClient(
            timeout=4, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0 (Linux; Android 13)"}
        ) as client:
            resp = await client.get(url)
        if resp.status_code != 200:
            return None
        found = []
        for m in _HEADING.finditer(resp.text):
            text = clean(m.group(1) or m.group(0))
            if 2 <= len(text) <= 60 and text not in found:
                found.append(text)
        return found[:8] or None
    except Exception:  # noqa: BLE001 - 차단/오류는 모두 폴백 처리
        return None


async def fetch_headings_many(links: list[str]) -> list[list[str] | None]:
    return await asyncio.gather(*(fetch_headings(l) for l in links))
