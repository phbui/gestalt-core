#!/usr/bin/env bash
# Stop hook: warn (never block) when the final chat reply breaks user-rules/chat-replies.md.
# Flags a prose semicolon, nested bullets, more than three headers, or more than 350 words.
# Each hit is logged to ~/.fleet/chat-style.log, so the violation rate is a number. It cannot test "answer first".
# Dry run: echo '{"last_assistant_message":"..."}' | chat-style-warn.sh
INPUT=$(cat)
CHAT_STYLE_INPUT="$INPUT" python3 -I - <<'PY'
import json, os, re, time
try: d = json.loads(os.environ.get("CHAT_STYLE_INPUT") or "{}")
except Exception: d = {}
text = d.get("last_assistant_message") or ""
if not text.strip(): raise SystemExit(0)
prose = re.sub(r"```.*?```", "", text, flags=re.S)   # fenced code and diffs are exempt
prose = re.sub(r"`[^`\n]*`", "", prose)               # so is inline code
prose = re.sub(r"https?://\S+|file://\S+", "", prose)
lines = prose.splitlines()
words = len(prose.split())
hits = []
if ";" in prose: hits.append("semicolon in prose")
if any(re.match(r"^(\s{2,}|\t+)([-*+]|\d+\.)\s", l) for l in lines): hits.append("nested bullets")
headers = sum(1 for l in lines if re.match(r"^#{1,6}\s", l))
if headers > 3: hits.append(f"{headers} headers")
if words > 350: hits.append(f"{words} words")
if not hits: raise SystemExit(0)
if not os.environ.get("CHAT_STYLE_DRY"):
    try:
        p = os.path.expanduser("~/.fleet/chat-style.log")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "a") as f:
            f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "session": d.get("session_id", ""), "words": words, "hits": hits}) + "\n")
    except Exception: pass
print(json.dumps({"systemMessage": "chat-replies: the last reply had " + ", ".join(hits) + ". Answer first, report results, stay under 200 words (user-rules/chat-replies.md)."}))
PY
exit 0
