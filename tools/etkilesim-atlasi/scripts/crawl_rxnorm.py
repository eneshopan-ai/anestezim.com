"""RxNorm (ABD Ulusal Tıp Kütüphanesi, RxNav API) piyasa adı taraması.

Kullanım:
    python3 -I scripts/crawl_rxnorm.py <çıktı_klasörü>

Her DDInter ilacı için RxNorm etkin madde kavramı (IN) bulunur, ona bağlı piyasa
adları (BN) alınır; her piyasa adının tüm etkin maddeleri (IN) ayrıca sorgulanır,
böylece kombinasyon ürünlerinin bütün bileşenleri bilinir.
Çıktı: <klasör>/rxnorm.json
    {"ingredients": {DDInter no: rxcui}, "brands": {bn_rxcui: {"name": ..., "in": [[rxcui, ad], ...]}}}

En çok 14 eşzamanlı istek (toplam hız ~12 istek/sn ile sınırlı); RxNav'ın IP başına saniyede 20 istek sınırının altında kalır.
Kaldığı yerden devam eder (cache/ klasörü).
"""
import hashlib
import json
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import requests

API = "https://rxnav.nlm.nih.gov/REST"
OUT = sys.argv[1]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.makedirs(os.path.join(OUT, "cache"), exist_ok=True)
local = threading.local()
lock = threading.Lock()
last = [0.0]


def get(path: str):
    cache = os.path.join(OUT, "cache", hashlib.sha1(path.encode()).hexdigest() + ".json")
    if os.path.exists(cache):
        return json.load(open(cache))
    if not hasattr(local, "s"):
        local.s = requests.Session()
        local.s.headers["User-Agent"] = "etkilesim-atlasi-build/1.0"
    for attempt in range(6):
        with lock:  # en fazla ~12 istek/sn
            wait = last[0] + 0.085 - time.time()
            if wait > 0:
                time.sleep(wait)
            last[0] = time.time()
        try:
            r = local.s.get(API + path, timeout=60)
            if r.status_code == 200:
                data = r.json()
                json.dump(data, open(cache + ".tmp", "w"))
                os.replace(cache + ".tmp", cache)
                return data
            print("HTTP", r.status_code, path, flush=True)
        except (requests.RequestException, ValueError) as e:
            print("ERR", path, e, flush=True)
        time.sleep(2 ** attempt)
    raise RuntimeError(path)


def related(rxcui: str, ttys: str):
    d = get(f"/rxcui/{rxcui}/related.json?tty={ttys}")
    out = []
    for g in (d.get("relatedGroup") or {}).get("conceptGroup") or []:
        for c in g.get("conceptProperties") or []:
            out.append((g["tty"], c["rxcui"], c["name"]))
    return out


meta = json.load(open(os.path.join(ROOT, "src", "data", "drugs.json"), encoding="utf-8"))
syn_src = open(os.path.join(ROOT, "src", "lib", "synonyms.ts"), encoding="utf-8").read()
synonyms = {}
for m in re.finditer(r"^\s*'?([^':\n]+?)'?:\s*\[([^\]]*)\],?\s*$", syn_src, re.M):
    alts = re.findall(r"'([^']+)'", m.group(2))
    if alts:
        synonyms[m.group(1).strip()] = alts


def ingredient_of(drug):
    did, name = drug[0], drug[1]
    if "(" in name:  # göz/cilt formları ana maddenin piyasa adlarını paylaşır
        return did, None
    for cand in [name, *synonyms.get(name, [])]:
        from urllib.parse import quote

        d = get(f"/rxcui.json?name={quote(cand)}&search=1")
        ids = (d.get("idGroup") or {}).get("rxnormId") or []
        for rx in ids:
            props = get(f"/rxcui/{rx}/properties.json").get("properties") or {}
            if props.get("tty") in ("IN", "MIN", "PIN"):
                if props["tty"] == "PIN":  # tuz → ana etkin madde
                    ins = [x for x in related(rx, "IN") if x[0] == "IN"]
                    if len(ins) == 1:
                        return did, ins[0][1]
                    continue
                return did, rx
    return did, None


with ThreadPoolExecutor(max_workers=14) as ex:
    ing = dict(r for r in ex.map(ingredient_of, meta["drugs"]) if r[1])
print("RxNorm etkin maddesi bulunan DDInter ilacı:", len(ing), "/", len(meta["drugs"]), flush=True)

bn = {}
def brands_of(rx):
    return [(c, n) for t, c, n in related(rx, "BN") if t == "BN"]

with ThreadPoolExecutor(max_workers=14) as ex:
    for res in ex.map(brands_of, sorted(set(ing.values()))):
        for c, n in res:
            bn[c] = {"name": n}
print("piyasa adı (BN):", len(bn), flush=True)


def ins_of(c):
    return c, [[x[1], x[2]] for x in related(c, "IN") if x[0] == "IN"]

with ThreadPoolExecutor(max_workers=14) as ex:
    for c, ins in ex.map(ins_of, sorted(bn)):
        bn[c]["in"] = ins

json.dump({"source": {"name": "RxNorm (NLM RxNav)", "url": "https://rxnav.nlm.nih.gov/",
                      "retrieved": time.strftime("%Y-%m-%d")},
           "ingredients": ing, "brands": bn}, open(os.path.join(OUT, "rxnorm.json"), "w"), ensure_ascii=False)
print("DONE", flush=True)
