# src/remote_runner/locking.py
"""跨平台文件锁：POSIX 用 fcntl.flock，Windows 用 msvcrt.locking。

acquire() 返回文件对象，调用方关闭（或 release()）即释放锁。
进程异常退出时操作系统会自动释放，无需手动清锁。
"""
import os
from pathlib import Path
from typing import IO


def acquire(lock_path: Path) -> IO[str] | None:
    """非阻塞独占获取锁。成功返回文件对象，已被占用返回 None。"""
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    f = open(lock_path, "w")
    try:
        if os.name == "nt":
            import msvcrt
            # msvcrt.locking 锁定的是 [当前指针, 当前指针+长度) 的字节范围，
            # 需要文件至少有 1 字节，且先 seek 到 0。
            f.write("\0")
            f.flush()
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def release(f: IO[str] | None) -> None:
    if f is None:
        return
    if f.closed:
        return
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_UN)
    except (OSError, ValueError):
        pass
    finally:
        try:
            f.close()
        except OSError:
            pass