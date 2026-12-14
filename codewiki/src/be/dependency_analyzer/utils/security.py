import os
import codecs
from pathlib import Path
from codewiki.src.utils import FileManager

def _inside(base: Path, target: Path) -> bool:
    base_r = base.resolve()
    try:
        target_r = target.resolve()
        return target_r.is_relative_to(base_r)  # py>=3.9
    except AttributeError:
        return str(target.resolve()).startswith(str(base_r))


def assert_safe_path(base_dir: Path, target: Path):
    # Block symlinks (file or dir)
    if target.is_symlink():
        raise PermissionError(f"Symlink blocked: {target}")
    # Block paths that escape repo
    if not _inside(base_dir, target):
        raise PermissionError(f"Path escapes repo: {target} -> {target.resolve()}")


def safe_open_text(base_dir: Path, target: Path):
    assert_safe_path(base_dir, target)
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    fd = os.open(str(target), flags)
    with os.fdopen(fd, "rb") as f:
        raw = f.read()
    return FileManager.decode_bytes(raw)


def safe_read_head(
    base_dir: Path, target: Path, max_bytes: int
) -> tuple[str, int, bool]:
    """Read at most ``max_bytes`` of ``target`` with the same symlink/escape checks
    as :func:`safe_open_text`.

    Returns ``(text, total_size, is_binary)``. ``is_binary`` is True when the
    head contains a NUL byte; callers should then drop the file.
    """
    assert_safe_path(base_dir, target)
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    fd = os.open(str(target), flags)

    try:
        total_size = os.fstat(fd).st_size
        raw = os.read(fd, max(0, int(max_bytes)))
    finally:
        try:
            os.close(fd)
        except OSError:
            pass

    encoding = ""
    if raw.startswith((codecs.BOM_UTF32_LE, codecs.BOM_UTF32_BE)):
        encoding = "utf-32"
    elif raw.startswith(codecs.BOM_UTF8):
        encoding = "utf-8-sig"
    elif raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        encoding = "utf-16"

    is_utf16_or_32 = encoding in ["utf-16", "utf-32"]
    if not is_utf16_or_32 and b"\0" in raw:
        return "", total_size, True

    if encoding:
        try:
            return raw.decode(encoding=encoding), total_size, False
        except UnicodeDecodeError as e:
            # e.start содержит индекс начала ошибочной последовательности байтов
            return raw[:e.start].decode(encoding=encoding), total_size, False
    else:
        try:
            return raw.decode("utf-8"), total_size, False
        except UnicodeDecodeError as e:
            if e.start > 0 and e.start >= (max_bytes - 4):
                return raw[:e.start].decode(encoding="utf-8"), total_size, False
            try:
                return raw.decode("cp1251"), total_size, False
            except UnicodeDecodeError:
                return raw.decode("cp1251", errors="replace"), total_size, False
