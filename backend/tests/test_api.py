import os, re, pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient

H = {"X-Requested-With": "servmod"}

@pytest.fixture()
def c(tmp_path, monkeypatch):
    key = ec.generate_private_key(ec.SECP256R1())
    kp = tmp_path / "k.pem"
    kp.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    monkeypatch.setenv("LICENSE_KEY", str(kp)); monkeypatch.setenv("INSECURE_COOKIE", "1")
    from servmod_api import core, mail
    core.reset(str(tmp_path)); core.ADMIN_EMAILS = {"boss@x.com"}; mail.OUTBOX.clear()
    from servmod_api.app import app
    cl = TestClient(app, base_url="http://testserver"); cl.key = key
    return cl

def login(c, email):
    from servmod_api import mail
    assert c.post("/api/auth/request", json={"email": email}, headers=H).status_code == 200
    text = mail.OUTBOX[-1][2]
    return re.search(r"#t=(\S+)", text).group(1), re.search(r"code: (\d{6})", text).group(1)

def test_csrf_header_required(c):
    assert c.post("/api/auth/request", json={"email": "a@b.com"}).status_code == 403

def test_link_login_and_me(c):
    tok, _ = login(c, "a@b.com")
    assert c.get("/api/me").status_code == 401
    assert c.post("/api/auth/verify", json={"token": tok}, headers=H).status_code == 200
    assert c.get("/api/me").json()["email"] == "a@b.com"
    assert c.post("/api/auth/verify", json={"token": tok}, headers=H).status_code == 400  # single use

def test_code_login_and_bruteforce(c):
    _, code = login(c, "a@b.com")
    for _ in range(5):
        assert c.post("/api/auth/verify", json={"email": "a@b.com", "code": "000000" if code != "000000" else "111111"}, headers=H).status_code == 400
    assert c.post("/api/auth/verify", json={"email": "a@b.com", "code": code}, headers=H).status_code == 400  # locked out

