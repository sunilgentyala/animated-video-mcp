import json
import sqlite3
import time
import uuid
from contextlib import contextmanager
from pathlib import Path
from .core import canonical, fingerprint, identifier

class Store:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.path = self.root / "jobs.sqlite"
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("""CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY, key TEXT UNIQUE NOT NULL,
                hash TEXT NOT NULL, spec TEXT NOT NULL, state TEXT NOT NULL,
                report TEXT, error TEXT, created REAL NOT NULL)""")
    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()
    def get(self, jid):
        identifier(jid)
        with self.connect() as db:
            row = db.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()
        if row is None:
            raise ValueError("Job not found")
        result = dict(row)
        result["spec"] = json.loads(result["spec"])
        result["report"] = json.loads(result["report"]) if result["report"] else None
        return result
    @contextmanager
    def unused(self):
        yield
    def create(self, spec, key):
        identifier(key)
        body, digest = canonical(spec), fingerprint(spec)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            old = db.execute("SELECT id,hash FROM jobs WHERE key=?", (key,)).fetchone()
            if old:
                if old["hash"] != digest:
                    raise ValueError("Idempotency key conflicts with a different request")
                jid = old["id"]
            else:
                if db.execute("SELECT count(*) FROM jobs").fetchone()[0] >= 1000:
                    raise ValueError("Job-record limit reached")
                jid = str(uuid.uuid4())
                db.execute("INSERT INTO jobs VALUES (?,?,?,?,?,?,?,?)",
                    (jid, key, digest, body, "awaiting_approval", None, None, time.time()))
        return self.get(jid)
    def change(self, jid, expected, target, report=None, error=None):
        identifier(jid)
        allowed = {("awaiting_approval","queued"),("awaiting_approval","cancelled"),
            ("queued","rendering"),("queued","cancelled"),("rendering","ready_for_review"),
            ("rendering","failed"),("ready_for_review","completed"),
            ("ready_for_review","rejected")}
        if (expected,target) not in allowed:
            raise ValueError("Illegal state transition")
        with self.connect() as db:
            changed = db.execute("UPDATE jobs SET state=?,report=COALESCE(?,report),error=? WHERE id=? AND state=?",
                (target,json.dumps(report) if report is not None else None,error,jid,expected)).rowcount
            if changed != 1:
                raise ValueError("Job state conflict")
    def approve(self, jid, expected_hash):
        if self.get(jid)["hash"] != expected_hash:
            raise ValueError("Approval does not match the storyboard hash")
        self.change(jid,"awaiting_approval","queued")
    def pending(self):
        with self.connect() as db:
            rows = db.execute("SELECT id FROM jobs WHERE state='queued' ORDER BY created").fetchall()
        return [r["id"] for r in rows]
    def recover(self):
        # Must hold the exclusive worker lock before calling.
        with self.connect() as db:
            db.execute("UPDATE jobs SET state='failed',error='Worker interrupted; inspect partial files before resubmission' WHERE state='rendering'")
