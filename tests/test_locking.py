# tests/test_locking.py
from remote_runner import locking


def test_acquire_and_release(tmp_path):
    p = tmp_path / "lock"
    f = locking.acquire(p)
    assert f is not None
    locking.release(f)
    f2 = locking.acquire(p)
    assert f2 is not None
    locking.release(f2)


def test_second_acquire_fails(tmp_path):
    p = tmp_path / "lock"
    f = locking.acquire(p)
    try:
        assert locking.acquire(p) is None
    finally:
        locking.release(f)


def test_acquire_creates_parent_dir(tmp_path):
    p = tmp_path / "nested" / "dir" / "lock"
    f = locking.acquire(p)
    try:
        assert f is not None
        assert p.exists()
    finally:
        locking.release(f)


def test_release_none_is_noop():
    locking.release(None)


def test_release_twice_is_safe(tmp_path):
    p = tmp_path / "lock"
    f = locking.acquire(p)
    locking.release(f)
    # 再次 release 同一个已关闭对象不应抛异常
    locking.release(f)