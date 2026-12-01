"""빈집(공략 가능성) 점수 계산 + AI 롱테일/소제목 분석."""
from __future__ import annotations

from datetime import date, datetime

from config import load_config
from schemas import AnalysisResult, LongtailKeyword, PostGap
from services import naver
from services.claude_client import ask_json


def months_since(postdate: str, today: date | None = None) -> int | None:
    today = today or date.today()
    try:
        d = datetime.strptime(postdate, "%Y%m%d").date()
    except ValueError:
        return None
    return max(0, (today.year - d.year) * 12 + today.month - d.month)


def score_post(post: dict, headings: list[str] | None, today: date | None = None) -> tuple[int, list[str]]:
    """0~100. 높을수록 공략하기 좋은(오래됐거나 부실한) 글."""
    score, reasons = 0, []
    age = months_since(post.get("postdate", ""), today)
    if age is not None:
        score += round(min(age / 24, 1) * 60)  # 24개월 이상이면 60점 만점
        if age >= 12:
            reasons.append(f"작성 후 {age}개월 경과")
    desc_len = len(post.get("description", ""))
    if headings is not None:
        if len(headings) < 3:
            score += 40
            reasons.append("소제목 구조 부실")
        elif len(headings) < 5:
            score += 15
    else:  # 요약문 기반 폴백
        if desc_len < 60:
            score += 40
            reasons.append("요약문 정보량 부족")
        elif desc_len < 100:
            score += 20
    return min(score, 100), reasons


def label_for(score: int) -> str:
    return "공략 추천" if score >= 60 else "보통" if score >= 35 else "경쟁 치열"


async def analyze(keyword: str, category: str) -> AnalysisResult:
    cfg = load_config()
    result = AnalysisResult()
    posts: list[dict] = []

    if cfg["naver_client_id"] and cfg["naver_client_secret"]:
        posts = await naver.search_blog(keyword, cfg["naver_client_id"], cfg["naver_client_secret"])
    else:
        result.warnings.append("네이버 API 키가 없어 상위 글 분석을 건너뛰고 AI 추천만 제공합니다.")

    headings: list[list[str] | None] = [None] * len(posts)
    if posts:
        top = await naver.fetch_headings_many([p["link"] for p in posts[:5]])
        headings[: len(top)] = top
        result.parsed_mobile_count = sum(1 for h in top if h)
        if result.parsed_mobile_count == 0:
            result.warnings.append("본문 파싱이 차단되어 검색 요약문 기반으로 분석했습니다.")

    for post, hs in zip(posts, headings):
        s, reasons = score_post(post, hs)
        result.posts.append(
            PostGap(
                title=post["title"],
                link=post["link"],
                postdate=post["postdate"],
                gap_score=s,
                reasons=reasons,
                headings=hs or [],
            )
        )
    if result.posts:
        result.overall_gap_score = round(sum(p.gap_score for p in result.posts) / len(result.posts))
        result.overall_label = label_for(result.overall_gap_score)

    summary = "\n".join(
        f"- {p['title']} ({p['postdate']}): {p['description'][:120]}"
        + (f" / 소제목: {', '.join(h)}" if h else "")
        for p, h in zip(posts, headings)
    ) or "(상위 글 데이터 없음)"
    data = await ask_json(
        "당신은 네이버 블로그 SEO 전문가입니다. 새 블로그도 상위 노출 가능한 구체적 롱테일 키워드를 제안합니다. "
        "검색량은 알 수 없으므로 추정임을 전제로 하세요.",
        f"카테고리: {category}\n메인 키워드: {keyword}\n상위 글:\n{summary}\n\n"
        '다음 JSON으로 답하세요: {"longtail_keywords":[{"keyword":"","reason":""}] (3~5개, 메인 키워드보다 구체적), '
        '"common_subkeywords":["" ...] (최대 8개), "required_headings":["" ...] (독자가 기대하는 소제목 4~6개)}',
        2048,
    )
    result.longtail_keywords = [LongtailKeyword(**k) for k in data.get("longtail_keywords", [])][:5]
    result.common_subkeywords = list(data.get("common_subkeywords", []))[:8]
    result.required_headings = list(data.get("required_headings", []))[:6]
    return result
