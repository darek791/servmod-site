#!/usr/bin/env python3
"""Translate the ServMod website with the local Ollama model (runs on the owner's PC, stdlib only).

What it does
  1. Reads the ENGLISH pages (from https://servmod.com via sitemap.xml, or from a folder with the built site).
  2. Cuts every page into text segments (paragraphs, list items, cells, buttons, titles, alt/title texts).
     Inline tags (<b>, <a>, <code> ...) stay inside the segment as numbered placeholders [1]..[/1].
  3. Sends the segments that are not in the cache yet to Ollama (default qwen2.5:14b), in small batches.
  4. Saves the cache  i18n/<lang>.json   (this small file is what goes into the repo; the server needs no LLM).
  5. Writes a PREVIEW of every translated page to  i18n_out/<lang>/...  so you can open it in a browser.

Never translated: legal pages (privacy, terms, refunds, licence, app-privacy, delete-data), account, 404, the
What's new page (filled by JavaScript). Fault-code / parameter pages only with --scope all.
Brand and model names, parameter codes, terminals, units, numbers, URLs and e-mail addresses stay as they are.
A segment whose translation fails the checks (lost placeholder, Chinese characters, empty, too long) is retried once
alone and then left in English - it is never stored as a bad translation.

Examples
  python translate_site.py --lang pl --limit 40            (quick test: 40 segments, Polish)
  python translate_site.py --lang pl,de,es,pt,fr,it        (everything, default scope)
  python translate_site.py --lang pl --retranslate         (ignore the cache)
  python translate_site.py --lang pl --src C:\\path\\site    (read the built site from a folder)
  python translate_site.py --lang pl --serve               (translate, then browse the result at http://127.0.0.1:8088/pl/)
Environment: OLLAMA_URL (default http://127.0.0.1:11434), OLLAMA_MODEL (default qwen2.5:14b).
"""
import argparse, hashlib, html, json, os, re, sys, time, urllib.request, urllib.parse

OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:14b")
SITE = "https://servmod.com"
PV = 3   # translation recipe version: cache entries made with an older recipe are translated again
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import translate_data as D
LANGS = {"pl": "Polish", "de": "German", "es": "Spanish", "pt": "Brazilian Portuguese", "fr": "French", "it": "Italian"}
NOTICE = {  # shown on every translated page
    "pl": "Ta strona została przetłumaczona automatycznie. Obowiązująca jest wersja angielska.",
    "de": "Diese Seite wurde automatisch übersetzt. Maßgeblich ist die englische Fassung.",
    "es": "Esta página está traducida automáticamente. Prevalece la versión en inglés.",
    "pt": "Esta página foi traduzida automaticamente. Vale a versão em inglês.",
    "fr": "Cette page est traduite automatiquement. La version anglaise fait foi.",
    "it": "Questa pagina è tradotta automaticamente. Fa fede la versione inglese.",
}
EN_LINK = {"pl": "Wersja angielska", "de": "Englische Version", "es": "Versión en inglés", "pt": "Versão em inglês", "fr": "Version anglaise", "it": "Versione inglese"}

# pages that are never translated (legal text must stay in the authoritative English version)
NEVER = ("privacy.html", "app-privacy.html", "terms.html", "refunds.html", "licence.html", "delete-data.html",
         "account/", "404.html", "whats-new.html", "download-thanks", "modbox.html")
BIG = ("fault-codes/", "parameters/", "manuals/")

INLINE = {"a", "b", "strong", "i", "em", "span", "small", "code", "sup", "sub", "u", "mark", "abbr", "kbd", "br"}
SKIP_BLOCKS = re.compile(r"<(script|style|svg|pre|textarea)\b.*?</\1>", re.S | re.I)
TOKEN = re.compile(r"(<!--.*?-->|<(?:script|style|svg|pre|textarea)\b.*?</(?:script|style|svg|pre|textarea)>|<[^>]+>)", re.S | re.I)
ATTRS = re.compile(r'(\s(?:alt|title|placeholder|aria-label)=")([^"]*)(")', re.I)
META = re.compile(r'(<meta\s[^>]*?(?:name="(?:description|twitter:title|twitter:description)"|property="og:(?:title|description)")[^>]*?content=")([^"]*)(")', re.I)
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\u0400-\u04ff]")
PH = re.compile(r"\[/?\d+\]|\[br\]|\[s\d+\]")

