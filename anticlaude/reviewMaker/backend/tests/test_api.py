from fastapi.testclient import TestClient

import main
from services import claude_client, keyword_gap, naver, vision, writer

client = TestClient(main.app)


def test_generate_end_to_end_with_fake_ai(monkeypatch, tmp_path):
    import config

    monkeypatch.setattr(config, "CONFIG_PATH", tmp_path / "c.json")
    monkeypatch.setattr(config, "PROFILE_PATH", tmp_path / "p.json")
    monkeypatch.setenv("NAVER_CLIENT_ID", "")
    monkeypatch.setenv("NAVER_CLIENT_SECRET", "")

    async def fake_ask_json(system, content, max_tokens=4096):
        text = content if isinstance(content, str) else content[-1]["text"]
        if "longtail_keywords" in text:
            return {"longtail_keywords": [{"keyword": "성수 카페 웨이팅", "reason": "r"}], "common_subkeywords": ["주차"], "required_headings": ["위치"]}
        if isinstance(content, list):
            names = [b["text"].split(": ", 1)[1] for b in content if b["type"] == "text" and b["text"].startswith("파일명")]
            return [{"filename": n, "type": "음식", "description": "맛있어 보임"} for n in names]
        body = "성수 카페 " + "정말 좋았던 방문 경험을 길게 이야기합니다. " * 120
        return {"place_name": "A", "draft": body, "titles": ["후기 성수 카페"], "tags": ["성수"]}

    for mod in (claude_client, keyword_gap, vision, writer):
        monkeypatch.setattr(mod, "ask_json", fake_ask_json, raising=False)

    from io import BytesIO
    from PIL import Image

    buf = BytesIO()
    Image.new("RGB", (2000, 1500), "blue").save(buf, "JPEG")
    files = [("images", (f"p{i}.jpg", buf.getvalue(), "image/jpeg")) for i in range(3)]
    r = client.post("/api/generate", data={"category": "맛집/카페", "keyword": "성수 카페", "memo": "메모"}, files=files)

    assert r.status_code == 200, r.text
    body = r.json()
    assert [p["filename"] for p in body["photos"]] == ["p0.jpg", "p1.jpg", "p2.jpg"]
    assert all(f"[📸 사진 삽입: p{i}.jpg" in body["draft"] for i in range(3))
    assert body["seo"]["char_ok"] and all(t.startswith("성수 카페") for t in body["seo"]["titles"])
    assert body["analysis"]["warnings"]  # 네이버 키 없음 안내
