from fastapi import APIRouter

from config import AppError, load_config, load_profile, save_profile
from schemas import ProfileIn
from services.claude_client import ask

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.get("")
def get_profile():
    return load_profile()


@router.put("")
async def put_profile(body: ProfileIn):
    samples = [s.strip() for s in body.samples if s.strip()][:3]
    profile = {"samples": samples, "style_summary": ""}
    if samples:
        if not load_config()["claude_api_key"]:
            raise AppError("말투 분석에는 Claude API 키가 필요합니다. 먼저 [API 키 설정]을 완료해 주세요.")
        joined = "\n\n---\n\n".join(samples)
        profile["style_summary"] = (
            await ask(
                "블로그 글쓴이의 문체를 분석해 다른 글 작성 시 따라 쓸 수 있는 지침으로 요약하세요. "
                "어미(예: ~했어요/~했답니다), 문단 길이와 호흡, 이모지 사용 빈도·종류, 자주 쓰는 표현을 5~8줄로 정리.",
                joined,
                1024,
            )
        ).strip()
    save_profile(profile)
    return profile
