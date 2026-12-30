"""Shared path checks, content fingerprints and reversible same-volume moves."""
from contextlib import contextmanager
from hashlib import file_digest, sha256
import json
import os
from pathlib import PureWindowsPath
import shutil
import stat


def checked_relative(name):
    if not isinstance(name, str) or "\\" in name or ":" in name or any(
        part in ("", ".", "..") or part.endswith((" ", ".")) or PureWindowsPath(part).is_reserved()
        or any(ord(c) < 32 or c in '<>"|?*' for c in part)
        for part in name.split("/")
    ):
        raise ValueError(f"Unsafe path: {name!r}")
    return name


def plain(path):
    """Refuse symlinks and NTFS reparse points, including broken ones."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Refusing linked path: {path}")
    if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
        raise ValueError(f"Unsupported file type: {path}")
    return True


def safe(root, name):
    path = root
    for part in checked_relative(name).split("/"):
        path /= part
        plain(path)
    return path


def fingerprint(path):
    if not plain(path):
        return None
    if path.is_file():
        with path.open("rb") as stream:
            return file_digest(stream, "sha256").hexdigest()
    return tree_hash({p.name: fingerprint(p) for p in path.iterdir()})


def tree_hash(entries):
    data = json.dumps(entries, sort_keys=True, ensure_ascii=True).encode()
    return sha256(b"directory\0" + data).hexdigest()


def write_files(root, files):
    for name, data in files.items():
        target = root / checked_relative(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as out:
            out.write(data)


def move_new(src, dst):
    if os.path.lexists(dst):
        raise FileExistsError(f"Unexpected existing destination: {dst}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    src.rename(dst)


@contextmanager
def transaction(folder):
    """A fixed, exclusive scratch directory doubles as a guard against interrupted runs."""
    folder.parent.mkdir(parents=True, exist_ok=True)
    try:
        folder.mkdir()
    except FileExistsError:
        raise ValueError(f"Another operation or incomplete recovery exists: {folder}") from None
    moves = []

    def move(src, dst):
        with (folder / "moves.jsonl").open("a", encoding="utf8") as journal:
            journal.write(json.dumps([str(src), str(dst)]) + "\n")
        move_new(src, dst)
        moves.append((src, dst))

    try:
        yield move
    except BaseException:
        try:
            for src, dst in reversed(moves):
                move_new(dst, src)
        except BaseException as error:
            raise RuntimeError(f"Recovery incomplete. Keep transaction files at {folder}") from error
        shutil.rmtree(folder)
        raise
    shutil.rmtree(folder)
