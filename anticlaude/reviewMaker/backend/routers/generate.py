import asyncio
import os

from fastapi import APIRouter, File, Form, UploadFile

from config import MAX_IMAGES, AppError, load_banned_words
from schemas import GenerateResponse
from services import keyword_gap, seo_checker, vision, writer

router = APIRouter(prefix="/api", tags=["generate"])
CATEGORIES = {"맛집/카페", "전시/팝업", "여행"}
MAX_BYTES = 20 * 1024 * 1024


def _unique(name: str, used: set[str]) -> str:
    name = os.path.basename(name) or "photo.jpg"
    base, ext = os.path.splitext(name)
    n, out = 1, name
    while out in used:
        n += 1
        out = f"{base}_{n}{ext}"
    used.add(out)
    return out


@router.post("/generate", response_model=GenerateResponse)
async def generate(
    category: str = Form(...),
    keyword: str = Form(...),
    memo: str = Form(""),
    images: list[UploadFile] = File(default=[]),
):
    keyword = keyword.strip()
    if category not in CATEGORIES:
        raise AppError("카테고리가 올바르지 않습니다.")
    if not keyword:
        raise AppError("메인 키워드를 입력해 주세요.")
    if len(images) > MAX_IMAGES:
        raise AppError(f"사진은 최대 {MAX_IMAGES}장까지 업로드할 수 있습니다.")

    used: set[str] = set()
    raw: list[tuple[str, bytes]] = []
    for f in images:
        data = await f.read()
        if len(data) > MAX_BYTES:
            raise AppError(f"{f.filename}: 파일이 너무 큽니다(최대 20MB).")
        raw.append((_unique(f.filename or "photo.jpg", used), data))

    analysis, photos = await asyncio.gather(
        keyword_gap.analyze(keyword, category), vision.tag_photos(raw, category)
    )
    result = await writer.write(category, keyword, memo, photos, analysis)
    seo = seo_checker.check(result["draft"], keyword, result["titles"], result["tags"], load_banned_words())
    return GenerateResponse(analysis=analysis, photos=photos, draft=result["draft"], seo=seo)
