# 리뷰메이커 (ReviewMaker)

방문 메모 + 직접 찍은 사진 + 네이버 상위 글 분석으로 블로그 리뷰 초안, 사진·지도 배치 가이드, SEO 검수 결과를 만들어 주는 **개인용 로컬 웹앱**입니다.

## 준비물
1. **Python 3.10+** — https://www.python.org (설치 시 "Add python.exe to PATH" 체크)
2. **Node.js 18+** — https://nodejs.org
3. **Claude API 키** — https://console.anthropic.com 에서 발급
4. **네이버 검색 API 키(Client ID/Secret)** — https://developers.naver.com → 애플리케이션 등록 → 사용 API에 "검색" 선택

## 실행
- Windows: `start.bat` 더블클릭
- Mac/Linux: `./start.sh` (최초 1회 `chmod +x start.sh`)

처음 실행하면 패키지를 자동 설치하며 몇 분 걸릴 수 있습니다. 브라우저에서 http://localhost:5173 이 열립니다.

## 사용법
1. 상단 **[API 키 설정]**에서 키를 저장합니다.
2. (선택) **[내 말투 설정]**에 내가 쓴 블로그 글 2~3개를 붙여넣고 저장합니다.
3. 카테고리 → 메인 키워드 → 방문 메모 → 사진(15장 이상 권장)을 입력하고 **[상위 글 분석 및 초안 생성하기]**를 누릅니다. (1~2분 소요)
4. 오른쪽 탭에서 초안 / 키워드 분석 / SEO 검수를 확인하고, **[본문 원클릭 복사]** 후 네이버 스마트에디터 ONE에 붙여넣습니다. `[📸 사진 삽입]`, `[📍 네이버 지도 첨부]` 위치에 직접 사진과 지도를 넣으세요.

## 개인정보·보안
- API 키는 `data/config.json`(git 제외)에 저장되며 Claude/네이버 API 호출 외에는 전송되지 않습니다.
- 사진은 서버 메모리에서 1024px로 줄여 Claude Vision에만 전달하고 디스크에 저장하지 않습니다.
- 서버는 `127.0.0.1`에서만 열립니다.

## 알아둘 점
- 롱테일 키워드의 검색량은 AI 추정치입니다(검색량 API 미사용).
- 네이버 본문 파싱이 막히면 검색 API 요약문 기반으로 자동 전환됩니다.
- 초안의 가격·시간 등은 메모에 없으면 "확인 필요"로 표시되니 발행 전 직접 확인하세요.

## 개발
```
cd backend && .venv\Scripts\python -m pytest tests     # 백엔드 테스트
cd frontend && npm run build                            # 프론트 빌드 검증
```