def test_licence_flow(c):
    from servmod_api import licence
    tok, _ = login(c, "boss@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    assert c.post("/api/devices", json={"device_id": "ABCDEF123"}, headers=H).status_code == 402
    assert c.post("/api/admin/grant", json={"email": "boss@x.com"}, headers=H).status_code == 200
    r = c.post("/api/devices", json={"device_id": "abcdef123"}, headers=H).json()
    assert licence.verify_code(c.key.public_key(), r["code"])
    assert c.post("/api/devices", json={"device_id": "ABCDEF123"}, headers=H).json()["code"] == r["code"]
    assert c.post("/api/devices", json={"device_id": "OTHER-DEV1"}, headers=H).status_code == 409  # seat used
    lid = c.get("/api/me").json()["licences"][0]["id"]
    assert c.post("/api/devices/release", json={"id": lid}, headers=H).status_code == 200
    assert c.post("/api/devices", json={"device_id": "OTHER-DEV1"}, headers=H).status_code == 200
    assert c.post("/api/devices", json={"device_id": "bad id!"}, headers=H).status_code == 400

def test_admin_only(c):
    tok, _ = login(c, "a@b.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    assert c.get("/api/admin/overview").status_code == 403
    assert c.post("/api/admin/grant", json={"email": "a@b.com"}, headers=H).status_code == 403

def test_support_and_delete(c):
    from servmod_api import mail
    r = c.post("/api/support", json={"email": "a@b.com", "message": "hello there, help"}, headers=H)
    assert r.status_code == 200
    assert c.post("/api/support", json={"email": "a@b.com", "message": "short"}, headers=H).status_code == 400
    tok, _ = login(c, "a@b.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    assert c.delete("/api/me", headers=H).status_code == 200
    assert c.get("/api/me").status_code == 401

def test_hex_key_format_matches_vendor_script(tmp_path, monkeypatch):
    from servmod_api import licence
    d = 0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef
    kp = tmp_path / "license_private.key"; kp.write_text("%064x\n" % d)
    monkeypatch.setenv("LICENSE_KEY", str(kp))
    key = licence.load_key()
    code = licence.make_code(key, "DEV-123456", "ALL", 0, "a|b@x.com")
    assert licence.verify_code(key.public_key(), code)
    assert licence.unb64u(code.split(".")[1]) == b"DEV-123456|ALL|0|a b@x.com"

def test_latest_apk_redirect(c, tmp_path, monkeypatch):
    monkeypatch.setenv("FEED_DIR", str(tmp_path))
    import urllib.request
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: (_ for _ in ()).throw(OSError("offline")))
    assert c.get("/api/latest.apk", follow_redirects=False).status_code == 404
    (tmp_path / "version.json").write_text('{"apkUrl":"https://servmod.com/servmod/releases/ServMod-0.27.0.apk"}')
    r = c.get("/api/latest.apk", follow_redirects=False)
    assert r.status_code == 302 and r.headers["location"].endswith("ServMod-0.27.0.apk")
    (tmp_path / "version.json").write_text('{"apkUrl":"https://evil.example/x.apk"}')
    assert c.get("/api/latest.apk", follow_redirects=False).status_code == 404

def _stripe_event(secret, obj, typ="checkout.session.completed", t=None):
    import hmac, hashlib, json, time
    raw = json.dumps({"type": typ, "data": {"object": obj}}).encode()
    t = int(t or time.time())
    sig = hmac.new(secret.encode(), f"{t}.".encode() + raw, hashlib.sha256).hexdigest()
    return raw, {"Stripe-Signature": f"t={t},v1={sig}", "Content-Type": "application/json"}


def test_shop_closed_by_default(c):
    assert c.get("/api/shop/config").json()["open"] is False
    assert c.post("/api/shop/checkout", json={"product": "pro"}, headers=H).status_code == 503

def test_stripe_webhook_grants_and_issues_code(c, monkeypatch):
    from servmod_api import licence, mail
    monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test_x"); monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_x")
    obj = {"id": "cs_1", "payment_status": "paid", "amount_total": 4000, "currency": "gbp", "metadata": {"product": "pro"},
           "customer_details": {"email": "Buyer@x.com"}, "custom_fields": [{"key": "device_id", "text": {"value": "abcdef123"}}]}
    raw, h = _stripe_event("whsec_x", obj)
    assert c.post("/api/pay/stripe", content=raw, headers=h).json()["result"] == "new"   # no CSRF header needed, signature instead
    code = re.search(r"(WL1\.\S+)", mail.OUTBOX[-1][2]).group(1)
    assert licence.verify_code(c.key.public_key(), code) and licence.code_features(code) == "PRO"
    assert c.post("/api/pay/stripe", content=raw, headers=h).json()["result"] == "duplicate"   # replayed event
    # subscription later extends and re-issues the code for the same device
    obj2 = dict(obj, id="cs_2", amount_total=2000, metadata={"product": "sub"}, custom_fields=[])
    raw2, h2 = _stripe_event("whsec_x", obj2)
    assert c.post("/api/pay/stripe", content=raw2, headers=h2).json()["result"] == "new"
    tok, _ = login(c, "buyer@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    new = c.post("/api/devices", json={"device_id": "ABCDEF123"}, headers=H).json()["code"]
    assert licence.code_features(new).startswith("PRO,SUB:") and licence.verify_code(c.key.public_key(), new)

def test_stripe_webhook_rejects_bad_signature_and_old_events(c, monkeypatch):
    monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_x")
    obj = {"id": "cs_9", "payment_status": "paid", "metadata": {"product": "pro"}, "customer_details": {"email": "a@b.com"}}
    raw, h = _stripe_event("wrong", obj)
    assert c.post("/api/pay/stripe", content=raw, headers=h).status_code == 400
    raw, h = _stripe_event("whsec_x", obj, t=1000)
    assert c.post("/api/pay/stripe", content=raw, headers=h).status_code == 400
    raw, h = _stripe_event("whsec_x", dict(obj, payment_status="unpaid"))
    assert c.post("/api/pay/stripe", content=raw, headers=h).json()["ok"] is True
    assert c.get("/api/me").status_code == 401


def test_app_checkout_claim_flow(c, monkeypatch):
    import json, time, hmac, hashlib
    from servmod_api import shop
    monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test_x"); monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_x")
    sent = {}
    class R:
        def raise_for_status(self): pass
        def json(self): return {"url": "https://checkout.stripe.test/x"}
    def fake_post(url, data=None, **kw): sent.update(data); return R()
    monkeypatch.setattr(shop.httpx, "post", fake_post)
    assert c.post("/api/shop/checkout", json={"product": "pro", "device_id": "ABCD-1234-EF"}, headers=H).status_code == 400
    tok = "t" * 24
    r = c.post("/api/shop/checkout", json={"product": "pro", "device_id": "abcd-1234-ef", "claim": tok}, headers=H)
    assert r.status_code == 200 and sent["metadata[device_id]"] == "ABCD-1234-EF" and "custom_fields[0][key]" not in sent
    assert c.get("/api/shop/claim", params={"device": "ABCD-1234-EF", "token": tok}).json()["status"] == "pending"
    ev = {"type": "checkout.session.completed", "data": {"object": {"id": "cs_app1", "payment_status": "paid", "amount_total": 4000, "currency": "gbp",
          "customer_details": {"email": "buyer@example.com"}, "metadata": {"product": "pro", "device_id": sent["metadata[device_id]"], "claim": sent["metadata[claim]"]}}}}
    raw, h = _stripe_event("whsec_x", ev["data"]["object"])
    assert c.post("/api/pay/stripe", content=raw, headers=h).status_code == 200
    ok = c.get("/api/shop/claim", params={"device": "ABCD-1234-EF", "token": tok}).json()
    assert ok["status"] == "ready" and ok["code"].startswith("WL1.")
    assert c.get("/api/shop/claim", params={"device": "ABCD-1234-EF", "token": "x" * 24}).json()["status"] == "pending"


def test_app_claim_sub_returns_sub_code_and_errors_have_detail(c, monkeypatch):
    from servmod_api import licence, shop
    monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test_x"); monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_x")
    tok = "s" * 24
    obj = {"id": "cs_sub1", "payment_status": "paid", "amount_total": 2000, "currency": "gbp", "customer_details": {"email": "sub@x.com"},
           "metadata": {"product": "sub", "device_id": "SUBDEV-0001", "claim": shop._claim_hash(tok)}}
    raw, h = _stripe_event("whsec_x", obj)
    assert c.post("/api/pay/stripe", content=raw, headers=h).status_code == 200
    r = c.get("/api/shop/claim", params={"device": "SUBDEV-0001", "token": tok}).json()
    assert r["status"] == "ready" and licence.code_features(r["code"]).startswith("SUB:")
    bad = c.post("/api/shop/checkout", json={"product": "nope"}, headers=H)
    assert bad.status_code == 400 and "detail" in bad.json()


