#!/usr/bin/env bash
# From the project root: bash run-story-auto.sh 001 [max_checkpoints]
# STORY_RUNNER is an optional executable accepting one prompt argument and returning plain text.
set -euo pipefail
story="${1:?story number, e.g. 001}"
max="${2:-10}"
[[ $story =~ ^[0-9]{3}$ && $max =~ ^[1-9][0-9]*$ ]] || { echo "Expected NNN [positive limit]" >&2; exit 2; }
skills="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
log="docs/stories/run-$story.log"
prompt="Read $skills/run-story/SKILL.md and follow it with the arguments: $story --auto"
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT

for ((i=0; i<max; i++)); do
  if [[ -n ${STORY_RUNNER:-} ]]; then
    "$STORY_RUNNER" "$prompt" </dev/null >"$scratch/reply"
  else
    # Default adapter: inherit the CLI's configured session model and effort.
    "${CLAUDE_BIN:-claude}" -p "$prompt" --strict-mcp-config \
      --permission-mode acceptEdits --allowedTools "Bash Edit Write Read Glob Grep Agent" \
      --output-format json --max-turns 400 </dev/null >"$scratch/wave.json"
    session=$(python -I - "$scratch" <<'PY'
import json
import sys
from pathlib import Path
root = Path(sys.argv[1])
d = json.loads((root / "wave.json").read_text(encoding="utf-8"))
if d.get("is_error"):
    sys.exit(d.get("result") or "Runner failed")
summary = f"turns={d.get('num_turns')} cost=${d.get('total_cost_usd') or 0:.2f}"
(root / "reply").write_text(f"{summary}\n{d['result'].strip()}\n", encoding="utf-8")
print(d.get("session_id") or "")
PY
)
    if [[ -n $session ]]; then
      python -I "$skills/run-story/scripts/check_models.py" --session "$session" >>"$log" || echo "Check model audit in $log" >&2
    fi
  fi
  tail -n 10 "$scratch/reply" | tee -a "$log"
  case "$(tail -n 1 "$scratch/reply" | tr -d '\r')" in
    "ALL WAVES DONE") break ;;
    "NEEDS USER") echo "stopped: read $log and NEEDS-USER.md"; break ;;
    "WAVE DONE") ;;
    *) echo "Missing final run-story status; see $log" >&2; exit 1 ;;
  esac
done
