# shellcheck shell=sh
# Sourced by tools/ci/pre-push.sh. Every `uv run --with <pkg>` in the gate asks the package index for the newest
# version first, and with the network down each such call blocks about 45 s before it fails (measured 2026-12-01:
# 47 s with a cold cache, 45 s with a warm one, 1 s with --offline). The gate makes several of them and only Tier 0
# has a time limit, so a dropped connection stalled it for minutes. When the index is unreachable, run uv offline
# from its cache. With the network up, nothing changes.
if ! curl -sSI -o /dev/null --max-time "${GESTALT_UV_PROBE_S:-3}" https://pypi.org/simple/ 2>/dev/null; then
  export UV_OFFLINE=1
  echo "gestalt: package index unreachable -- running uv offline from its cache" >&2
fi
