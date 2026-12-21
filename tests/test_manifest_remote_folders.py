"""code-server subscribes to published remote folders, read-only, and nothing more.

Core (aw-workspace src/apps/remote_mounts.py) expands $AW_REMOTE_FOLDERS to
nothing on a host that has not proved a shared mount root, so the volume is
safely absent there. No mapped-folder fallback exists.
"""
import json
from pathlib import Path

M = json.loads((Path(__file__).resolve().parent.parent / "aw-app.json").read_text())
VOLS = M["runtime"]["volumes"]


def test_subscribes_read_only_at_workspace_remote():
    subs = [v for v in VOLS if v["source"] == "$AW_REMOTE_FOLDERS"]
    assert subs == [{"source": "$AW_REMOTE_FOLDERS", "target": "/workspace-remote", "mode": "ro"}]


def test_never_declares_the_mounter_placeholder():
    assert all(v["source"] != "$AW_REMOTE_MOUNTS_ROOT" for v in VOLS)


def test_no_new_privileges_or_devices():
    # core requires fs:workspace-data for the subscriber bind; it must already be declared
    assert "fs:workspace-data" in M["permissions"]
    assert sorted(M["permissions"]) == [
        "containers:manage", "fs:workspace-data", "fs:workspace-read",
        "fs:workspace-write", "notifications:send"]
    assert not any(p.startswith("host:") for p in M["permissions"])
    assert "devices" not in M["runtime"] and "privileged" not in M["runtime"]
