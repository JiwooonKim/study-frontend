"""Claude API 호출 공통 래퍼."""
from __future__ import annotations

import json
import re
from typing import Any

import anthropic

from config import MODEL, AppError, load_config


def get_client() -> anthropic.AsyncAnthropic:
    key = load_config()["claude_api_key"]
    if not key:
        raise AppError("Claude API 키가 설정되지 않았습니다. 상단 [API 키 설정]에서 입력해 주세요.")
    return anthropic.AsyncAnthropic(api_key=key)


def parse_json(text: str) -> Any:
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    start = min([i for i in (text.find("{"), text.find("[")) if i != -1], default=-1)
    if start == -1:
        raise ValueError("JSON을 찾을 수 없습니다")
    end = max(text.rfind("}"), text.rfind("]"))
    return json.loads(text[start : end + 1])


async def ask(system: str, content: str | list[dict], max_tokens: int = 4096) -> str:
    client = get_client()
    try:
        resp = await client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": content}],
        )
    except anthropic.AuthenticationError:
        raise AppError("Claude API 키가 올바르지 않습니다.", 401)
    except anthropic.RateLimitError:
        raise AppError("Claude API 요청 한도를 초과했습니다. 잠시 후 다시 시도해 주세요.", 429)
    except anthropic.APIError as e:
        raise AppError(f"Claude API 오류: {e}", 502)
    return "".join(b.text for b in resp.content if b.type == "text")


async def ask_json(system: str, content: str | list[dict], max_tokens: int = 4096) -> Any:
    system += "\n반드시 설명 없이 유효한 JSON만 출력하세요."
    text = await ask(system, content, max_tokens)
    try:
        return parse_json(text)
    except (ValueError, json.JSONDecodeError):
        # 1회 재시도
        text = await ask(system, content, max_tokens)
        try:
            return parse_json(text)
        except (ValueError, json.JSONDecodeError):
            raise AppError("AI 응답을 해석하지 못했습니다. 다시 시도해 주세요.", 502)