RULES = """You are a professional technical translator for a website about maintenance tools for industrial electricians and
maintenance engineers (variable frequency drives, PLCs, RS-485, CAN, Modbus). Translate the English text into {lang}.
Rules:
- Natural, clear, practical wording for a maintenance engineer. Short sentences stay short. No marketing fluff, no additions.
- Keep unchanged: brand and product names (ServMod, ServMod Box, Hitachi, Omron, Danfoss, Allen-Bradley, Siemens, Lenze,
  Mitsubishi, JUMO, Stripe, PayPal, Google Play, Android, Wi-Fi, Bluetooth...), drive model names, parameter codes (A001, P036),
  terminal names, units, numbers, prices, version numbers, URLs, e-mail addresses, file names and anything in code.
- Keep the plan names Free, Pro and the button text structure. Keep status words Draft, Ready, In field testing recognisable
  (you may translate them, but the same word the same way every time).
- Placeholders like [1], [/1], [2], [/2], [br] mark inline formatting or links. Keep every placeholder exactly once, in a sensible
  position, with the text of that link/bold part between its opening and closing placeholder. Never add or remove placeholders.
- Do not translate or touch HTML entities, and do not add quotes, notes or explanations.
- Short strings (one to four words) are menu items, headings, buttons or table labels: translate them as such, not as sentences.
- "Drive" means a variable frequency drive (VFD, inverter), never a car drive, a disk or a power supply. "Box" is the ServMod Box
  (our hardware module); keep "ServMod Box" and do not inflect it. "Draft" is a status label (module not yet tried on real hardware).
- Use exactly these terms every time:
{glossary}
- Answer ONLY in {lang}. Never use Chinese, Japanese, Korean or Cyrillic characters. Never mix in words from another language."""