def test_paypal_flow_create_capture_claim(c, monkeypatch):
    from servmod_api import shop
    monkeypatch.setenv("PAYPAL_CLIENT_ID", "x" * 24); monkeypatch.setenv("PAYPAL_SECRET", "y" * 24); monkeypatch.setenv("PAYPAL_ENV", "sandbox")
    monkeypatch.delenv("STRIPE_SECRET_KEY", raising=False); monkeypatch.delenv("STRIPE_WEBHOOK_SECRET", raising=False)
    cfg = c.get("/api/shop/config").json()
    assert cfg["open"] and cfg["paypal"] and not cfg["stripe"]
    class R:
        def __init__(s, j, code=200): s._j, s.status_code, s.text = j, code, str(j)
        def raise_for_status(s): pass
        def json(s): return s._j
    calls = []
    def fake_post(url, **kw):
        calls.append(url)
        if url.endswith("/token"): return R({"access_token": "AT"})
        if url.endswith("/v2/checkout/orders"):
            assert kw["json"]["purchase_units"][0]["amount"] == {"currency_code": "GBP", "value": "40.00"}
            return R({"id": "PPORDER1", "links": [{"rel": "payer-action", "href": "https://paypal.test/approve"}]})
        if url.endswith("/capture"):
            return R({"status": "COMPLETED", "payer": {"email_address": "pp@x.com"}, "purchase_units": [{"payments": {"captures": [{"status": "COMPLETED", "amount": {"value": "40.00"}}]}}]})
        raise AssertionError(url)
    monkeypatch.setattr(shop.httpx, "post", fake_post)
    tok = "p" * 24
    assert c.post("/api/shop/checkout", json={"product": "pro", "provider": "stripe"}, headers=H).status_code == 503   # stripe off
    r = c.post("/api/shop/checkout", json={"product": "pro", "provider": "paypal", "device_id": "PPDEV-0001", "claim": tok}, headers=H)
    assert r.json()["url"] == "https://paypal.test/approve"
    assert c.get("/api/shop/claim", params={"device": "PPDEV-0001", "token": tok}).json()["status"] == "pending"
    rr = c.get("/api/pay/paypal/return", params={"token": "PPORDER1", "PayerID": "Z"}, follow_redirects=False)
    assert rr.status_code in (302, 307) and rr.headers["location"].endswith("/pricing.html#paid=app")
    ok = c.get("/api/shop/claim", params={"device": "PPDEV-0001", "token": tok}).json()
    assert ok["status"] == "ready" and ok["code"].startswith("WL1.")
    again = c.get("/api/pay/paypal/return", params={"token": "PPORDER1"}, follow_redirects=False)   # replay: pending row is gone
    assert again.headers["location"].endswith("/pricing.html")


def test_requests_form_and_admin_view(c):
    from servmod_api import core, mail
    r = c.post("/api/requests", json={"kind": "protocol", "device": "Siemens G120", "protocol": "USS", "connection": "RS-485", "details": "Need parameter backup", "email": "cust@example.com"}, headers={"X-Requested-With": "servmod"})
    assert r.status_code == 200
    # no e-mail is fine, a too short device name is not, honeypot is silently ignored
    assert c.post("/api/requests", json={"device": "ABB ACS580"}, headers={"X-Requested-With": "servmod"}).status_code == 200
    assert c.post("/api/requests", json={"device": "x"}, headers={"X-Requested-With": "servmod"}).status_code == 400
    assert c.post("/api/requests", json={"device": "ABB ACS580", "email": "nope"}, headers={"X-Requested-With": "servmod"}).status_code == 400
    assert c.post("/api/requests", json={"device": "Spam", "website": "x"}, headers={"X-Requested-With": "servmod"}).status_code == 200
    assert core.q("SELECT COUNT(*) c FROM requests").fetchone()["c"] == 2
    assert any("[ServMod request]" in m[1] and m[0] == "boss@x.com" for m in mail.OUTBOX)


