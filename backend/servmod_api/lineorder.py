"""Line Order System: service technician licences (admin only). Same format as ServMod codes, own key and tag:
LO1.<b64url(payload)>.<b64url(DER ecdsa-sha256 sig)>, payload DEVICE|FEATURES|EXP|NAME.
DEVICE  = 16 base32 chars of SHA-256(public key of the technician's phone, SPKI DER) - the phone signs each login with it.
FEATURES = SVC plus ALL (every plant) or SYS:<8 hex> per plant (SHA-256("LineOrder/lic/" + 12-digit system code), first 4 bytes).
EXP     = last valid day YYYYMMDD (UTC), 0 = no end.
Boxes, terminals and masters hold only the public key (lic_pub)."""
import datetime, hashlib, os, re
from fastapi import APIRouter, Request, HTTPException
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from . import core, licence

router = APIRouter()
KEY_PATH = lambda: os.environ.get("LO_LICENSE_KEY", "/etc/servmod/lineorder_licence.key")
DEV_RE = re.compile(r"^[A-Z2-7]{16}$")
core.SCHEMA += "CREATE TABLE IF NOT EXISTS lo_licences(id INTEGER PRIMARY KEY, name TEXT NOT NULL, device TEXT NOT NULL, scope TEXT NOT NULL, scope_note TEXT, exp INTEGER NOT NULL, note TEXT, code TEXT NOT NULL, created INTEGER NOT NULL, by TEXT NOT NULL, revoked INTEGER NOT NULL DEFAULT 0);\n"

def digits(s): return "".join(c for c in str(s) if c.isdigit())

def sys_valid(code):
    d = digits(code)
    if len(d) != 12: return False
    s = 0
    for i in range(12):
        v = int(d[11 - i])
        if i % 2: v = v * 2 - 9 if v * 2 > 9 else v * 2
        s += v
    return s % 10 == 0

def sys_tag(code): return "SYS:" + hashlib.sha256(("LineOrder/lic/" + digits(code)).encode()).digest()[:4].hex().upper()

def load_key():
    with open(KEY_PATH(), "rb") as f: raw = f.read().strip()
    if len(raw) == 64 and all(c in b"0123456789abcdefABCDEF" for c in raw):
        return ec.derive_private_key(int(raw, 16), ec.SECP256R1())
    return serialization.load_pem_private_key(raw, None)

def make_code(key, device, features, exp, name):
    payload = "|".join([device, features, str(exp), name]).encode()
    return "LO1." + licence.b64u(payload) + "." + licence.b64u(key.sign(payload, ec.ECDSA(hashes.SHA256())))

def _admin(req):
    from .app import admin
    return admin(req)

@router.get("/api/admin/lo/list")
def lo_list(req: Request):
    _admin(req)
    try: pub = load_key().public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode()
    except Exception: pub = ""
    rows = core.q("SELECT id,name,device,scope,scope_note,exp,note,code,created,by,revoked FROM lo_licences ORDER BY id DESC LIMIT 200").fetchall()
    return {"pub": pub, "items": [dict(r) for r in rows]}

@router.post("/api/admin/lo/issue")
async def lo_issue(req: Request):
    from .app import body
    a = _admin(req); d = await body(req)
    dev = re.sub(r"[\s-]", "", str(d.get("device") or "")).upper()
    if not DEV_RE.match(dev): raise HTTPException(400, "Device ID must be 16 letters/digits from the service app (XXXX-XXXX-XXXX-XXXX)")
    name = re.sub(r"[|\r\n]", " ", str(d.get("name") or "")).strip()[:40]
    if not name: raise HTTPException(400, "enter the technician's name")
    if d.get("all"):
        feats, note = "SVC,ALL", "all plants"
    else:
        codes = [c for c in re.split(r"[,;\s]+", str(d.get("systems") or "")) if c]
        codes = [digits(c) for c in codes]
        if not codes: raise HTTPException(400, "enter at least one system code, or tick All plants")
        bad = [c for c in codes if not sys_valid(c)]
        if bad: raise HTTPException(400, "not a valid 12-digit system code: " + ", ".join(bad))
        codes = list(dict.fromkeys(codes))[:8]
        feats = "SVC," + ",".join(sys_tag(c) for c in codes)
        note = ", ".join("..." + c[8:] for c in codes)  # full plant codes are not stored here
    months = int(d.get("months", 12) or 0)
    if months not in (0, 1, 3, 6, 12, 24): raise HTTPException(400, "bad period")
    exp = 0 if months == 0 else int((datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=round(months * 30.44))).strftime("%Y%m%d"))
    try: key = load_key()
    except Exception: raise HTTPException(503, "Line Order signing key is not installed on the server yet")
    code = make_code(key, dev, feats, exp, name)
    note2 = str(d.get("note") or "")[:120]
    core.q("INSERT INTO lo_licences(name,device,scope,scope_note,exp,note,code,created,by) VALUES(?,?,?,?,?,?,?,?,?)",
           (name, dev, feats, note, exp, note2, code, core.now(), a["email"]))
    core.audit(a["email"], "lo-licence", f"{name}:{dev}:{feats}:{exp}")
    return {"code": code, "features": feats, "exp": exp}

@router.post("/api/admin/lo/revoke")
async def lo_revoke(req: Request):
    from .app import body
    a = _admin(req); d = await body(req)
    # shortcut: only marks it in the list; devices check offline, so a code works until it expires. Add a revoked list sent with updates if needed.
    core.q("UPDATE lo_licences SET revoked=1 WHERE id=?", (d.get("id"),))
    core.audit(a["email"], "lo-revoke", str(d.get("id")))
    return {"ok": True}
