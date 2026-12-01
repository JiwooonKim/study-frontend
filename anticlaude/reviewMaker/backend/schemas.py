from __future__ import annotations

from pydantic import BaseModel, Field


class SettingsIn(BaseModel):
    claude_api_key: str = ""
    naver_client_id: str = ""
    naver_client_secret: str = ""


class ProfileIn(BaseModel):
    samples: list[str] = Field(default_factory=list)


class LongtailKeyword(BaseModel):
    keyword: str
    reason: str = ""


class PostGap(BaseModel):
    title: str
    link: str
    postdate: str
    gap_score: int
    reasons: list[str] = Field(default_factory=list)
    headings: list[str] = Field(default_factory=list)


class AnalysisResult(BaseModel):
    longtail_keywords: list[LongtailKeyword] = Field(default_factory=list)
    posts: list[PostGap] = Field(default_factory=list)
    overall_gap_score: int = 0
    overall_label: str = "분석 없음"
    common_subkeywords: list[str] = Field(default_factory=list)
    required_headings: list[str] = Field(default_factory=list)
    parsed_mobile_count: int = 0
    warnings: list[str] = Field(default_factory=list)


class PhotoTag(BaseModel):
    filename: str
    type: str
    description: str


class SeoReport(BaseModel):
    titles: list[str]
    char_count: int
    char_ok: bool
    keyword_count: int
    density_status: str  # low | good | high
    banned_hits: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    checklist: list[str] = Field(default_factory=list)


class GenerateResponse(BaseModel):
    analysis: AnalysisResult
    photos: list[PhotoTag]
    draft: str
    seo: SeoReport