def test_hit_counter_and_admin_stats(c):
    ua = {"User-Agent": "Mozilla/5.0 (Linux; Android 14)"}
    h = {**H, **ua}
    assert c.post("/api/hit", json={"p": "/pricing.html", "r": "https://google.com/x"}, headers=h).status_code == 200
    c.post("/api/hit", json={"p": "/download.html", "e": "download"}, headers=h)
    c.post("/api/hit", json={"p": "/", "e": "play"}, headers=h)
    c.post("/api/hit", json={"p": "/"}, headers={**H, "User-Agent": "Googlebot/2.1"})
    from servmod_api import app as A
    s = A.visit_stats()
    assert s["today"]["views"] == 1 and s["today"]["visitors"] == 1 and s["today"]["downloads"] == 1
    assert s["today"]["play"] == 1 and s["all"]["play"] == 1
    assert s["pages"][0]["path"] == "/pricing.html" and s["refs"][0]["ref"] == "google.com"

def _box_files(tmp_path, monkeypatch):
    d = tmp_path / "box"; (d / "firmware").mkdir(parents=True); (d / "schematics").mkdir()
    (d / "firmware" / "servmod_box_9.bin").write_bytes(b"\x01\x02\x03")
    (d / "firmware" / "secret.bin").write_bytes(b"x")  # not in manifest
    (d / "schematics" / "wiring.png").write_bytes(b"png")
    (d / "firmware.json").write_text('{"version":"9.9.9","boxes":{"b":{"title":"B","files":[{"file":"servmod_box_9.bin","sha256":"aa","bytes":3,"offset":"0x0"}]}}}')
    monkeypatch.setenv("BOX_DIR", str(d))

