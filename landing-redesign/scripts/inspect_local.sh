#!/usr/bin/env bash
# 프로젝트 폴더를 잠깐 로컬 서버로 띄우고 taste-skill 인스펙터를 1440/768/390에서 돌린 뒤 서버를 끈다.
#
#   inspect_local.sh <project_dir> <out_dir> [port]
#
# file:// 대신 http로 여는 이유: 페이지의 상대 경로 이미지와 스크립트, 폰트가 실제 배포와 같은 방식으로 로드된다.
# 인스펙터는 Claude Code(~/.claude/skills), Codex(~/.codex/skills), 공용(~/.agents/skills) 순서로 찾는다.
# 다른 곳에 있으면 TASTE_INSPECT로 경로를 준다. 종료 코드는 인스펙터의 것 (0 = FAIL 없음, 1 = FAIL 있음).
set -uo pipefail

PROJECT="${1:?프로젝트 폴더를 주세요}"
OUT="${2:?결과 폴더를 주세요}"
PORT="${3:-4174}"
INSPECT="${TASTE_INSPECT:-}"
if [ -z "$INSPECT" ]; then
  for base in "$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.agents/skills"; do
    if [ -f "$base/design-taste-frontend/scripts/inspect.mjs" ]; then
      INSPECT="$base/design-taste-frontend/scripts/inspect.mjs"; break
    fi
  done
fi

[ -f "$PROJECT/index.html" ] || { echo "index.html이 없습니다: $PROJECT" >&2; exit 2; }
[ -n "$INSPECT" ] && [ -f "$INSPECT" ] || { echo "인스펙터를 찾지 못했습니다 (design-taste-frontend 스킬 필요). TASTE_INSPECT로 경로를 줄 수 있습니다." >&2; exit 2; }
if command -v lsof >/dev/null && lsof -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
  echo "포트 $PORT가 이미 쓰이고 있습니다. 다른 포트를 세 번째 인자로 주세요." >&2; exit 2
fi

python3 -m http.server "$PORT" --directory "$PROJECT" >/dev/null 2>&1 &
SERVER=$!
trap 'kill "$SERVER" 2>/dev/null' EXIT
for _ in $(seq 1 20); do
  curl -s -o /dev/null "http://localhost:$PORT/" && break
  sleep 0.25
done

echo "로컬 서버: http://localhost:$PORT/ (검사 후 자동 종료)"
node "$INSPECT" "http://localhost:$PORT/" --out "$OUT"
