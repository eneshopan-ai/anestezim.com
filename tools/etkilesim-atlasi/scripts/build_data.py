"""DDInter 2.0 taramasını uygulamanın okuduğu sıkıştırılmış veri dosyalarına dönüştürür.

Kullanım:
    python3 -I scripts/build_data.py <tarama_klasörü> [<ddinter_csv_klasörü>]

Girdi (tarama_klasörü):
    drugs.json          DDInter /server/drug-source/ listesi
    inter/<ID>.json     DDInter /server/interact-with/<ID>/ yanıtı (ilacın tüm etkileşimleri)
    detail/<ID>.json    ilaç sayfasından çıkarılan ATC kodları ve ilaç tipi

Çıktı (src/data/):
    drugs.json          ilaç listesi, ATC adları, sürüm ve kaynak bilgisi
    pairs.bin           etkileşim çiftleri (sütun düzeninde ikili dosya, bkz. src/lib/data.ts)

İsteğe bağlı ikinci argüman verilirse DDInter'in resmi indirme CSV'leri ile
karşılaştırma yapılır: CSV'deki her çiftin taramada aynı düzeyle bulunması gerekir.
"""
import csv
import datetime as dt
import glob
import gzip
import json
import os
import struct
import sys

LEVEL_NAME = {3: "Major", 2: "Moderate", 1: "Minor", 0: "Unknown"}
MECH_KEYS = ["absorption", "distribution", "metabolism", "excretion",
             "synergistic_effect", "antagonistic_effect", "others"]

crawl = sys.argv[1]
csv_dir = sys.argv[2] if len(sys.argv) > 2 else None
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
out = os.path.join(root, "src", "data")
os.makedirs(out, exist_ok=True)


def num(did: str) -> int:
    assert did.startswith("DDInter"), did
    return int(did[7:])


listing = json.load(open(os.path.join(crawl, "drugs.json")))
by_id = {d["internalID"]: d for d in listing}

# Yalnızca etkileşim listesi taranmış ilaçlar alınır.
pairs = {}
conflicts = []
duplicates = 0
missing_inter = []
for did in sorted(by_id, key=num):
    p = os.path.join(crawl, "inter", f"{did}.json")
    if not os.path.exists(p):
        missing_inter.append(did)
        continue
    for r in json.load(open(p)):
        other = r["drug_id"]
        if other == did:
            continue
        key = tuple(sorted((did, other), key=num))
        mech = 0
        for bit, k in enumerate(MECH_KEYS):
            if str(r.get(k, "0")) == "1":
                mech |= 1 << bit
        rec = (int(r["level"]), mech, int(r["interaction_id"]))
        if key in pairs:
            old = pairs[key]
            if old[2] != rec[2]:
                duplicates += 1
            if old[:2] != rec[:2]:
                conflicts.append((key, old, rec))
            # DDInter aynı çift için birden fazla kayıt tutabilir. Daha yüksek
            # düzey ve mekanizmaların birleşimi alınır; bağlantı yüksek düzeyli
            # kayda (eşitse ilk kayda) gider.
            link = rec[2] if rec[0] > old[0] else old[2]
            rec = (max(old[0], rec[0]), old[1] | rec[1], link)
        pairs[key] = rec

# Etkileşimi olan ya da taranmış tüm ilaçlar listeye girer.
used = set()
for a, b in pairs:
    used.add(a)
    used.add(b)
scanned = {d for d in by_id if d not in missing_inter}
ids = sorted(used | scanned, key=num)
index = {did: i for i, did in enumerate(ids)}

atc_names = {}
drugs = []
for did in ids:
    d = by_id.get(did, {})
    det_p = os.path.join(crawl, "detail", f"{did}.json")
    det = json.load(open(det_p)) if os.path.exists(det_p) else {"atc": [], "type": ""}
    codes = []
    for a in det["atc"]:
        codes.append(a["code"])
        for lvl in a["levels"]:
            code, _, name = lvl.partition(":")
            code, name = code.strip(), name.strip()
            if code and name:
                atc_names[code] = name
    name = d.get("name") or did
    drugs.append([num(did), name, " ".join(dict.fromkeys(codes)), d.get("drugbank_id") or "",
                  det.get("type", "")])

keys = sorted(pairs, key=lambda k: (index[k[0]], index[k[1]]))
n = len(keys)
raw = b"".join([
    b"DDI2",
    struct.pack("<I", n),
    struct.pack(f"<{n}I", *(pairs[k][2] for k in keys)),
    struct.pack(f"<{n}H", *(index[k[0]] for k in keys)),
    struct.pack(f"<{n}H", *(index[k[1]] for k in keys)),
    bytes(pairs[k][0] for k in keys),
    bytes(pairs[k][1] for k in keys),
])
# Dosya gzip ile sıkıştırılmış olarak yazılır (sunucunun ikili dosyayı sıkıştırıp
# sıkıştırmamasından bağımsız ~1 MB); tarayıcı DecompressionStream ile açar.
# mtime=0: aynı veri her derlemede aynı baytları ve aynı dosya özetini üretir.
with open(os.path.join(out, "pairs.bin"), "wb") as f:
    f.write(gzip.compress(raw, compresslevel=9, mtime=0))

counts = {LEVEL_NAME[l]: 0 for l in (3, 2, 1, 0)}
for k in keys:
    counts[LEVEL_NAME[pairs[k][0]]] += 1

meta = {
    "schema": 2,
    "source": {
        "name": "DDInter 2.0",
        "url": "https://ddinter2.scbdd.com/",
        "license": "CC BY-NC-SA 4.0",
        "licenseUrl": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "retrieved": dt.date.today().isoformat(),
    },
    "counts": {"drugs": len(drugs), "pairs": n, "levels": counts},
    "atc": dict(sorted(atc_names.items())),
    "drugs": drugs,
}
with open(os.path.join(out, "drugs.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))

print(f"ilaç: {len(drugs)}  çift: {n}  düzeyler: {counts}")
print(f"taranmamış ilaç: {len(missing_inter)}  yinelenen kayıt: {duplicates}  "
      f"düzey/mekanizması farklı yinelenen çift: {len(conflicts)}")
for c in conflicts[:10]:
    print("  fark", c)

if csv_dir:
    name_level = {"Major": 3, "Moderate": 2, "Minor": 1, "Unknown": 0}
    total = absent = mismatch = 0
    for path in sorted(glob.glob(os.path.join(csv_dir, "*.csv"))):
        for r in csv.DictReader(open(path, encoding="utf-8")):
            a, b = r["DDInterID_A"], r["DDInterID_B"]
            if a in missing_inter or b in missing_inter:
                continue
            total += 1
            key = tuple(sorted((a, b), key=num))
            if key not in pairs:
                absent += 1
            elif pairs[key][0] != name_level[r["Level"]]:
                mismatch += 1
                if mismatch <= 10:
                    print("  CSV farkı", key, r["Drug_A"], r["Drug_B"], r["Level"],
                          "→ tarama:", LEVEL_NAME[pairs[key][0]])
    print(f"CSV karşılaştırması: {total} satır, taramada olmayan {absent}, düzeyi farklı {mismatch}")
