import sys
import time
from .render import render
from .security import artifact_path

def _lock_exclusive(handle):
    # Non-blocking exclusive lock; raises OSError if another worker holds it.
    if sys.platform == "win32":
        import msvcrt
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)

def worker(store, once=False):
    with open(store.root/"worker.lock","a") as lock:
        _lock_exclusive(lock)
        store.recover()
        while True:
            for jid in store.pending():
                store.change(jid,"queued","rendering")
                try:
                    job=store.get(jid)
                    report=render(job["spec"],artifact_path(store.root/"artifacts",jid).parent)
                    store.change(jid,"rendering","ready_for_review",report=report)
                except Exception as exc:
                    store.change(jid,"rendering","failed",error=str(exc)[:2000])
            if once:
                break
            time.sleep(2)
