"""Immutable source captures, manifest resolution and atomic publication helpers.

Rules these helpers enforce (review finding 14):

* A capture file is never overwritten with different bytes. A re-fetch with new
  content is written under a batch-specific name; identical content is reused.
* A failed re-fetch never silently stands in for a capture. The manifest entry
  keeps the error, and the previous successful entry is carried as an explicit,
  dated ``last_known_good`` that a builder may use only when asked to.
* Builders resolve captures through the manifest and verify bytes and SHA-256
  before reading, instead of opening a fixed filename.
* Manifests, evidence and profiles are written atomically (temp file + replace),
  and a profile release is staged and audited before it replaces the active set.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import tempfile
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class MemoryPage:
    name: str
    body: bytes

    def read_text(self, encoding="utf-8"):
        return self.body.decode(encoding)


# Never serialize web bodies. Separate commands can only replay identical bytes.
_pages: dict[Path, MemoryPage] = {}


def page_for(root: Path, entry: dict) -> MemoryPage:
    path = Path(root) / entry['file']
    page = _pages.get(path)
    if page is None:
        if os.getenv("PROFILE_REPLAY_WEB") != "1" or not entry.get("url", "").startswith("https://"):
            raise CaptureError(f"{path.name}: web body not retained. Fetch and build together or enable PROFILE_REPLAY_WEB=1 for verified replay")
        request = urllib.request.Request(entry['url'], headers={'User-Agent': 'Mozilla/5.0'})
        try:
            with urllib.request.urlopen(request, timeout=35) as response:
                page = MemoryPage(path.name, response.read())
        except OSError as exc:
            raise CaptureError(f"{path.name}: replay failed: {exc}") from exc
    if len(page.body) != entry['bytes'] or sha256_bytes(page.body) != entry['sha256']:
        raise CaptureError(f"{path.name}: replay does not match its manifest bytes/hash")
    _pages[path] = page
    return page


def is_web(filename: str) -> bool:
    return Path(filename).suffix.lower() not in {'.csv', '.json'} and not filename.lower().endswith('.csv.gz')



class CaptureError(RuntimeError):
    """A required capture is missing, failed or does not match its manifest entry."""


def sha256_bytes(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def batch_id(now: datetime | None = None) -> str:
    return (now or datetime.now(timezone.utc)).strftime('%Y%m%dT%H%M%SZ')


def atomic_write_bytes(path: Path, body: bytes) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f'.{path.name}.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as fh:
            fh.write(body)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def atomic_write_text(path: Path, text: str) -> None:
    atomic_write_bytes(path, text.encode('utf-8'))


def write_capture(root: Path, filename: str, body: bytes, batch: str) -> str:
    """Store a capture without ever replacing different bytes; return the file name used."""
    target = Path(root) / filename
    if target.name != filename:
        raise CaptureError('Expected a plain capture filename')
    if is_web(filename):
        if target in _pages and _pages[target].body != body:
            filename = f'{target.stem}-{batch}{target.suffix}'
            target = Path(root) / filename
        if target in _pages and _pages[target].body != body:
            raise CaptureError(f'{filename} already exists with different content')
        _pages[target] = MemoryPage(filename, body)
        return filename
    prefix = body[:4096].lstrip().lower()
    if (any(tag in prefix for tag in (b'<!doctype html', b'<html', b'<head>', b'<body'))
            or prefix.startswith((b'\x89png', b'\xff\xd8', b'gif8', b'%pdf-'))):
        raise CaptureError('Unexpected web response for a data file')
    if target.exists():
        if sha256_file(target) == sha256_bytes(body):
            return filename
        stem, dot, suffix = filename.partition('.')
        filename = f'{stem}-{batch}{dot}{suffix}'
        target = Path(root) / filename
        if target.exists() and sha256_file(target) != sha256_bytes(body):
            raise CaptureError(f'{filename} already exists with different content')
    if not target.exists():
        atomic_write_bytes(target, body)
    return filename


def merge_entry(new: dict, previous: dict | None) -> dict:
    """Keep a failed fetch visible while preserving the last good capture explicitly."""
    if 'error' in new and previous:
        good = previous if 'error' not in previous else previous.get('last_known_good')
        if good:
            new = dict(new, last_known_good=good)
    return new


def resolve_capture(manifest: list | dict, key: str, root: Path, allow_last_known_good: bool = False) -> Path | MemoryPage:
    """Path of a verified capture for ``key``, or raise CaptureError.

    An entry recording a fetch error is refused unless ``allow_last_known_good`` is
    set and the entry carries an earlier successful capture; that fallback must then
    be disclosed by the caller.
    """
    entries = manifest if isinstance(manifest, dict) else {e['key']: e for e in manifest}
    if key not in entries:
        raise CaptureError(f'{key}: not in the source manifest')
    entry = entries[key]
    if 'error' in entry:
        fallback = entry.get('last_known_good')
        if not (allow_last_known_good and fallback):
            raise CaptureError(f"{key}: latest fetch failed ({entry['error']}); no verified capture"
                               + ('; a last-known-good capture exists but was not allowed' if fallback else ''))
        entry = fallback
    if is_web(entry['file']):
        return page_for(root, entry)
    path = Path(root) / entry['file']
    if not path.exists():
        raise CaptureError(f'{key}: {entry["file"]} is missing')
    body = path.read_bytes()
    if len(body) != entry['bytes'] or sha256_bytes(body) != entry['sha256']:
        raise CaptureError(f'{key}: {entry["file"]} does not match its manifest bytes/hash')
    return path


def manifest_problems(manifest: list, root: Path, required: set) -> tuple[list, list]:
    """(problems with required captures, failed non-required keys) for an audit."""
    problems, failed_optional = [], []
    keys = {e['key'] for e in manifest}
    for key in sorted(required - keys):
        problems.append(f'{key}: required but absent from the manifest')
    for entry in manifest:
        if entry['key'] in required:
            try:
                resolve_capture(manifest, entry['key'], root)
            except CaptureError as error:
                problems.append(str(error))
        elif 'error' in entry:
            failed_optional.append({'key': entry['key'], 'error': entry['error']})
        else:
            try:
                resolve_capture(manifest, entry['key'], root)
            except CaptureError as error:
                problems.append(str(error))
    return problems, failed_optional


def release_manifest(paths: list, extra: dict, base: Path) -> dict:
    """Hashes binding one published profile set to the evidence it was built from.

    File names are recorded relative to ``base`` (POSIX separators).
    """
    return dict(extra, released_at=datetime.now(timezone.utc).isoformat(),
                files=[dict(file=Path(p).relative_to(base).as_posix(), sha256=sha256_file(p))
                       for p in sorted(paths)])


def load_json(path: Path):
    return json.loads(Path(path).read_text(encoding='utf-8'))
