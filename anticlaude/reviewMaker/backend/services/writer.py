"""역피라미드 + 경험 중심 초안 생성."""
from __future__ import annotations

import re

from config import load_profile
from schemas import AnalysisResult, PhotoTag
from services import seo_checker
from services.claude_client import ask_json

CATEGORY_RULES = {
    "맛집/카페": "영업시간, 위치/주차, 대표 메뉴와 가격, 웨이팅/예약 여부, 맛·분위기 장단점",
    "전시/팝업": "운영 기간, 위치, 입장료/예약 방법, 웨이팅, 굿즈, 포토존, 관람 소요 시간, 장단점",
    "여행": "동선, 교통, 숙소/식사, 비용, 소요 시간, 추천 포인트와 아쉬운 점",
}
PHOTO_TAG = re.compile(r"\[📸 사진 삽입:\s*([^\s\-\]]+(?:\.[A-Za-z0-9]+)?)\s*-[^\]]*\]")

SYSTEM = (
    "당신은 네이버 블로그 리뷰 작성 도우미입니다. 규칙:\n"
    "1) 서론 직후 핵심 정보 요약 박스(역피라미드)를 먼저 배치하고, 이후 소제목별로 본문을 씁니다.\n"
    "2) 공백 제외 1,500자 이상. 방문 메모에 없는 사실(가격, 시간 등)은 지어내지 말고 '확인 필요'로 표시합니다.\n"
    "3) 직접 경험, 동선, 솔직한 장단점을 반영하고 광고처럼 보이는 표현은 피합니다.\n"
    "4) 문단은 2~3줄 단위로 나눕니다.\n"
    "5) 메인 키워드는 본문에 자연스럽게 3~5회만 사용합니다.\n"
    "6) 각 문단 흐름에 맞는 위치에 `[📸 사진 삽입: 파일명 - 설명]` 형식으로 제공된 사진을 모두 한 번씩 배치합니다. 목록에 없는 파일명은 쓰지 않습니다.\n"
    "7) 장소 안내 문단 끝에 `[📍 네이버 지도 첨부: 장소명]`을 넣습니다.\n"
)


def _prompt(category: str, keyword: str, memo: str, photos: list[PhotoTag], analysis: AnalysisResult) -> str:
    profile = load_profile()
    style = profile.get("style_summary") or "(말투 프로필 없음: 친근한 해요체)"
    photo_lines = "\n".join(f"- {p.filename}: [{p.type}] {p.description}" for p in photos) or "(사진 없음)"
    longtail = ", ".join(k.keyword for k in analysis.longtail_keywords) or "(없음)"
    return (
        f"카테고리: {category} (필수 정보: {CATEGORY_RULES.get(category, '')})\n"
        f"메인 키워드: {keyword}\n세부 키워드 후보: {longtail}\n"
        f"경쟁 글 공통 소제목: {', '.join(analysis.required_headings) or '(없음)'}\n"
        f"내 말투 프로필: {style}\n\n[방문 메모]\n{memo}\n\n[사진 목록]\n{photo_lines}\n\n"
        'JSON으로 답하세요: {"place_name":"","draft":"본문 전체","titles":["제목 5개, 모두 메인 키워드로 시작"],"tags":["해시태그 15개(# 제외 가능)"]}'
    )


def _clean_photo_tags(draft: str, photos: list[PhotoTag]) -> str:
    """목록에 없는 파일명 태그는 제거하고, 빠진 사진은 마무리에 덧붙인다."""
    by_name = {p.filename: p for p in photos}

    def repl(m: re.Match) -> str:
        return m.group(0) if m.group(1) in by_name else ""

    draft = PHOTO_TAG.sub(repl, draft)
    used = set(PHOTO_TAG.findall(draft))
    missing = [p for p in photos if p.filename not in used]
    if missing:
        draft += "\n\n" + "\n".join(f"[📸 사진 삽입: {p.filename} - {p.description}]" for p in missing)
    return draft


async def write(category: str, keyword: str, memo: str, photos: list[PhotoTag], analysis: AnalysisResult) -> dict:
    prompt = _prompt(category, keyword, memo, photos, analysis)
    data = await ask_json(SYSTEM, prompt, 8192)
    draft = str(data.get("draft", ""))
    if seo_checker.count_chars(draft) < 1500:  # 분량 미달 시 1회 보강
        data2 = await ask_json(
            SYSTEM,
            prompt + f"\n\n[이전 초안 - 분량 부족({seo_checker.count_chars(draft)}자). 경험 묘사를 보강해 1,800자 이상으로 다시 작성]\n{draft}",
            8192,
        )
        if seo_checker.count_chars(str(data2.get("draft", ""))) > seo_checker.count_chars(draft):
            data = data2
            draft = str(data2.get("draft", ""))
    return {
        "draft": _clean_photo_tags(draft, photos),
        "titles": list(data.get("titles", [])),
        "tags": list(data.get("tags", [])),
    }
