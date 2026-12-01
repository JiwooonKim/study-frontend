"""결정적(AI 비의존) SEO·가독성 검수 로직."""
from __future__ import annotations

import re

from schemas import SeoReport

GUIDE_TAG = re.compile(r"\[(?:📸|📍)[^\]]*\]")
SPECIAL_REPEAT = re.compile(r"([!?~.*♥❤★☆♡=+#@$%^&])\1{3,}")
CHECKLIST = [
    "직접 찍은 사진만 사용했는지 확인",
    "발행 후 제목·내용을 대폭 수정하지 않기",
    "네이버 지도 첨부 및 장소 정보 최종 확인",
    "사진 순서와 [📸 사진 삽입] 가이드 일치 확인",
    "협찬/광고가 있다면 공정위 표기 문구 추가",
]


def strip_guides(text: str) -> str:
    return GUIDE_TAG.sub("", text)


def count_chars(text: str) -> int:
    """공백 제외 글자 수 (사진/지도 가이드 태그 제외)."""
    return len(re.sub(r"\s", "", strip_guides(text)))


def count_keyword(text: str, keyword: str) -> int:
    return strip_guides(text).count(keyword.strip()) if keyword.strip() else 0


def density_status(count: int) -> str:
    return "low" if count <= 2 else "good" if count <= 5 else "high"


def fix_titles(titles: list[str], keyword: str) -> list[str]:
    """모든 제목이 메인 키워드로 시작하도록 보정하고 5개로 맞춘다."""
    kw = keyword.strip()
    fixed: list[str] = []
    for t in titles:
        t = t.strip()
        if not t:
            continue
        if not t.startswith(kw):
            t = f"{kw} {t.replace(kw, '').strip(' -:,')}".strip()
        if t not in fixed:
            fixed.append(t)
    fallback = [f"{kw} 솔직 후기", f"{kw} 방문 후기 총정리", f"{kw} 가기 전 꿀팁", f"{kw} 가격·위치 정리", f"{kw} 다녀온 후기"]
    for f in fallback:
        if len(fixed) >= 5:
            break
        if f not in fixed:
            fixed.append(f)
    return fixed[:5]


def normalize_tags(tags: list[str], keyword: str, limit: int = 15) -> list[str]:
    out: list[str] = []
    for t in [keyword, *tags]:
        t = "#" + re.sub(r"[\s#]+", "", t)
        if len(t) > 1 and t not in out:
            out.append(t)
    return out[:limit]


def find_banned(text: str, words: list[str]) -> list[str]:
    body = strip_guides(text)
    return [w for w in words if w and w in body]


def duplicate_sentences(text: str) -> list[str]:
    seen, dups = set(), []
    for s in re.split(r"[.!?\n]+", strip_guides(text)):
        s = s.strip()
        if len(s) >= 15:
            if s in seen and s not in dups:
                dups.append(s)
            seen.add(s)
    return dups


def check(draft: str, keyword: str, titles: list[str], tags: list[str], banned_words: list[str]) -> SeoReport:
    chars = count_chars(draft)
    kw_count = count_keyword(draft, keyword)
    banned = find_banned(draft, banned_words)
    warnings: list[str] = []
    if chars < 1500:
        warnings.append(f"본문이 {chars:,}자로 1,500자 미만입니다. 경험을 더 보강해 주세요.")
    status = density_status(kw_count)
    if status == "low":
        warnings.append(f"메인 키워드가 {kw_count}회로 부족합니다. 3~5회가 적정합니다.")
    elif status == "high":
        warnings.append(f"메인 키워드가 {kw_count}회로 과다 반복되어 누락 위험이 있습니다.")
    if banned:
        warnings.append("상업성 오해를 줄 수 있는 단어: " + ", ".join(banned))
    if SPECIAL_REPEAT.search(strip_guides(draft)):
        warnings.append("특수문자가 과도하게 반복되었습니다.")
    for s in duplicate_sentences(draft)[:3]:
        warnings.append(f"중복 문장 발견: \"{s[:30]}…\"")
    return SeoReport(
        titles=fix_titles(titles, keyword),
        char_count=chars,
        char_ok=chars >= 1500,
        keyword_count=kw_count,
        density_status=status,
        banned_hits=banned,
        warnings=warnings,
        tags=normalize_tags(tags, keyword),
        checklist=CHECKLIST,
    )
