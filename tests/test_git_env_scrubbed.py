"""The suite never runs with git's repository-pointing variables set (tests/conftest.py drops them at import)."""
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def test_no_repo_pointing_git_variables_in_this_process():
    assert not [k for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR") if k in os.environ]


def test_conftest_drops_a_leaked_git_dir(tmp_path):
    """A child pytest started with GIT_DIR pointing at a decoy still passes the check above, and the decoy is never created."""
    decoy = tmp_path / "decoy.git"
    env = dict(os.environ, GIT_DIR=str(decoy), GIT_WORK_TREE=str(tmp_path))
    node = f"{Path(__file__).name}::test_no_repo_pointing_git_variables_in_this_process"
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", node], cwd=REPO / "tests", env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert not decoy.exists()
