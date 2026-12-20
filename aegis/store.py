"""Transactional simulation ledger. No private keys, signing, custody or network transfers."""
import hashlib,json,sqlite3
from dataclasses import asdict
from datetime import datetime,timezone
from pathlib import Path
from .risk import Withdrawal,assess
SCHEMA="""
CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL,
 decision TEXT NOT NULL,assessment TEXT NOT NULL,state TEXT NOT NULL,revision INTEGER NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS reviews(id TEXT NOT NULL,actor TEXT NOT NULL,note TEXT NOT NULL,PRIMARY KEY(id,actor));
CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY AUTOINCREMENT,at TEXT NOT NULL,actor TEXT NOT NULL,
 action TEXT NOT NULL,id TEXT NOT NULL,detail TEXT NOT NULL);
"""
def now():return datetime.now(timezone.utc).isoformat()
def connect(path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=10)
    db.row_factory=sqlite3.Row
    db.executescript(SCHEMA)
    return db
def audit(db,actor,action,id,detail):
    db.execute("INSERT INTO audit(at,actor,action,id,detail) VALUES(?,?,?,?,?)",(now(),actor,action,id,json.dumps(detail,sort_keys=True)))
def detail(db,id):
    row=db.execute("SELECT * FROM requests WHERE id=?",(id,)).fetchone()
    if not row:raise LookupError("Withdrawal not found")
    x=dict(row)
    x["payload"]=json.loads(x["payload"]);x["assessment"]=json.loads(x["assessment"])
    x["reviews"]=[dict(r) for r in db.execute("SELECT actor,note FROM reviews WHERE id=? ORDER BY actor",(id,))]
    return x
def submit(path,raw,actor):
    w=Withdrawal.parse(raw);p=json.dumps(asdict(w),sort_keys=True,separators=(",",":"));digest=hashlib.sha256(p.encode()).hexdigest()
    result=assess(w);db=connect(path)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            existing=db.execute("SELECT digest FROM requests WHERE id=?",(w.request_id,)).fetchone()
            if existing:
                if existing[0]!=digest:raise ValueError("Conflicting immutable request ID")
                return detail(db,w.request_id)
            state={"blocked":"blocked","held":"held","eligible":"eligible"}[result["decision"]]
            db.execute("INSERT INTO requests VALUES(?,?,?,?,?,?,?,?)",(w.request_id,p,digest,result["decision"],json.dumps(result),state,0,now()))
            audit(db,actor,"screened",w.request_id,result)
            return detail(db,w.request_id)
    finally:db.close()
def act(path,id,actor,role,action,note,revision):
    if not isinstance(note,str) or not 5<=len(note.strip())<=500:raise ValueError("Provide a meaningful review note")
    if type(revision) is not int:raise ValueError("A current revision is required")
    db=connect(path)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE");r=detail(db,id);state=r["state"]
            if revision!=r["revision"]:raise ValueError("Stale revision; refresh the withdrawal")
            if action=="deny" and role=="reviewer" and state in ("held","eligible","blocked"):
                new="denied"
            elif action=="approve" and role=="reviewer" and state=="held":
                if r["payload"]["risk_intel"]=="unknown":raise ValueError("Intelligence unavailable; deny or submit a new verified request")
                if any(x["actor"]==actor for x in r["reviews"]):raise ValueError("Independent second reviewer required")
                db.execute("INSERT INTO reviews VALUES(?,?,?)",(id,actor,note.strip()))
                new="eligible" if len(r["reviews"])==1 else "held"
            elif action=="simulate_release" and role=="operator" and state=="eligible":
                new="simulated_released"
            else:raise PermissionError("Action not permitted for this role or state")
            db.execute("UPDATE requests SET state=?,revision=revision+1 WHERE id=?",(new,id))
            audit(db,actor,action,id,{"from":state,"to":new,"note":note.strip()})
            return detail(db,id)
    finally:db.close()
def snapshot(path):
    db=connect(path)
    try:
        rows=[detail(db,r[0]) for r in db.execute("SELECT id FROM requests ORDER BY created_at DESC LIMIT 200")]
        counts={r[0]:r[1] for r in db.execute("SELECT state,count(*) FROM requests GROUP BY state")}
        return {"counts":counts,"requests":rows}
    finally:db.close()
def history(path):
    db=connect(path)
    try:return [dict(r) for r in db.execute("SELECT * FROM audit ORDER BY seq DESC LIMIT 200")]
    finally:db.close()