def http(url, data=None, headers=None, timeout=600):
    req = urllib.request.Request(url, data=data, headers=headers or {"User-Agent": "servmod-translate/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def ollama(messages, want_json=False, num_predict=3000):
    body = {"model": MODEL, "messages": messages, "stream": False, "keep_alive": "30m",
            "options": {"temperature": 0.1, "num_ctx": 8192, "num_predict": num_predict}}
    if want_json: body["format"] = "json"
    out = json.loads(http(OLLAMA + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"}))
    return out["message"]["content"]


# ---------------------------------------------------------------- segmenting
def key_of(text): return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


def norm(text): return re.sub(r"\s+", " ", html.unescape(text)).strip()


def translatable(text):
    t = PH.sub("", text)
    return bool(re.search(r"[A-Za-z]{3,}", t))


def walk(page, on_text, on_attr):
    """Rebuild the page; every translatable text segment / attribute value goes through the callbacks."""
    out, buf, stack, nid = [], [], [], 0   # buf: list of ("t", raw) / ("tag", raw, placeholder_open_or_close)
    def flush():
        nonlocal buf, stack, nid
        if not buf: return
        items, buf_local = buf, buf
        buf, stack, nid = [], [], 0
        text_only = "".join(x[1] for x in items if x[0] == "t")
        if not text_only.strip():
            out.extend(x[1] for x in items); return
        # build source string with placeholders
        src, tagmap, st, n, ns = "", {}, [], 0, 0
        ok = True
        for x in items:
            if x[0] == "t": src += x[1]; continue
            raw = x[1]; m = re.match(r"<(/?)([a-zA-Z0-9]+)", raw); closing, name = bool(m.group(1)), m.group(2).lower()
            if name == "br": src += "[br]"; tagmap["[br]"] = raw
            elif name == "svg": ns += 1; src += f"[s{ns}]"; tagmap[f"[s{ns}]"] = raw
            elif closing:
                if not st: ok = False; break
                i = st.pop(); src += f"[/{i}]"; tagmap[f"[/{i}]"] = raw
            else:
                n += 1; st.append(n); src += f"[{n}]"; tagmap[f"[{n}]"] = raw
        if not ok or st:
            out.extend(x[1] for x in items); return
        lead = re.match(r"\s*", src).group(0); trail = re.search(r"\s*$", src).group(0)
        core = norm(src)
        if not translatable(core):
            out.extend(x[1] for x in items); return
        tr = on_text(core)
        if tr is None:
            out.extend(x[1] for x in items); return
        tr = html.escape(tr, quote=False)
        for ph, raw in tagmap.items(): tr = tr.replace(ph, raw)
        out.append((" " if lead else "") + tr + (" " if trail else ""))
    for piece in TOKEN.split(page):
        if not piece: continue
        if re.match(r"<svg\b", piece, re.I) and buf:
            buf.append(("tag", piece)); continue     # icon inside a link/button: keep it inside the text segment
        if piece.startswith("<!--") or re.match(r"<(script|style|svg|pre|textarea)\b", piece, re.I):
            flush(); out.append(piece); continue
        if piece.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", piece)
            if m and m.group(2).lower() in INLINE:
                if (m.group(2).lower() == "a" and not m.group(1) and buf and buf[-1][0] == "tag"
                        and re.match(r"</a\b", buf[-1][1], re.I)): flush()      # neighbouring links: one segment each
                buf.append(("tag", piece)); continue
            flush()
            piece = ATTRS.sub(lambda m: m.group(1) + _attr(m.group(2), on_attr) + m.group(3), piece)
            piece = META.sub(lambda m: m.group(1) + _attr(m.group(2), on_attr) + m.group(3), piece)
            out.append(piece); continue
        buf.append(("t", piece))
    flush()
    return "".join(out)


def _attr(val, cb):
    t = norm(val)
    if not translatable(t): return val
    r = cb(t)
    return html.escape(r, quote=True) if r else val


# ---------------------------------------------------------------- translation
def clean(src, tr, lang=None):
    """small mechanical fixes of typical model slips"""
    tr = tr.strip()
    if not re.search(r"\[\d+\] ", src): tr = re.sub(r"(\[\d+\]) +", r"\1", tr)
    if not re.search(r" \[/\d+\]", src): tr = re.sub(r" +(\[/\d+\])", r"\1", tr)
    for ch in "{}":
        if ch not in src: tr = tr.replace(ch, "")
    tr = re.sub(r"(\d+(?:[.,]\d+)?) ?£", r"£\1", tr)
    tr = re.sub(r"\[(?!s\d+\]|br\])([^\]\[/\d][^\]\[]*)\]", r"\1", tr)   # glossary words that the model echoed in brackets
    for a, b in D.FIXES.get(lang, []): tr = re.sub(a, b, tr)
    return re.sub(r"  +", " ", tr)


def rule(en, lang):
    """hand-made correction or sentence template (no model); None when the model has to do it"""
    o = D.OVERRIDES.get(en, {}).get(lang)
    if o: return o
    P = D.PHRASES[lang]
    m = re.match(r"^(.+?) parameter backup and restore from an Android phone( - ServMod)?$", en)
    if m: return P["backup"].format(m.group(1)) + (m.group(2) or "")
    m = re.match(r"^Wiring diagram: (.+?), (?:(\d) )?(box|adapter|usb)(?: ([\w ]+))?$", en)
    if m:
        name, n, kind, proto = m.groups()
        kt = {"box": "ServMod Box", "adapter": P["adapter"], "usb": "USB"}[kind]
        pt = ""
        if proto: pt = P["direct"] if proto == "direct" else " ".join({"rs485": "RS-485", "rs232": "RS-232", "usb": "USB", "can": "CAN", "db9": "DB9", "ftdi": "FTDI"}.get(w, w) for w in proto.split())
        return "%s: %s, %s" % (P["wd"], name, " ".join(x for x in (n, kt, pt) if x))
    m = re.match(r"^\[1\]Supported equipment\[/1\] / (.+)$", en)
    if m: return "[1]%s[/1] / %s" % (P["se"], m.group(1))
    m = re.match(r"^Same brand: (.+)\.$", en)
    if m: return "%s: %s." % (P["sb"], m.group(1))
    m = re.match(r"^([^\[\]]{2,60}?) \[1\](Tested on a drive|Not yet tried on a drive)\[/1\]( \[2\]Device page\[/2\])?$", en)
    if m: return "%s [1]%s[/1]%s" % (m.group(1), P[D.STATUS[m.group(2)]], (" [2]%s[/2]" % P["page"]) if m.group(3) else "")
    if re.match(r"^(\[\d\](%s)\[/\d\])+$" % "|".join(D.STATUS), en):
        return re.sub(r"\[(\d)\]([^\[]+)\[/\d\]", lambda x: "[%s]%s[/%s]" % (x.group(1), P[D.STATUS[x.group(2)]], x.group(1)), en)
    return None


def valid(src, tr, lang):
    if not tr or not tr.strip(): return False
    if sorted(PH.findall(src)) != sorted(PH.findall(tr)): return False
    if CJK.search(tr): return False
    if len(tr) > 4 * len(src) + 40: return False
    return True


def translate_batch(segs, lang):
    """segs: list of source strings -> dict src -> translation (only valid ones)."""
    sysmsg = RULES.format(lang=LANGS[lang], glossary="\n".join("  %s = %s" % kv for kv in D.GLOSSARY[lang].items()))
    res = {}
    if len(segs) > 1:
        payload = {str(i + 1): s for i, s in enumerate(segs)}
        user = ("Translate the values of this JSON object into %s. Return a JSON object with exactly the same keys and the translated values only.\n"
                % LANGS[lang]) + json.dumps(payload, ensure_ascii=False)
        try:
            raw = ollama([{"role": "system", "content": sysmsg}, {"role": "user", "content": user}], want_json=True)
            obj = json.loads(raw)
            for i, s in enumerate(segs):
                t = obj.get(str(i + 1))
                if isinstance(t, str) and valid(s, clean(s, t, lang), lang): res[s] = clean(s, t, lang)
        except Exception as e:
            print("   batch failed (%s), going one by one" % e)
    for s in segs:
        if s in res: continue
        for attempt in range(2):
            try:
                t = ollama([{"role": "system", "content": sysmsg}, {"role": "user", "content": s}]).strip().strip('"')
            except Exception as e:
                print("   single failed: %s" % e); time.sleep(2); continue
            t = clean(s, t, lang)
            if valid(s, t, lang): res[s] = t; break
        else:
            print("   kept in English: %s" % s[:70])
    return res


# ---------------------------------------------------------------- pages
def list_pages(src, scope):
    pages = {}   # url path -> html
    if re.match(r"https?://", src):
        base = src.rstrip("/")
        xml = http(base + "/sitemap.xml").decode("utf-8")
        paths = [urllib.parse.urlparse(u).path or "/" for u in re.findall(r"<loc>([^<]+)</loc>", xml)]
        get = lambda p: http(base + p).decode("utf-8")
    else:
        root = os.path.abspath(src); paths = []
        for d, _, fs in os.walk(root):
            for f in fs:
                if f.endswith(".html"):
                    rel = os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")
                    paths.append("/" + ("" if rel == "index.html" else rel[:-10] + "/" if rel.endswith("/index.html") else rel))
        get = lambda p: open(os.path.join(root, (p.strip("/") + "/index.html" if p.endswith("/") and p != "/" else (p.lstrip("/") or "index.html"))), encoding="utf-8").read()
    for p in sorted(set(paths)):
        if any(n in p for n in NEVER): continue
        if any(b in p for b in BIG) and scope != "all": continue
        pages[p] = get
    strip = lambda h: re.sub(r'<p class="fine langs".*?</p>', "", re.sub(r'<details class="lang">.*?</details>', "", h, flags=re.S), flags=re.S)
    return {p: strip(g(p)) for p, g in pages.items()}


def out_file(root, lang, path):
    rel = path.lstrip("/")
    if rel == "" or rel.endswith("/"): rel += "index.html"
    return os.path.join(root, lang, rel.replace("/", os.sep))


def localize(page, path, lang, paths, tr_of):
    def attr_cb(t): return tr_of(t)
    res = walk(page, tr_of, attr_cb)
    res = re.sub(r'<html lang="en"', '<html lang="%s"' % lang, res, 1)
    def fix(m):
        u = m.group(2)
        if u == "/" or u in paths: return m.group(1) + "/" + lang + (u if u != "/" else "/") + m.group(3)
        return m.group(0)
    res = re.sub(r'(href=")(/[^"#?]*)(["#?])', lambda m: fix(m) if m.group(2) in paths or m.group(2) == "/" else m.group(0), res)
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}/{l}{path if path != "/" else "/"}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="en" href="{SITE}{path}"><link rel="alternate" hreflang="x-default" href="{SITE}{path}">'
    res = res.replace("</head>", alts + "</head>", 1)
    res = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + f"{SITE}/{lang}{path if path != '/' else '/'}" + m.group(2), res, 1)
    note = f'<p class="fine" style="text-align:center;padding:8px 12px;margin:0">{NOTICE[lang]} <a href="{path}">{EN_LINK[lang]}</a></p>'
    res = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + note, res, 1)
    return res


def serve(out, src, port=8088):
    """Preview: /<lang>/... from the preview folder, everything else (css, images, English pages) from the live site or --src folder."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            path = urllib.parse.urlparse(self.path).path
            m = re.match(r"/(%s)(/.*)?$" % "|".join(LANGS), path)
            data, ctype = None, "text/html; charset=utf-8"
            if m:
                f = out_file(out, m.group(1), m.group(2) or "/")
                if os.path.isfile(f): data = open(f, "rb").read()
            if data is None:
                try:
                    if re.match(r"https?://", src):
                        r = urllib.request.urlopen(urllib.request.Request(SITE + self.path, headers={"User-Agent": "servmod-translate/1.0"}), timeout=30)
                        data, ctype = r.read(), r.headers.get("Content-Type", "application/octet-stream")
                    else:
                        f = os.path.join(src, path.lstrip("/") + ("index.html" if path.endswith("/") or path == "" else ""))
                        data = open(f, "rb").read(); ctype = "text/html; charset=utf-8" if f.endswith(".html") else "application/octet-stream"
                except Exception:
                    self.send_response(404); self.end_headers(); return
            self.send_response(200); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
    print("Preview: http://127.0.0.1:%d/pl/   (Ctrl+C to stop)" % port)
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default=SITE, help="https://servmod.com (default) or a folder with the built English site")
    ap.add_argument("--lang", default=",".join(LANGS), help="comma list: " + ",".join(LANGS))
    ap.add_argument("--scope", choices=["main", "all"], default="main", help="main = marketing + equipment pages; all = also fault codes and parameters")
    ap.add_argument("--cache", default="i18n", help="folder for the translation caches (goes into the repo)")
    ap.add_argument("--out", default="i18n_out", help="folder for the preview pages")
    ap.add_argument("--limit", type=int, default=0, help="translate at most N new segments per language (test)")
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--retranslate", action="store_true")
    ap.add_argument("--dry", action="store_true", help="only count the segments")
    ap.add_argument("--serve", action="store_true", help="after translating (or alone) open a local preview server on http://127.0.0.1:8088/<lang>/")
    a = ap.parse_args()
    langs = [l.strip() for l in a.lang.split(",") if l.strip()]
    for l in langs:
        if l not in LANGS: sys.exit("unknown language " + l)
    print("Reading pages from", a.src)
    pages = list_pages(a.src, a.scope)
    print(len(pages), "pages")
    segs, attrs = {}, {}
    for p, h in pages.items():
        walk(h, lambda t: (segs.setdefault(t, 0), None)[1], lambda t: (segs.setdefault(t, 0), None)[1])
    print(len(segs), "different text segments,", sum(len(s) for s in segs), "characters")
    if a.dry: return
    if not a.dry:
        try: http(OLLAMA + "/api/tags", timeout=10)
        except Exception as e: sys.exit("Ollama does not answer at %s (%s). Start it first." % (OLLAMA, e))
    os.makedirs(a.cache, exist_ok=True)
    order = sorted(segs, key=len)     # short first: cheap wins, batches of similar size
    for lang in langs:
        cpath = os.path.join(a.cache, lang + ".json")
        cache = {} if (a.retranslate or not os.path.exists(cpath)) else json.load(open(cpath, encoding="utf-8"))
        nrule = 0
        for s in order:                      # hand-made fixes and templates always win
            r = rule(s, lang)
            if r:
                cache[key_of(s)] = {"en": s, "tr": clean(s, r, lang), "v": PV, "rule": 1}; nrule += 1
        todo = [s for s in order if key_of(s) not in cache or cache[key_of(s)].get("v") != PV]
        if a.limit: todo = todo[:a.limit]
        print("== %s: %d cached, %d by rules/overrides, %d to translate" % (lang, len(cache), nrule, len(todo)))
        t0, done = time.time(), 0
        while todo:
            group, chars = [], 0
            while todo and len(group) < a.batch and chars < 1800:
                s = todo.pop(0); group.append(s); chars += len(s)
            tr = translate_batch(group, lang)
            for s, t in tr.items(): cache[key_of(s)] = {"en": s, "tr": t, "v": PV}
            done += len(group)
            json.dump(cache, open(cpath, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            print("   %d/%d  %.0fs" % (done, done + len(todo), time.time() - t0))
        paths = set(pages)
        def tr_of(t):
            e = cache.get(key_of(t)); return e["tr"] if e else None
        miss = 0
        for p, h in pages.items():
            def tr_count(t):
                nonlocal_miss[0] += 0 if key_of(t) in cache else 1
                return tr_of(t)
            nonlocal_miss = [0]
            res = localize(h, p, lang, paths, tr_count)
            miss += nonlocal_miss[0]
            f = out_file(a.out, lang, p); os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, "w", encoding="utf-8").write(res)
        print("== %s done: preview in %s (%d segments still English)" % (lang, os.path.join(a.out, lang), miss))
    if a.serve: serve(a.out, a.src)


if __name__ == "__main__":
    main()
