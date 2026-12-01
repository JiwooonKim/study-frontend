"""로컬 JSON 저장소(설정/프로필/금칙어) 접근."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

DATA_DIR = Path(os.environ.get("REVIEWMAKER_DATA_DIR", Path(__file__).resolve().parent.parent / "data"))
CONFIG_PATH = DATA_DIR / "config.json"
PROFILE_PATH = DATA_DIR / "profile.json"
BANNED_PATH = DATA_DIR / "banned_words.json"

MODEL = "claude-sonnet-5-5"
MAX_IMAGES = 25


class AppError(Exception):
    """사용자에게 그대로 보여줄 수 있는 오류."""

    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.message = message
        self.status = status


def _read(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_config() -> dict[str, str]:
    cfg = _read(CONFIG_PATH, {})
    return {
        "claude_api_key": cfg.get("claude_api_key") or os.environ.get("ANTHROPIC_API_KEY", ""),
        "naver_client_id": cfg.get("naver_client_id") or os.environ.get("NAVER_CLIENT_ID", ""),
        "naver_client_secret": cfg.get("naver_client_secret") or os.environ.get("NAVER_CLIENT_SECRET", ""),
    }


def save_config(updates: dict[str, str]) -> None:
    cfg = _read(CONFIG_PATH, {})
    for key, value in updates.items():
        if value:  # 빈 값은 기존 값을 유지
            cfg[key] = value.strip()
    _write(CONFIG_PATH, cfg)


def load_profile() -> dict[str, Any]:
    return _read(PROFILE_PATH, {"samples": [], "style_summary": ""})


def save_profile(profile: dict[str, Any]) -> None:
    _write(PROFILE_PATH, profile)


def load_banned_words() -> list[str]:
    return list(_read(BANNED_PATH, {}).get("words", []))
