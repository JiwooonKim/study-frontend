from fastapi import APIRouter

from config import load_config, save_config
from schemas import SettingsIn

router = APIRouter(prefix="/api/settings", tags=["settings"])


def _mask(v: str) -> str:
    return "" if not v else ("•" * 8 + v[-4:])


@router.get("")
def get_settings():
    cfg = load_config()
    return {k: {"set": bool(v), "masked": _mask(v)} for k, v in cfg.items()}


@router.put("")
def put_settings(body: SettingsIn):
    save_config(body.model_dump())
    return get_settings()
