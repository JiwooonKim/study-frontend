#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

command -v python3 >/dev/null || { echo "[오류] Python3가 필요합니다."; exit 1; }
command -v npm >/dev/null || { echo "[오류] Node.js가 필요합니다."; exit 1; }

if [ ! -d backend/.venv ]; then
  echo "[1/3] 백엔드 환경 설정 중..."
  python3 -m venv backend/.venv
  backend/.venv/bin/pip install -q -r backend/requirements.txt
fi
[ -d frontend/node_modules ] || { echo "[2/3] 프론트엔드 패키지 설치 중..."; (cd frontend && npm install); }

echo "[3/3] 서버 실행 중... http://localhost:5173 (종료: Ctrl+C)"
(cd backend && .venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000) &
BACK=$!
trap 'kill $BACK 2>/dev/null' EXIT
(cd frontend && npm run dev -- --host 127.0.0.1 --open)
