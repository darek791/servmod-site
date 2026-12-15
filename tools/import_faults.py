"""Turns the app's fault exports (handoff/fault_data_export/*.json) into manuals_src/data/<id>.json for the static fault-code pages.
Usage: python3 tools/import_faults.py <export_dir>. Skips entries without a real cause or longer than MAXLEN (too close to the manual)."""
import json, re, sys, os, glob
MAXLEN = 450
DRIVES = {  # export file -> (id, maker, title, models)
 "abb_acs355_faults": ("acs355", "ABB", "ABB ACS355", "ACS355"),
 "allenbradley_pf40_faults": ("pf40", "Allen-Bradley", "Allen-Bradley PowerFlex 40", "22B"),
 "danfoss_fc302_faults": ("fc302", "Danfoss", "Danfoss VLT AutomationDrive FC 302", "FC 301/302"),
 "danfoss_vlt2800_faults": ("vlt2800", "Danfoss", "Danfoss VLT 2800", "VLT 2800"),
 "mitsubishi_frd700_faults": ("frd700", "Mitsubishi", "Mitsubishi FR-D700", "FR-D700"),
 "mitsubishi_fre800_faults": ("fre800", "Mitsubishi", "Mitsubishi FR-E800", "FR-E800"),
 "siemens_mm420_faults": ("mm420", "Siemens", "Siemens MICROMASTER 420", "6SE6420"),
 "siemens_v20_faults": ("v20", "Siemens", "Siemens SINAMICS V20", "6SL3210-5BB"),
 "hitachi_sj200_faults": ("sj200", "Hitachi", "Hitachi SJ200", "SJ200"),
 "lenze_8400_faults": ("lenze8400", "Lenze", "Lenze 8400 StateLine C", "8400"),
}
VERB = r"(?:check|look|compare|lengthen|enable|add|clear|replace|reduce|increase|make|ensure|verify|reset|remove|use|set|switch|try|measure|inspect|test|confirm|disconnect|shorten|lower|raise|reduce|fit|adjust|change|clean|tighten|wait|cycle|power)"
def split(c):
    p = [x.strip(" .") for x in re.split(r"\.\s+(?=[A-Z])|;\s+", c) if x.strip(" .")]
    if len(p) == 1:
        p = [x.strip(" .") for x in re.split(r",\s+(?=%s\b)" % VERB, p[0], flags=re.I)]
    return [x[0].upper() + x[1:] for x in p if x]
def docname(d):
    t = (d["items"][0].get("source") or d["source"])
    m = re.search(r"(?:[Ff]rom:?|reworded from)\s+(.+?)(?:\s*\((?:reworded|paraphrased)[^)]*\))?\.?$", t)
    if m: n = m.group(1)
    elif not d["source"].startswith("ServMod app"): n = re.sub(r"\s*\((?:paraphrased|reworded)[^)]*\)", "", d["source"])
    else: n = "the manufacturer's manual"
    return re.sub(r"\s+", " ", n).strip(" .,")
src, out = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "manuals_src", "data")
for f, (i, maker, title, models) in DRIVES.items():
    d = json.load(open(os.path.join(src, f + ".json"), encoding="utf-8")); faults = []
    for it in d["items"]:
        m, c = (it.get("meaning") or "").strip(), (it.get("checks") or "").strip()
        if len(m) < 20 or not c or len(m) + len(c) > MAXLEN: continue
        faults.append(dict(code=str(it["code"]), name=it["title"], meaning=m, checks=split(c)))
    json.dump(dict(id=i, maker=maker, title=title, models=models, doc=dict(name=docname(d), number="", date="", url=""), faults=faults, params=[]),
              open(os.path.join(out, i + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(i, len(faults), "of", len(d["items"]))
