import fcntl
import time
from .render import render
from .security import artifact_path

def worker(store, once=False):
    with open(store.root/"worker.lock","a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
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