def test_box_firmware_pro_only(c, tmp_path, monkeypatch):
    _box_files(tmp_path, monkeypatch)
    assert c.get("/api/box/firmware").status_code == 401
    assert c.get("/api/box/firmware/servmod_box_9.bin").status_code == 401
    tok, _ = login(c, "free@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    assert c.get("/api/box/firmware").status_code == 403  # signed in but no Pro
    c.post("/api/auth/logout", headers=H)
    tok, _ = login(c, "boss@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    c.post("/api/admin/grant", json={"email": "free@x.com", "features": "SUB:20300101"}, headers=H)
    c.post("/api/admin/grant", json={"email": "pro@x.com", "features": "PRO"}, headers=H)
    c.post("/api/auth/logout", headers=H)
    tok, _ = login(c, "free@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    assert c.get("/api/box/firmware").status_code == 403  # Subscription alone is not Pro
    c.post("/api/auth/logout", headers=H)
    tok, _ = login(c, "pro@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    m = c.get("/api/box/firmware").json()
    assert m["version"] == "9.9.9" and m["boxes"]["b"]["files"][0]["url"] == "/api/box/firmware/servmod_box_9.bin"
    assert m["schematics"][0]["url"] == "/api/box/doc/wiring.png"
    r = c.get("/api/box/firmware/servmod_box_9.bin")
    assert r.status_code == 200 and r.content == b"\x01\x02\x03" and "attachment" in r.headers["content-disposition"]
    assert c.get("/api/box/firmware/secret.bin").status_code == 404   # only manifest files
    assert c.get("/api/box/firmware/..%2Fx.bin").status_code == 404
    assert c.get("/api/box/doc/wiring.png").content == b"png"

def test_box_firmware_with_licence_code_from_app(c, tmp_path, monkeypatch):
    _box_files(tmp_path, monkeypatch)
    tok, _ = login(c, "boss@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    c.post("/api/admin/grant", json={"email": "boss@x.com", "features": "PRO"}, headers=H)
    code = c.post("/api/devices", json={"device_id": "ABCDEF123"}, headers=H).json()["code"]
    c.post("/api/auth/logout", headers=H); c.cookies.clear()
    assert c.get("/api/box/firmware", headers={"X-Licence": code}).json()["version"] == "9.9.9"
    assert c.get("/api/box/firmware/servmod_box_9.bin", headers={"X-Licence": code}).status_code == 200
    assert c.get("/api/box/firmware", headers={"X-Licence": code[:-3] + "AAA"}).status_code == 401
    # releasing the device or revoking the entitlement ends access
    tok, _ = login(c, "boss@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    lid = c.get("/api/me").json()["licences"][0]["id"]
    c.post("/api/devices/release", json={"id": lid}, headers=H)
    c.post("/api/auth/logout", headers=H); c.cookies.clear()
    assert c.get("/api/box/firmware", headers={"X-Licence": code}).status_code == 401

def test_box_firmware_not_published(c, tmp_path, monkeypatch):
    monkeypatch.setenv("BOX_DIR", str(tmp_path / "none"))
    tok, _ = login(c, "boss@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    c.post("/api/admin/grant", json={"email": "boss@x.com", "features": "PRO"}, headers=H)
    assert c.get("/api/box/firmware").status_code == 404


def test_subscription_only_for_pro_owners(c, monkeypatch):
    from servmod_api import shop
    monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test_x"); monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_x")
    class R:
        def raise_for_status(self): pass
        def json(self): return {"url": "https://checkout.stripe.test/x"}
    monkeypatch.setattr(shop.httpx, "post", lambda url, data=None, **kw: R())
    tok = "u" * 24
    # nobody owns Pro: refused, with a readable message
    r = c.post("/api/shop/checkout", json={"product": "sub", "device_id": "NOPRO-0001", "claim": tok}, headers=H)
    assert r.status_code == 403 and "Pro" in r.json()["detail"]
    assert c.post("/api/shop/checkout", json={"product": "sub"}, headers=H).status_code == 403
    # Pro is bought for this device: now the Subscription may be added
    obj = {"id": "cs_pro9", "payment_status": "paid", "amount_total": 4000, "currency": "gbp", "customer_details": {"email": "own@x.com"},
           "metadata": {"product": "pro", "device_id": "OWNPRO-0001", "claim": shop._claim_hash(tok)}}
    raw, h = _stripe_event("whsec_x", obj)
    assert c.post("/api/pay/stripe", content=raw, headers=h).status_code == 200
    r = c.post("/api/shop/checkout", json={"product": "sub", "device_id": "OWNPRO-0001", "claim": tok}, headers=H)
    assert r.status_code == 200 and r.json()["url"]

def test_chat_off_by_default_and_on_with_fake_llm(c, monkeypatch):
    from servmod_api import chat
    monkeypatch.delenv("CHAT_URL", raising=False)
    assert c.get("/api/chat/status").json() == {"enabled": False}
    assert c.post("/api/chat", json={"messages": [{"role": "user", "content": "hi"}]}, headers=H).status_code == 404
    monkeypatch.setenv("CHAT_URL", "https://llm.example")
    assert c.get("/api/chat/status").json() == {"enabled": True}
    seen = {}
    class R:
        def raise_for_status(self): pass
        def json(self): return {"message": {"content": "Use the Hitachi module."}}
    class AC:
        def __init__(self, *a, **k): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *a): pass
        async def post(self, url, json=None, headers=None):
            seen["body"] = json; seen["h"] = headers; return R()
    monkeypatch.setattr(chat.httpx, "AsyncClient", AC)
    r = c.post("/api/chat", json={"messages": [{"role": "user", "content": "What does E01 mean on a Hitachi WJ200?"}]}, headers=H)
    assert r.status_code == 200 and r.json()["reply"] == "Use the Hitachi module."
    sysmsg = seen["body"]["messages"][0]["content"]
    assert "FACTS:" in sysmsg and "Over-current" in sysmsg           # fault data of the named code is added
    assert c.post("/api/chat", json={"messages": [{"role": "user", "content": "x"}]}).status_code == 403   # needs header
    seen.clear()
    w = c.post("/api/chat/warm", headers=H)
    assert w.status_code == 200 and w.json()["warm"] == "done" and seen["body"]["options"]["num_predict"] == 1
    assert c.post("/api/chat/warm", headers=H).json()["warm"] == "skipped"   # global cooldown
    assert c.post("/api/chat/warm").status_code == 403
    assert c.post("/api/chat", json={"messages": [{"role": "assistant", "content": "x"}]}, headers=H).status_code == 400
    class Bad(AC):
        async def post(self, *a, **k): raise OSError("down")
    monkeypatch.setattr(chat.httpx, "AsyncClient", Bad)
    r = c.post("/api/chat", json={"messages": [{"role": "user", "content": "hello"}]}, headers=H)
    assert r.json().get("offline") is True and "Support" in r.json()["reply"]


# ---------- Google Play redeem (fake Google, nothing leaves the machine)
class FakeGoogle:
    def __init__(self): self.acked = []; self.prod = {"purchaseState": 0, "acknowledgementState": 0, "purchaseType": 0}; self.sub = None; self.fail_ack = False; self.voided_list = []
    def get_product(self, sku, token):
        from servmod_api import playbilling as pb
        if sku != "servmod_pro" or token.startswith("BADBADBADBADBADBADBAD"): raise pb.GoogleError(404)
        return dict(self.prod)
    def ack_product(self, sku, token):
        from servmod_api import playbilling as pb
        if self.fail_ack: raise pb.GoogleError(500)
        self.acked.append(token)
    def get_sub(self, token):
        return self.sub
    def ack_sub(self, sku, token): self.acked.append(token)
    def voided(self, start): return self.voided_list

def _play(c, monkeypatch):
    from servmod_api import playbilling as pb
    g = FakeGoogle(); monkeypatch.setattr(pb, "google", lambda: g); return g, pb

def _redeem(c, dev="AAAA-BBBB-CCCC-DDDD", product="pro", token="T" * 40, pkg="com.servmod.app"):
    return c.post("/api/shop/play/redeem", json={"device_id": dev, "product": product, "purchase_token": token, "package": pkg}, headers=H)

def test_play_dry_run_without_key(c):
    assert _redeem(c).status_code == 503

def test_play_pro_ack_before_code_and_limit(c, monkeypatch):
    g, pb = _play(c, monkeypatch)
    from servmod_api import licence
    g.fail_ack = True
    assert _redeem(c).status_code == 503 and g.acked == []  # no code when acknowledge fails
    g.fail_ack = False
    r = _redeem(c); assert r.status_code == 200 and r.json()["status"] == "ready"
    code = r.json()["code"]; assert licence.code_features(code) == "PRO" and g.acked == ["T" * 40]
    assert _redeem(c).json()["code"] == code  # idempotent for the same device
    assert _redeem(c, dev="AAAA-BBBB-CCCC-0002").status_code == 200
    assert _redeem(c, dev="AAAA-BBBB-CCCC-0003").status_code == 200
    r4 = _redeem(c, dev="AAAA-BBBB-CCCC-0004"); assert r4.status_code == 409 and "support" in r4.json()["detail"]

def test_play_rejects_wrong_package_token_and_state(c, monkeypatch):
    g, pb = _play(c, monkeypatch)
    assert _redeem(c, pkg="com.evil.app").status_code == 400
    assert _redeem(c, token="short").status_code == 400
    assert _redeem(c, token="BADBADBADBADBADBADBAD" + "x" * 5).status_code == 400
    g.prod["purchaseState"] = 2; assert _redeem(c).json() == {"status": "pending"}
    g.prod["purchaseState"] = 1; assert _redeem(c).status_code == 400

def test_play_subscription_period_chain_and_voided(c, monkeypatch):
    import time, datetime
    from servmod_api import licence, core
    g, pb = _play(c, monkeypatch)
    exp = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=365)).isoformat()
    g.sub = {"subscriptionState": "SUBSCRIPTION_STATE_ACTIVE", "acknowledgementState": "ACKNOWLEDGEMENT_STATE_PENDING",
             "lineItems": [{"productId": "servmod_sub", "expiryTime": exp}]}
    r = _redeem(c, product="sub", token="S" * 40); assert r.status_code == 200
    f = licence.code_features(r.json()["code"]); assert f.startswith("SUB:") and len(f) == 12
    g.sub["subscriptionState"] = "SUBSCRIPTION_STATE_ON_HOLD"
    assert _redeem(c, product="sub", token="S" * 40).status_code == 400
    g.sub["subscriptionState"] = "SUBSCRIPTION_STATE_ACTIVE"; g.sub["linkedPurchaseToken"] = "S" * 40  # resubscribe = same chain, same 3 seats
    assert _redeem(c, product="sub", token="N" * 40, dev="AAAA-BBBB-CCCC-0002").status_code == 200
    assert len(core.q("SELECT 1 FROM entitlements WHERE source='play'").fetchall()) == 1
    g.sub["lineItems"][0]["productId"] = "servmod_other"
    assert _redeem(c, product="sub", token="M" * 40).status_code == 400  # wrong product from Google
    g.voided_list = [{"purchaseToken": "S" * 40}]
    assert pb.run_voided_check(g) == 1
    assert _redeem(c, product="sub", token="S" * 40).status_code == 400
    assert core.q("SELECT revoked FROM entitlements WHERE source='play'").fetchone()[0] == 1


def test_admin_licence_folders_search_and_purge(c):
    from servmod_api import core
    tok, _ = login(c, "boss@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    now = core.now()
    def ent(email, source, feats="PRO", revoked=0, seats=1):
        u = core._user_for(email)
        core.q("INSERT INTO entitlements(user_id,product,features,seats,source,created,revoked) VALUES(?,?,?,?,?,?,?)", (u["id"], "servmod", feats, seats, source, now, revoked))
        return core.q("SELECT MAX(id) m FROM entitlements").fetchone()["m"]
    e_shop = ent("buyer@x.com", "shop"); e_play = ent("play-7d8b1aa781ca889ea6204dc3@play.invalid", "play", seats=3)
    e_adm = ent("friend@x.com", "admin:boss@x.com"); e_rev = ent("sb-1@personal.example.com", "shop", revoked=1)
    core.q("INSERT INTO licences(entitlement_id,device_id,label,code,created) VALUES(?,?,?,?,?)", (e_shop, "DEV-ABC123", "Phone A", "WL1.x.y", now))
    core.q("INSERT INTO play_purchases(token_hash,chain,product,created,voided) VALUES(?,?,?,?,0)", ("feedbeef" * 8, "7d8b1aa781ca889ea6204dc3" + "0" * 40, "pro", now))
    core._user_for("nobody@x.com")
    r = c.get("/api/admin/licences").json()
    assert r["counts"]["shop"] == 1 and r["counts"]["play"] == 1 and r["counts"]["admin"] == 1 and r["counts"]["revoked"] == 1 and r["counts"]["all"] == 4
    assert r["counts"]["accounts"] >= 1 and len(r["items"]) == 4
    assert [i["email"] for i in c.get("/api/admin/licences?group=play").json()["items"]] == ["play-7d8b1aa781ca889ea6204dc3@play.invalid"]
    rv = c.get("/api/admin/licences?group=revoked").json()["items"]
    assert len(rv) == 1 and rv[0]["test"] is True
    # search: e-mail, device id, play id, purchase hash prefix, licence number; a wildcard is not a wildcard
    assert [i["email"] for i in c.get("/api/admin/licences?q=BUYER").json()["items"]] == ["buyer@x.com"]
    assert [i["email"] for i in c.get("/api/admin/licences?q=dev-abc").json()["items"]] == ["buyer@x.com"]
    assert len(c.get("/api/admin/licences?q=7d8b1aa7").json()["items"]) == 1
    assert len(c.get("/api/admin/licences?q=feedbeef").json()["items"]) == 1
    assert [i["id"] for i in c.get(f"/api/admin/licences?q=%23{e_adm}").json()["items"]] == [e_adm]
    assert c.get("/api/admin/licences?q=b%25r").json()["items"] == []  # would match "buyer" if % were a wildcard
    assert c.get("/api/admin/licences?group=accounts&q=nobody").json()["items"][0]["email"] == "nobody@x.com"
    assert len(c.get("/api/admin/licences?limit=2").json()["items"]) == 2 and c.get("/api/admin/licences?limit=2").json()["more"] is True
    # purge: only revoked licences and licence-less accounts
    assert c.post("/api/admin/purge", json={"id": e_shop}, headers=H).status_code == 409
    assert c.post("/api/admin/purge", json={"id": e_rev}, headers=H).status_code == 200
    assert core.q("SELECT 1 FROM users WHERE email='sb-1@personal.example.com'").fetchone() is None
    nid = core.q("SELECT id FROM users WHERE email='nobody@x.com'").fetchone()["id"]
    assert c.post("/api/admin/purge", json={"user_id": nid}, headers=H).status_code == 200
    bid = core.q("SELECT id FROM users WHERE email='buyer@x.com'").fetchone()["id"]
    assert c.post("/api/admin/purge", json={"user_id": bid}, headers=H).status_code == 409
    me = core.q("SELECT id FROM users WHERE email='boss@x.com'").fetchone()["id"]
    assert c.post("/api/admin/purge", json={"user_id": me}, headers=H).status_code == 409
    # not for normal users
    c.cookies.clear(); tok, _ = login(c, "a@b.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    assert c.get("/api/admin/licences").status_code == 403 and c.post("/api/admin/purge", json={"id": e_shop}, headers=H).status_code == 403

def test_app033_reply_to_device_mail_and_failed_receipt_alert(c, monkeypatch):
    import re
    from servmod_api import mail, shop
    # 1: every mail gets a Reply-To (support@ by default)
    seen = {}
    monkeypatch.setenv("MAIL_MODE", "resend"); monkeypatch.setenv("RESEND_API_KEY", "k")
    class R:
        def raise_for_status(self): pass
    monkeypatch.setattr(mail.httpx, "post", lambda url, json=None, **kw: (seen.update(json), R())[1])
    assert mail.send("a@b.com", "s", "t") and seen["reply_to"] == "support@servmod.com"
    monkeypatch.setenv("MAIL_MODE", "log")
    # 2: adding a Device ID on the account page e-mails the code too
    tok, _ = login(c, "own@x.com")
    assert c.post("/api/auth/verify", json={"token": tok}, headers=H).status_code == 200
    from servmod_api import core
    core.q("INSERT INTO entitlements(user_id,product,features,seats,source,created) VALUES((SELECT id FROM users WHERE email='own@x.com'),'servmod','PRO',1,'admin:t',?)", (core.now(),))
    mail.OUTBOX.clear()
    r = c.post("/api/devices", json={"device_id": "MAILDEV-0001"}, headers=H)
    code = r.json()["code"]
    assert mail.OUTBOX and mail.OUTBOX[-1][0] == "own@x.com" and code in mail.OUTBOX[-1][2]
    # 4: a failed receipt mail alerts the admin
    sent = []
    def fake(to, subject, text, reply_to=None):
        sent.append((to, subject)); return to != "buyer@x.com"
    monkeypatch.setattr(shop.mail, "send", fake)
    shop._receipt("buyer@x.com", "pro", 4000, "PRO", "", "")
    assert any(t == "boss@x.com" and "NOT delivered" in s for t, s in sent)

def test_app033_renewal_reissues_codes_for_all_phones(c, monkeypatch):
    from servmod_api import mail, licence
    monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test_x"); monkeypatch.setenv("STRIPE_WEBHOOK_SECRET", "whsec_x")
    def pay(i, prod, dev=None):
        obj = {"id": i, "payment_status": "paid", "amount_total": 2000, "currency": "gbp", "metadata": {"product": prod},
               "customer_details": {"email": "multi@x.com"}, "custom_fields": [{"key": "device_id", "text": {"value": dev}}] if dev else []}
        raw, h = _stripe_event("whsec_x", obj); return c.post("/api/pay/stripe", content=raw, headers=h).json()["result"]
    assert pay("cs_m1", "pro", "PHONEA-0001") == "new"
    from servmod_api import core, issuing
    u = core._user_for("multi@x.com")
    core.q("UPDATE entitlements SET seats=3 WHERE user_id=?", (u["id"],))
    issuing.issue(u, "PHONEB-0002")
    mail.OUTBOX.clear()
    assert pay("cs_m2", "sub") == "new"   # renewal without a Device ID
    txt = mail.OUTBOX[-1][2]
    codes = re.findall(r"(WL1\.\S+)", txt)
    assert len(codes) == 2 and all(licence.code_features(x).startswith("PRO,SUB:") for x in codes)
    assert "PHONEA-0001" in txt and "PHONEB-0002" in txt

def test_admin_give_licence_plans_and_notify(c):
    from servmod_api import mail, licence
    tok, _ = login(c, "boss@x.com"); assert c.post("/api/auth/verify", json={"token": tok}, headers=H).status_code == 200
    r = c.post("/api/admin/grant", json={"email": "Gift@x.com", "plan": "pro_sub", "years": 2, "seats": 2, "notify": True}, headers=H).json()
    assert r["features"].startswith("PRO,SUB:") and r["mailed"] is True
    assert mail.OUTBOX[-1][0] == "gift@x.com" and "Device ID" in mail.OUTBOX[-1][2]
    assert c.post("/api/admin/grant", json={"email": "g2@x.com", "plan": "pro"}, headers=H).json() == {"ok": True, "features": "PRO", "mailed": False}
    assert c.post("/api/admin/grant", json={"email": "g3@x.com", "plan": "all"}, headers=H).json()["features"] == "ALL"
    assert c.post("/api/admin/grant", json={"email": "g4@x.com", "plan": "bogus"}, headers=H).status_code == 400

def test_lineorder_service_licence(c, tmp_path, monkeypatch):
    import base64, hashlib
    from cryptography.hazmat.primitives import hashes
    lk = ec.generate_private_key(ec.SECP256R1()); kp = tmp_path / "lo.pem"
    kp.write_bytes(lk.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    monkeypatch.setenv("LO_LICENSE_KEY", str(kp))
    assert c.get("/api/admin/lo/list").status_code == 401
    tok, _ = login(c, "boss@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    r = c.post("/api/admin/lo/issue", json={"name": "J. Smith", "device": "abcd-efgh-ijkl-mnop", "systems": "1234-5678-9012", "months": 12}, headers=H)
    assert r.status_code == 400 and "system code" in r.json()["detail"]  # bad Luhn digit
    good = "123456789015"  # Luhn ok
    r = c.post("/api/admin/lo/issue", json={"name": "J|Smith", "device": "abcd-efgh-ijkl-mnop", "systems": good, "months": 12}, headers=H)
    assert r.status_code == 200, r.text
    tag, p, s = r.json()["code"].split(".")
    un = lambda x: base64.urlsafe_b64decode(x + "=" * (-len(x) % 4))
    lk.public_key().verify(un(s), un(p), ec.ECDSA(hashes.SHA256()))
    dev, feats, exp, name = un(p).decode().split("|")
    assert tag == "LO1" and dev == "ABCDEFGHIJKLMNOP" and name == "J Smith" and int(exp) > 20260000
    assert feats == "SVC,SYS:" + hashlib.sha256(b"LineOrder/lic/" + good.encode()).digest()[:4].hex().upper()
    lst = c.get("/api/admin/lo/list").json()
    assert lst["pub"].startswith("-----BEGIN PUBLIC KEY") and good not in str(lst) and lst["items"][0]["scope_note"] == "...9015"


def test_admin_activate_and_pickup(c):
    dev = "ABCD-1234-EF56-7890"
    assert c.post("/api/activation/check", json={"device_id": dev}, headers=H).json() == {"status": "none"}
    tok, _ = login(c, "boss@x.com"); c.post("/api/auth/verify", json={"token": tok}, headers=H)
    r = c.post("/api/admin/activate", json={"device_id": "bad"}, headers=H); assert r.status_code == 400
    assert c.post("/api/admin/activate", json={"device_id": dev.lower(), "name": "Antony"}, headers=H).json()["features"] == "ALL"
    a = c.post("/api/activation/check", json={"device_id": dev}, headers=H).json()
    assert a["status"] == "ready" and a["code"].startswith("WL1.")
    from servmod_api import licence
    assert licence.verify_code(c.key.public_key(), a["code"]) and licence.code_features(a["code"]) == "ALL"
    assert c.post("/api/activation/check", json={"device_id": dev}, headers=H).json() == a  # idempotent
    items = c.get("/api/admin/licences?group=admin", headers=H).json()["items"]
    assert items[0]["devices"][0]["device_id"] == dev
    c.post("/api/admin/revoke", json={"id": items[0]["id"]}, headers=H)
    assert c.post("/api/activation/check", json={"device_id": dev}, headers=H).json() == {"status": "none"}
    assert c.post("/api/activation/check", json={"device_id": dev}).status_code == 403
