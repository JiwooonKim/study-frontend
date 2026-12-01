"""사진 리사이즈(최대 1024px, JPEG) + Claude Vision 태깅. 이미지는 메모리에서만 처리."""
from __future__ import annotations

import base64
import io

from PIL import Image, ImageOps, UnidentifiedImageError

from config import AppError
from schemas import PhotoTag
from services.claude_client import ask_json

MAX_WIDTH = 1024
BATCH = 8


def resize_image(data: bytes) -> bytes:
    try:
        img = Image.open(io.BytesIO(data))
        img = ImageOps.exif_transpose(img).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise AppError("이미지 파일을 읽을 수 없습니다. JPG/PNG/WEBP 파일인지 확인해 주세요.")
    if img.width > MAX_WIDTH:
        img = img.resize((MAX_WIDTH, round(img.height * MAX_WIDTH / img.width)), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, "JPEG", quality=80, optimize=True)
    return out.getvalue()


async def tag_photos(images: list[tuple[str, bytes]], category: str) -> list[PhotoTag]:
    if not images:
        return []
    resized = [(name, resize_image(raw)) for name, raw in images]
    tags: dict[str, PhotoTag] = {}
    for i in range(0, len(resized), BATCH):
        chunk = resized[i : i + BATCH]
        content: list[dict] = []
        for name, jpg in chunk:
            content.append({"type": "text", "text": f"파일명: {name}"})
            content.append(
                {
                    "type": "image",
                    "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(jpg).decode()},
                }
            )
        content.append(
            {
                "type": "text",
                "text": f'카테고리: {category}. 각 사진을 JSON 배열로 설명하세요: [{{"filename":"","type":"외관|메뉴판|음식|내부|전시존|포토존|굿즈|풍경|기타","description":"한 문장(30자 내외)"}}]',
            }
        )
        data = await ask_json("당신은 블로그 사진 분류 도우미입니다. 사진에 보이는 것만 설명하세요.", content, 2048)
        for item in data if isinstance(data, list) else []:
            name = item.get("filename")
            if name in dict(chunk):
                tags[name] = PhotoTag(filename=name, type=item.get("type", "기타"), description=item.get("description", ""))
    # 누락된 파일은 기본값으로 채워 모든 사진이 배치 대상이 되도록 함
    return [tags.get(n) or PhotoTag(filename=n, type="기타", description="설명 없음") for n, _ in images]
