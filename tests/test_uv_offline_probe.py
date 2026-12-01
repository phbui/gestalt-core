"""The pre-push gate must run uv offline when the package index is unreachable (2026-12-01).

With the network down every `uv run --with pkg` blocked ~45 s, the gate makes several, and only Tier 0 had a
timeout, so the gate stalled for minutes. tools/ci/uv-offline.sh sets UV_OFFLINE=1 when a short probe fails.
"""
import stat
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
HELPER = REPO / "tools" / "ci" / "uv-offline.sh"
GATE = REPO / "tools" / "ci" / "pre-push.sh"

if not GATE.exists():
    pytest.skip("the pre-push gate is not part of the public tree", allow_module_level=True)


def _run_helper(tmp_path: Path, curl_exit: int) -> tuple[str, str]:
    """Source the helper with a fake curl that exits curl_exit and report UV_OFFLINE."""
    fake = tmp_path / "bin"
    fake.mkdir()
    curl = fake / "curl"
    curl.write_text(f"#!/bin/sh\nexit {curl_exit}\n")
    curl.chmod(curl.stat().st_mode | stat.S_IEXEC)
    env = {"PATH": f"{fake}:/usr/bin:/bin", "HOME": str(tmp_path)}
    env.pop("UV_OFFLINE", None)
    out = subprocess.run(
        ["sh", "-c", f'. "{HELPER}"; printf "%s" "${{UV_OFFLINE:-unset}}"'],
        capture_output=True, text=True, env=env, timeout=20,
    )
    return out.stdout, out.stderr


def test_unreachable_index_sets_uv_offline(tmp_path: Path) -> None:
    value, err = _run_helper(tmp_path, curl_exit=7)
    assert value == "1", f"UV_OFFLINE not set when the index is unreachable: {value!r}"
    assert "running uv offline" in err


def test_reachable_index_leaves_uv_online(tmp_path: Path) -> None:
    value, err = _run_helper(tmp_path, curl_exit=0)
    assert value == "unset", f"UV_OFFLINE set although the index is reachable: {value!r}"
    assert err == ""


def test_gate_sources_the_helper() -> None:
    src = GATE.read_text()
    assert "uv-offline.sh" in src, "pre-push.sh no longer sources tools/ci/uv-offline.sh"
    assert src.index("uv-offline.sh") < src.index("uv run"), "the helper must be sourced before the first uv run"
