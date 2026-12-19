"""DDInter 2.0 tarayıcısı (veri lisansı: CC BY-NC-SA 4.0).

İlaç listesini, her ilacın tüm etkileşim listesini (düzey, mekanizma bitleri,
etkileşim kaydı numarası) ve ilaç sayfasındaki ATC kodlarını indirir. En çok
3 eşzamanlı istek ve istek başına 0,25 sn bekleme ile sunucuyu yormaz.
Kaldığı yerden devam eder: diskteki dosyalar yeniden indirilmez.

Kullanım: python3 -I scripts/crawl_ddinter.py <çıktı_klasörü>
"""
import html
import json
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import requests

BASE = "https://ddinter2.scbdd.com"
OUT = sys.argv[1]
os.makedirs(f"{OUT}/inter", exist_ok=True)
os.makedirs(f"{OUT}/detail", exist_ok=True)

local = threading.local()


def session():
    if not hasattr(local, "s"):
        s = requests.Session()
        s.headers["User-Agent"] = "academic-ddi-checker-builder/1.0"
        s.get(f"{BASE}/server/drug/", timeout=60)
        local.s = s
    return local.s


def req(method, path, **kw):
    for attempt in range(6):
        try:
            r = session().request(method, BASE + path, timeout=90,
                                  headers={"Referer": BASE + "/server/drug/"}, **kw)
            if r.status_code == 200:
                time.sleep(0.25)
                return r
            print("HTTP", r.status_code, path, flush=True)
        except requests.RequestException as e:
            print("ERR", path, e, flush=True)
        time.sleep(2 ** attempt)
    raise RuntimeError(f"failed {path}")


def drug_list():
    p = f"{OUT}/drugs.json"
    if os.path.exists(p):
        return json.load(open(p))
    r = req("POST", "/server/drug-source/", data={"draw": 1, "start": 0, "length": 5000})
    d = r.json()
    rows = [{k: v for k, v in x.items() if k != "structure"} for x in d["data"]]
    assert len(rows) == d["recordsTotal"], (len(rows), d["recordsTotal"])
    json.dump(rows, open(p, "w"))
    return rows


ATC_RE = re.compile(r'data-tippy-content="([^"]*)"\s*>\s*([A-Z][0-9A-Z]{0,6})\s*</span>')
TYPE_RE = re.compile(r'Drug Type</td>\s*<td class="value">([^<]*)</td>')


def fetch(drug):
    did = drug["internalID"]
    pi = f"{OUT}/inter/{did}.json"
    if not os.path.exists(pi):
        r = req("POST", f"/server/interact-with/{did}/",
                data={"draw": 1, "start": 0, "length": 10000, "severity": "", "mechanism": ""})
        d = r.json()
        assert len(d["data"]) == d["recordsTotal"], (did, len(d["data"]), d["recordsTotal"])
        json.dump(d["data"], open(pi + ".tmp", "w"))
        os.replace(pi + ".tmp", pi)
    pd = f"{OUT}/detail/{did}.json"
    if not os.path.exists(pd):
        t = req("GET", f"/server/drug-detail/{did}/").text
        atc = []
        for tip, code in ATC_RE.findall(t):
            levels = [x.strip() for x in html.unescape(tip).split("<br>") if x.strip()]
            atc.append({"code": code, "levels": levels})
        m = TYPE_RE.search(t)
        json.dump({"id": did, "type": m.group(1).strip() if m else "", "atc": atc},
                  open(pd + ".tmp", "w"))
        os.replace(pd + ".tmp", pd)
    return did


def main():
    drugs = drug_list()
    print("drugs:", len(drugs), flush=True)
    done = 0
    with ThreadPoolExecutor(max_workers=3) as ex:
        for _ in ex.map(fetch, drugs):
            done += 1
            if done % 100 == 0:
                print("progress", done, "/", len(drugs), flush=True)
    print("DONE", done, flush=True)


if __name__ == "__main__":
    main()
