"""Candidate snapshot staging, atomic manifest activation, single-writer lock and candidate cleanup."""

from __future__ import annotations

import json
import os
import shutil
import socket
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from .publication import file_sha256

ACTIVE_MANIFEST = "active_manifest.json"
CANDIDATE_MANIFEST = "snapshot_manifest.json"


class SnapshotError(RuntimeError):
    """Raised when a snapshot cannot be staged or activated safely."""


class WriterLockError(RuntimeError):
    """Raised when the workspace writer lock cannot be acquired safely."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def new_snapshot_id() -> str:
    return "snap-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid.uuid4().hex[:8]


# --- Single-writer lock ----------------------------------------------------

def _lock_path(workspace: str | Path) -> Path:
    return Path(workspace) / "snapshots" / "writer.lock"


def _lock_is_stale(path: Path) -> bool:
    """A lock is stale only when this host recorded it and its process no longer exists."""
    try:
        holder = json.loads(path.read_text(encoding="utf-8"))
        pid, host = int(holder["pid"]), holder["host"]
    except (OSError, ValueError, KeyError, TypeError):
        return False
    if host != socket.gethostname():
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except PermissionError:
        return False
    return False


def acquire_writer_lock(workspace: str | Path) -> str:
    path = _lock_path(workspace)
    path.parent.mkdir(parents=True, exist_ok=True)
    token = uuid.uuid4().hex
    payload = json.dumps({"pid": os.getpid(), "host": socket.gethostname(), "token": token, "created_utc": _utc_now()})

    for attempt in range(2):
        try:
            descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            if attempt == 0 and _lock_is_stale(path):
                path.unlink(missing_ok=True)
                continue
            raise WriterLockError(f"Another state-changing operation holds the workspace lock: {path}") from None
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(payload)
        return token
    raise WriterLockError(f"Workspace lock could not be acquired: {path}")


def release_writer_lock(workspace: str | Path, token: str) -> None:
    path = _lock_path(workspace)
    try:
        if json.loads(path.read_text(encoding="utf-8")).get("token") == token:
            path.unlink()
    except (OSError, ValueError):
        pass


@contextmanager
def writer_lock(workspace: str | Path) -> Iterator[str]:
    token = acquire_writer_lock(workspace)
    try:
        yield token
    finally:
        release_writer_lock(workspace, token)


# --- Candidate staging, activation and cleanup ------------------------------

def read_active_manifest(workspace: str | Path) -> dict[str, object] | None:
    path = Path(workspace) / "snapshots" / ACTIVE_MANIFEST
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def stage_candidate(workspace: str | Path, snapshot_id: str) -> Path:
    directory = Path(workspace) / "snapshots" / "candidates" / snapshot_id
    directory.mkdir(parents=True, exist_ok=False)
    return directory


def write_candidate_manifest(directory: str | Path, snapshot_id: str, summary: dict[str, object]) -> dict[str, object]:
    directory = Path(directory)
    manifest = {
        "manifest_version": "1",
        "snapshot_id": snapshot_id,
        "files": {path.name: file_sha256(path) for path in sorted(directory.iterdir()) if path.name != CANDIDATE_MANIFEST},
        "summary": summary,
    }
    (directory / CANDIDATE_MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def activate_snapshot(workspace: str | Path, snapshot_id: str) -> dict[str, object]:
    """Move the validated candidate into place, then commit by atomically replacing the active manifest."""
    snapshots = Path(workspace) / "snapshots"
    candidate = snapshots / "candidates" / snapshot_id
    activated = snapshots / "activated" / snapshot_id
    if not (candidate / CANDIDATE_MANIFEST).is_file():
        raise SnapshotError(f"Candidate snapshot has no manifest: {snapshot_id}")
    if activated.exists():
        raise SnapshotError(f"Snapshot already activated: {snapshot_id}")

    candidate_manifest = json.loads((candidate / CANDIDATE_MANIFEST).read_text(encoding="utf-8"))
    for name, digest in candidate_manifest["files"].items():
        if file_sha256(candidate / name) != digest:
            raise SnapshotError(f"Candidate file changed after manifest creation: {name}")
        (candidate / name).chmod(0o444)
    (candidate / CANDIDATE_MANIFEST).chmod(0o444)

    activated.parent.mkdir(parents=True, exist_ok=True)
    os.replace(candidate, activated)

    active_summary = dict(candidate_manifest["summary"])
    active_summary["publication_status"] = "active"
    active_summary["pipeline_stage_status"] = {
        **active_summary.get("pipeline_stage_status", {}),
        "snapshot_manifest": "passed",
        "activation": "passed",
    }
    active = {
        "manifest_version": "1",
        "snapshot_id": snapshot_id,
        "snapshot_directory": f"snapshots/activated/{snapshot_id}",
        "activated_utc": _utc_now(),
        "files": candidate_manifest["files"],
        "summary": active_summary,
    }
    temporary = snapshots / (ACTIVE_MANIFEST + ".tmp")
    try:
        with temporary.open("w", encoding="utf-8") as handle:
            handle.write(json.dumps(active, indent=2) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, snapshots / ACTIVE_MANIFEST)
    except BaseException:
        temporary.unlink(missing_ok=True)
        if not candidate.exists():
            os.replace(activated, candidate)
        raise
    return active


def cleanup_candidates(workspace: str | Path) -> list[str]:
    """Remove abandoned candidate directories and a leftover manifest temp file; never touches activated snapshots."""
    snapshots = Path(workspace) / "snapshots"
    (snapshots / (ACTIVE_MANIFEST + ".tmp")).unlink(missing_ok=True)
    active = read_active_manifest(workspace)
    active_id = active["snapshot_id"] if active else None
    removed: list[str] = []
    candidates = snapshots / "candidates"
    if candidates.is_dir():
        for entry in sorted(candidates.iterdir()):
            if entry.is_dir() and not entry.is_symlink() and entry.name != active_id:
                shutil.rmtree(entry)
                removed.append(entry.name)
    return removed
