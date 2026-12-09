import multiprocessing
import time
from pathlib import Path
from shared.file_lock import exclusive_file_lock


def increment_counter(directory):
    root = Path(directory)
    for _ in range(5):
        with (root / 'counter.lock').open('a+', encoding='utf-8') as lock:
            with exclusive_file_lock(lock):
                value = int((root / 'counter').read_text())
                time.sleep(0.01)
                (root / 'counter').write_text(str(value + 1))


def test_process_writes_are_serialized(tmp_path):
    (tmp_path / 'counter').write_text('0')
    context = multiprocessing.get_context('spawn')
    processes = [context.Process(target=increment_counter, args=(str(tmp_path),)) for _ in range(3)]
    try:
        for process in processes:
            process.start()
        for process in processes:
            process.join(timeout=20)
            assert process.exitcode == 0
        assert (tmp_path / 'counter').read_text() == '15'
    finally:
        for process in processes:
            if process.is_alive():
                process.terminate()
                process.join()
