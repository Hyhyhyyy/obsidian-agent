"""Exclusive process lock for a dedicated sidecar file on Windows and POSIX."""
import os
from contextlib import contextmanager

if os.name == 'nt':
    import msvcrt
else:
    import fcntl


@contextmanager
def exclusive_file_lock(file):
    if os.name == 'nt':
        file.seek(0, os.SEEK_END)
        if file.tell() == 0:
            file.write('0')
            file.flush()
        file.seek(0)
        # LK_LOCK retries for up to ten seconds, then fails before mutation.
        msvcrt.locking(file.fileno(), msvcrt.LK_LOCK, 1)
    else:
        fcntl.flock(file.fileno(), fcntl.LOCK_EX)
    try:
        yield
    finally:
        if os.name == 'nt':
            file.seek(0)
            msvcrt.locking(file.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            fcntl.flock(file.fileno(), fcntl.LOCK_UN)
