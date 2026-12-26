"""Serialize ledger CLI transactions on one machine. Never merge divergent histories."""
import errno
import os
import subprocess
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path


# Scheduled jobs run under pythonw.exe, which has no console; without this flag Windows
# opens a visible console window for every console program the job starts.
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class SyncError(RuntimeError):
    pass


class Busy(SyncError):
    """Another process holds the lock past the wait. Carries the lock path."""

    def __init__(self, path):
        super().__init__(f"Ledger busy: {path}")
        self.path = path


@contextmanager
def exclusive(path, timeout=120):
    """A persistent lock file, with an OS lock released even after process death."""
    deadline = time.monotonic() + timeout
    with path.open("a+b") as f:
        while True:
            try:
                f.seek(0)
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                    raise
                if time.monotonic() >= deadline:
                    raise Busy(path) from exc
                time.sleep(0.1)
        yield


def replace_bytes(path, data):
    f = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    tmp = Path(f.name)
    try:
        with f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        # Windows readers can briefly deny replacement. Reuse the flushed file.
        for delay in (0.01, 0.02, 0.04, 0.08, 0.16, 0.32):
            try:
                os.replace(tmp, path)
                return
            except PermissionError:
                time.sleep(delay)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def git(root, *args):
    run = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                         env=dict(os.environ, GIT_TERMINAL_PROMPT="0"), timeout=90,
                         creationflags=NO_WINDOW)
    if run.returncode:
        raise SyncError(f"git {args[0]} failed: {run.stderr.strip()} (check local status before retry)")
    return run.stdout.strip()


def managed(path):
    return path.name == "ledger.jsonl" and (path.parent / ".git").exists()


@contextmanager
def transaction(path):
    path = path.resolve()
    root = path.parent
    root.mkdir(parents=True, exist_ok=True)
    if not managed(path):
        with exclusive(path.with_name(path.name + ".lock")):
            yield False
        return

    lock = Path(git(root, "rev-parse", "--absolute-git-dir")) / "ledger.lock"
    files = ["ledger.jsonl", "REPORT.md"]
    # optional: run records and game context, each created by its first write
    optional = ["runs.jsonl", "context.jsonl"]
    with exclusive(lock):
        if git(root, "branch", "--show-current") != "main":
            raise SyncError("Use the private ledger main checkout")
        git(root, "ls-files", "--error-unmatch", *files)
        if git(root, "status", "--porcelain", "--", *files, *optional):
            raise SyncError("Uncommitted ledger/report/run/context changes. Inspect before retrying.")
        git(root, "fetch", "origin", "main")
        ahead, behind = map(int, git(root, "rev-list", "--left-right", "--count",
                                    "HEAD...FETCH_HEAD").split())
        if ahead and behind:
            raise SyncError("Ledger branches diverged. Reconcile pending events before retrying.")
        if behind:
            git(root, "merge", "--ff-only", "FETCH_HEAD")
        if ahead:
            # Only retry a previous automated push, never publish unrelated local work.
            for rev in git(root, "rev-list", "FETCH_HEAD..HEAD").splitlines():
                if (git(root, "log", "-1", "--format=%s", rev) != "Update recommendation ledger"
                        or set(git(root, "diff", "--name-only", rev + "^", rev).splitlines()) - {*files, *optional}):
                    raise SyncError("Unexpected local commits on ledger main")
        yield True
        present = [name for name in optional if (root / name).exists()]
        tracked = [*files, *present]
        if present:
            git(root, "add", "--", *present)
        if git(root, "status", "--porcelain", "--", *tracked):
            git(root, "commit", "--only", "-m", "Update recommendation ledger", "--", *tracked)
            ahead = True
        if ahead:
            git(root, "push", "origin", "HEAD:refs/heads/main")
