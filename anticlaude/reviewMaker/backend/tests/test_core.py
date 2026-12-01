import io
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image

from services import keyword_gap, naver, seo_checker, vision, writer
from schemas import PhotoTag


def test_density_boundaries():
    assert [seo_checker.density_status(n) for n in (0, 2, 3, 5, 6)] == ["low", "low", "good", "good", "high"]


def test_char_count_excludes_spaces_and_guides():
    text = "안녕 하세요\n[📸 사진 삽입: a.jpg - 설명]\n[📍 네이버 지도 첨부: 장소]"
    assert seo_checker.count_chars(text) == 5


def test_keyword_count_ignores_guides():
    text = "성수 팝업 후기 성수 팝업 [📸 사진 삽입: 성수 팝업.jpg - 성수 팝업]"
    assert seo_checker.count_keyword(text, "성수 팝업") == 2


def test_fix_titles_prefixes_keyword_and_returns_five():
    out = seo_checker.fix_titles(["후기 성수 팝업 총정리", "성수 팝업 꿀팁"], "성수 팝업")
    assert len(out) == 5 and all(t.startswith("성수 팝업") for t in out)
    assert len(set(out)) == 5


def test_tags_normalized_and_limited():
    tags = seo_checker.normalize_tags(["#a b", "a b", *[f"t{i}" for i in range(30)]], "키워드")
    assert tags[0] == "#키워드" and len(tags) == 15 and len(set(tags)) == 15


def test_check_flags_problems():
    draft = "최저가!!!!! " + "성수 팝업 " * 7
    r = seo_checker.check(draft, "성수 팝업", [], [], ["최저가"])
    assert r.density_status == "high" and not r.char_ok
    assert r.banned_hits == ["최저가"] and len(r.titles) == 5
    assert any("특수문자" in w for w in r.warnings)


def test_mobile_url_conversion():
    assert naver.to_mobile_url("https://blog.naver.com/abc/1234") == "https://m.blog.naver.com/abc/1234"
    assert naver.to_mobile_url("https://example.com/x") is None


def test_gap_score_old_thin_post_scores_high():
    old = {"postdate": "20200101", "description": "짧다"}
    new = {"postdate": "20260801", "description": "x" * 200}
    s_old, _ = keyword_gap.score_post(old, None, date(2026, 12, 1))
    s_new, _ = keyword_gap.score_post(new, None, date(2026, 12, 1))
    assert s_old >= 90 and s_new <= 10


def test_resize_limits_width_and_outputs_jpeg():
    buf = io.BytesIO()
    Image.new("RGB", (4000, 3000), "red").save(buf, "PNG")
    out = Image.open(io.BytesIO(vision.resize_image(buf.getvalue())))
    assert out.format == "JPEG" and out.width == 1024 and out.height == 768


def test_writer_removes_unknown_photo_tags_and_appends_missing():
    photos = [PhotoTag(filename="a.jpg", type="음식", description="파스타"), PhotoTag(filename="b.jpg", type="외관", description="입구")]
    draft = "본문 [📸 사진 삽입: a.jpg - 파스타] 중간 [📸 사진 삽입: ghost.jpg - 없음]"
    out = writer._clean_photo_tags(draft, photos)
    assert "ghost.jpg" not in out and "b.jpg" in out and out.count("a.jpg") == 1

