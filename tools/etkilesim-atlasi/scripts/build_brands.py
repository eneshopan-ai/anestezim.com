"""TİTCK Ruhsatlı Beşeri Tıbbi Ürünler Listesi'nden piyasa adı → etkin madde eşlemesi.

Kullanım:
    python3 -I scripts/build_brands.py <ruhsatli.xlsx> --date <YYYY-AA-GG> [--rxnorm <rxnorm.json>] [--report <rapor.txt>]

    --date    TİTCK listesinin yayım tarihi (dosya adında yazar, ör. 04.12.2026 → 2026-12-04)
    --rxnorm  scripts/crawl_rxnorm.py çıktısı; verilirse ABD piyasa adları da eklenir

Girdi: TİTCK'nin https://www.titck.gov.tr/dinamikmodul/85 adresinde haftalık
yayımladığı Excel dosyası (sütunlar: ÜRÜN ADI, ETKİN MADDE, ATC KODU, askı durumu).

Çıktı: src/data/brands.json
    {
      "sources": {"tr": {...}, "us": {...}},
      "brands": [[piyasa adı, [DDInter no, ...], [eşleşmeyen bileşen, ...], örnek ürün adı, ürün sayısı, bayrak], ...]
    }
    bayrak: 1 = Türkiye (TİTCK), 2 = ABD (RxNorm), 4 = Türkiye'de ruhsatı askıda (tüm ürünleri)

Eşleştirme kuralları (yalnızca kesin eşleşme kabul edilir, tahmin yapılmaz):
  1. Etkin madde alanı "/", "+", ";", "," ve " ve " ile bileşenlere ayrılır.
  2. Her bileşen sırasıyla şu biçimlerle DDInter adlarına (ve uygulamadaki INN/USAN
     eş adlarına) ses benzerliği anahtarıyla TAM eşitlik aranarak eşlenir:
       a) olduğu gibi,
       b) tuz sözcükleri İngilizceye çevrilerek (klorür → chloride…),
       c) tuz/hidrat sözcükleri atılarak,
       d) "-at" ile biten anyon adı "-ik asit" yapılarak (klavulanat → klavulanik asit).
  3. Ürün göz, burun ya da cilt formuysa ve DDInter'de aynı maddenin "(ophthalmic)",
     "(nasal)" ya da "(topical)" kaydı varsa o kayıt seçilir.
  4. Bu biçimlerin hiçbiri tutmazsa ve ürün tek bileşenliyse: adı en çok 2 harf
     farklı VE ATC kodu birebir aynı olan DDInter kaydı kabul edilir (TİTCK
     listesindeki yazım hataları için; iki bağımsız kanıt aranır).
  5. Eşlenemeyen bileşenler atılmaz; uygulamada "denetlenemedi" uyarısıyla gösterilir.
  6. Tek bileşenli ürünlerde ATC kodu DDInter kaydınınkiyle uyuşmazsa rapora yazılır.
"""
import datetime as dt
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict

import openpyxl

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

xlsx = sys.argv[1]
def arg(flag):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else None


report_path = arg("--report")
list_date = arg("--date")
rxnorm_path = arg("--rxnorm")
if not list_date or not re.match(r"^\d{4}-\d{2}-\d{2}$", list_date):
    sys.exit("--date YYYY-AA-GG gerekli (TİTCK listesinin yayım tarihi)")

# ---------------------------------------------------------------- ses anahtarı
# src/lib/search.ts içindeki fold() ve phonetic() ile aynı kurallar.
TR = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "ç": "c", "ğ": "g", "ö": "o", "ü": "u", "â": "a", "î": "i", "û": "u",
                    "Ş": "s", "Ç": "c", "Ğ": "g", "Ö": "o", "Ü": "u"})


def fold(s: str) -> str:
    s = s.translate(TR).lower()
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[-‐–]", "", s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def phonetic(s: str) -> str:
    out = []
    for w in fold(s).split(" "):
        x = w
        for a, b in (("ph", "f"), ("th", "t"), ("ch", "k"), ("sh", "s"), ("ck", "k"), ("qu", "k"), ("x", "ks"),
                     ("w", "v"), ("y", "i"), ("eu", "o"), ("j", "g")):
            x = x.replace(a, b)
        x = re.sub(r"ae|oe", "e", x)
        x = re.sub(r"c(?=[ei])", "s", x)
        x = x.replace("c", "k").replace("z", "s")
        x = re.sub(r"(.)\1+", r"\1", x)
        if len(x) > 4 and x.endswith("e"):
            x = x[:-1]
        if len(x) > 3 and x.endswith("d"):
            x = x[:-1] + "t"
        out.append(x)
    return " ".join(out)


def key(s: str) -> str:
    return phonetic(s).replace(" ", "")


# ------------------------------------------------------------- DDInter adları
meta = json.load(open(os.path.join(ROOT, "src", "data", "drugs.json"), encoding="utf-8"))
drugs = meta["drugs"]  # [id, name, atc, drugbank, type]

synonyms = {}
syn_src = open(os.path.join(ROOT, "src", "lib", "synonyms.ts"), encoding="utf-8").read()
for m in re.finditer(r"^\s*'?([^':\n]+?)'?:\s*\[([^\]]*)\],?\s*$", syn_src, re.M):
    target = m.group(1).strip()
    alts = re.findall(r"'([^']+)'", m.group(2))
    if alts:
        synonyms[target] = alts

ROUTES = ("ophthalmic", "nasal", "topical", "otic", "vaginal", "rectal", "inhalation")
by_key = defaultdict(set)  # anahtar → {(id, route)}
name_of = {}
atc_of = {}
for did, name, atc, _db, _t in drugs:
    name_of[did] = name
    atc_of[did] = set(atc.split()) if atc else set()
    m = re.match(r"^(.*?)\s*\(([^)]*)\)\s*$", name)
    base, route = (m.group(1), m.group(2).lower()) if m else (name, "")
    route = next((r for r in ROUTES if r in route), route or "")
    by_key[key(base)].add((did, route))
    for alt in synonyms.get(name, []):
        by_key[key(alt)].add((did, route))

HYDRATE = {"trihidrat", "dihidrat", "monohidrat", "hemihidrat", "seskihidrat", "heptahidrat", "hekzahidrat",
           "oktahidrat", "pentahidrat", "hidrat", "susuz", "anhidr", "anhidroz", "anhidrat", "anhidrit", "anhidrus",
           "mikronize", "sulu", "kuru", "baz", "tuzu", "sekli", "seklinde", "olarak", "esdeger", "esdegeri"}
ION_TR_EN = {
    "klorur": "chloride", "hidroklorur": "hydrochloride", "sulfat": "sulfate", "karbonat": "carbonate",
    "bikarbonat": "bicarbonate", "fosfat": "phosphate", "sitrat": "citrate", "asetat": "acetate", "oksit": "oxide",
    "hidroksit": "hydroxide", "glukonat": "gluconate", "laktat": "lactate", "iyodur": "iodide", "bromur": "bromide",
    "florur": "fluoride", "nitrat": "nitrate", "tartarat": "tartrate", "fumarat": "fumarate", "maleat": "maleate",
    "sodyum": "sodium", "potasyum": "potassium", "kalsiyum": "calcium", "magnezyum": "magnesium", "lityum": "lithium",
    "cinko": "zinc", "aluminyum": "aluminum", "amonyum": "ammonium", "gumus": "silver",
}
SALT_WORDS = set(ION_TR_EN) | HYDRATE | {
    "hcl", "hbr", "hidrobromur", "dihidroklorur", "mesilat", "mezilat", "besilat", "bezilat", "dimesilat", "esilat",
    "suksinat", "valerat", "propiyonat", "propionat", "dipropiyonat", "dipropionat", "furoat", "butirat", "asetonit",
    "asetonid", "hiklat", "tosilat", "kamsilat", "edisilat", "disodyum", "dipotasyum", "monosodyum", "trometamol",
    "trometamin", "meglumin", "lizin", "arginin", "arjinin", "bitartarat", "teoklat", "pamoat", "embonat", "stearat",
    "palmitat", "dekanoat", "enantat", "undesilat", "olamin", "hidrojen", "hidrojensulfat", "bisulfat", "klorhidrat",
    "medoksomil", "sileksetil", "aksetil", "proksetil", "ksinafoat", "ksinofoat", "oksalat", "tertbutilamin",
    "erbumin", "trifenatat", "malat", "hemifumarat", "diglukonat", "aseponat", "hemitartarat", "dimaleat",
    "17propiyonat", "17valerat", "17butirat", "21propiyonat", "pivalat", "fosfat", "dinatriyum", "kalsiyumu",
    "sodyumu", "potasyumu", "magnezyumu", "ester", "esteri", "hekzanoat", "kaproat", "sipionat", "kaprilat",
}
# TİTCK bazı kayıtlarda İngilizce ad kullanır (ör. "rocuronium bromide").
SALT_WORDS |= {
    "hydrochloride", "chloride", "bromide", "hydrobromide", "sodium", "potassium", "calcium", "magnesium", "sulfate",
    "sulphate", "mesylate", "mesilate", "besylate", "besilate", "maleate", "citrate", "tartrate", "bitartrate",
    "phosphate", "succinate", "acetate", "fumarate", "hemifumarate", "monohydrate", "dihydrate", "trihydrate",
    "hemihydrate", "anhydrous", "hyclate", "tosylate", "propionate", "dipropionate", "valerate", "furoate",
    "medoxomil", "cilexetil", "axetil", "xinafoate", "oxalate", "trometamol", "dietilamonyum", "dietilamin",
    "diethylamine", "diethylammonium", "epolamin", "epolamine", "kolin", "bazik", "dibazik", "monobazik",
}
CATIONS = {"sodyum", "potasyum", "kalsiyum", "magnezyum", "lityum", "cinko", "aluminyum", "amonyum", "gumus", "demir",
           "sodium", "potassium", "calcium", "magnesium", "lithium", "zinc", "aluminum", "ammonium", "silver", "iron"}


def is_fragment(ing: str) -> bool:
    """Virgülle ayrılmış "hcl", "dihidrat" gibi parçalar ayrı bileşen değildir."""
    ws = fold(ing).split()
    return bool(ws) and all(w in SALT_WORDS and w not in CATIONS for w in ws)


PHRASES = [(r"hidrojen karbonat", "bicarbonate"), (r"sodyum hidrojen", "sodyum")]
FORM_ROUTE = [
    ("ophthalmic", r"\bGOZ\b|OFTALM"),
    ("nasal", r"\bNAZAL\b|\bBURUN\b"),
    ("otic", r"\bKULAK\b"),
    ("vaginal", r"VAJINAL|OVUL"),
    ("rectal", r"REKTAL|SUPOZITUAR"),
    ("inhalation", r"INHALASYON|INHALER|NEBUL"),
    ("topical", r"\bKREM\b|\bPOMAD\b|\bJEL\b|\bLOSYON\b|\bMERHEM\b|DERMAL|\bKUTANOZ\b|\bSAMPUAN\b|\bTOPIKAL\b|"
                r"\bCILT\b|\bFLASTER\b|\bTRANSDERMAL\b|\bKOPUK\b"),
]


DOSE_UNITS = {"mg", "mcg", "g", "gr", "ml", "iu", "ui", "u", "mmol", "meq", "mikrogram", "miligram", "gram", "olarak",
              "esdeger", "esdegeri", "icerir", "iceren"}


def _forms(text: str):
    f = fold(text)
    for pat, rep in PHRASES:
        f = re.sub(pat, rep, f)
    # doz ifadeleri adın parçası değildir: "klavulanik asit 28 5 mg", "57mg"
    words = [w for w in f.split() if w and not re.match(r"^\d", w) and w not in DOSE_UNITS]
    if not words:
        return
    yield words
    nohyd = [w for w in words if w not in HYDRATE]
    if nohyd and nohyd != words:
        yield nohyd
    en = [ION_TR_EN.get(w, w) for w in nohyd]
    if en != nohyd:
        yield en
    core = [w for w in words if w not in SALT_WORDS]
    if core and core != words:
        yield core
    for ws in (words, core):
        if not ws:
            continue
        last = ws[-1]
        if len(last) > 4 and last.endswith("at") and last not in ("nitrat", "karbonat"):
            yield ws[:-1] + [last[:-2] + "ik", "asit"]
        if len(ws) >= 2 and ws[-1] == "asit" and ws[-2].endswith("ik"):
            yield ws[:-2] + [ws[-2][:-2] + "at"]
        if len(last) > 5 and last.endswith("ate"):  # İngilizce: clavulanate → clavulanic acid
            yield ws[:-1] + [last[:-3] + "ic", "acid"]


def variants(ing: str):
    """Bileşen adının denenecek biçimleri: önce parantez dışı, sonra parantez içi."""
    outside = re.sub(r"\([^)]*\)", " ", ing)
    inside = " ".join(re.findall(r"\(([^)]*)\)", ing))
    seen = set()
    for text in (outside, inside):
        for ws in _forms(text):
            v = " ".join(ws)
            if v not in seen:
                seen.add(v)
                yield v


def lev(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def fuzzy_atc(ing: str, atc: str):
    """Son çare (yalnızca tek bileşenli ürün): adı en çok 2 harf farklı VE ATC kodu birebir aynı olan kayıt."""
    if not atc or len(atc) < 7:
        return None
    cands = [d for d, a in atc_of.items() if atc in a and "(" not in name_of[d]]
    best = None
    for v in variants(ing):
        k = key(v)
        for d in cands:
            dist = lev(k, key(name_of[d]))
            if dist <= 2 and (best is None or dist < best[1]):
                best = (d, dist)
    return best[0] if best else None


def match(ing: str, route: str):
    for v in variants(ing):
        hits = by_key.get(key(v))
        if not hits:
            continue
        ids = {d for d, _ in hits}
        if route:
            routed = [d for d, r in hits if r == route]
            if routed:
                return routed[0], v
        base = [d for d, r in hits if r == ""]
        if base:
            return base[0], v
        if len(ids) == 1:
            return next(iter(ids)), v
        return sorted(ids)[0], v
    return None, None


_combo_cache = {}


def fuzzy_combo(ing: str, atc: str):
    """Kombinasyon ürünlerinde yazım hatası için daha sıkı son çare. Ürünün ATC kodu
    kombinasyon kodu olduğundan birebir karşılaştırılamaz; bu yüzden: ad en çok 1 harf
    farklı, aday adı en az 8 harf, 2 harf içinde başka hiçbir aday yok ve adayın bir ATC
    kodu ürünün ATC ana grubuyla (ilk 3 karakter) aynı. (2 harf toleransı ornidazol →
    tinidazol, izokonazol → tiokonazol gibi farklı ilaçları eşlediği için kullanılmaz.)"""
    if not atc or len(atc) < 3:
        return None
    ck = (ing, atc[:3])
    if ck in _combo_cache:
        return _combo_cache[ck]
    scored = []
    for v in variants(ing):
        k = key(v)
        if len(k) < 8:
            continue
        for d, name in name_of.items():
            if "(" in name:
                continue
            kn = key(name)
            if abs(len(kn) - len(k)) > 2:
                continue
            dist = lev(k, kn)
            if dist <= 2:
                scored.append((dist, d))
    result = None
    if scored:
        scored.sort()
        best_d, best = scored[0]
        rivals = {d for dist, d in scored if d != best}
        if best_d <= 1 and not rivals and any(c[:3] == atc[:3] for c in atc_of[best]):
            result = best
    _combo_cache[ck] = result
    return result


def split_ingredients(s: str):
    s = re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip()
    parts, depth, cur, i = [], 0, "", 0
    # Ondalık virgül ("28,5 mg") ayırıcı değildir.
    seps = re.compile(r"\s*(?:/|\+|;|,(?!\s*\d)|\s+ve\s+|\s+and\s+)\s*", re.I)
    while i < len(s):
        c = s[i]
        if c in "([":
            depth += 1
        elif c in ")]":
            depth = max(0, depth - 1)
        if depth == 0:
            m = seps.match(s, i)
            if m and m.end() > i:
                parts.append(cur)
                cur = ""
                i = m.end()
                continue
        cur += c
        i += 1
    parts.append(cur)
    return [p.strip(" .") for p in parts if p.strip(" .")]


FORM_WORDS = {
    "TABLET", "TABLETI", "FILM", "KAPLI", "KAPSUL", "KAPSULU", "SURUP", "SUSPANSIYON", "SUSPANSIYONU", "COZELTI",
    "COZELTISI", "ENJEKSIYONLUK", "ENJEKSIYON", "INFUZYON", "INFUZYONLUK", "FLAKON", "AMPUL", "KREM", "POMAD", "JEL",
    "DAMLA", "DAMLASI", "SPREY", "TOZ", "TOZU", "GRANUL", "SASE", "EFERVESAN", "SUPOZITUAR", "OVUL", "LOSYON",
    "INHALASYON", "INHALER", "NAZAL", "GOZ", "KULAK", "ORAL", "IV", "IM", "SC", "FORT", "RETARD", "XR", "SR",
    "MR", "CR", "LIYOFILIZE", "KONSANTRE", "EMULSIYON", "PASTIL", "MERHEM", "SAMPUAN", "FLASTER", "TRANSDERMAL",
    "VAJINAL", "REKTAL", "DISPERSIBL", "CIGNEME", "AGIZDA", "DAGILAN", "MODIFIYE", "SALIMLI", "UZATILMIS",
    "GECIKMELI", "ENTERIK", "STERIL", "KULLANIMA", "HAZIR", "ENJEKTOR", "KALEM", "IKS", "SOLUSYON", "SOLUSYONU",
    "BUKKAL", "DILALTI", "SUBLINGUAL", "SIVI", "MIKROSFER", "IMPLANT", "KUTANOZ", "TOPIKAL", "BIRLIKTE", "ICIN",
    "ICEREN", "MG", "MCG", "ML", "IU", "G",
}


def brand_of(product: str) -> str:
    raw = re.sub(r"\s+", " ", product.replace("\xa0", " ")).strip()
    toks = raw.split(" ")
    out = []
    for t in toks:
        tf = fold(t).upper()
        if not out and (re.match(r"^[%\d.,/]+$", t) or t == "%"):
            continue  # "% 0,4 LIDODEKS …" gibi baştaki oranlar
        if re.search(r"\d", t) or tf in FORM_WORDS or t.startswith("(") or t.endswith(","):
            if t.endswith(",") and not re.search(r"\d", t) and tf.rstrip(",") not in FORM_WORDS:
                out.append(t.rstrip(","))
            break
        out.append(t)
    name = " ".join(out).strip(" ,.-")
    return name or raw.split(",")[0]


# ------------------------------------------------------------------ okuma
wb = openpyxl.load_workbook(xlsx, read_only=True)
ws = wb.worksheets[0]
rows = ws.iter_rows(values_only=True)
next(rows)
header = [str(c or "").strip() for c in next(rows)]
col = {h: i for i, h in enumerate(header)}
i_name, i_ing, i_atc = col["ÜRÜN ADI"], col["ETKİN MADDE"], col["ATC KODU"]
i_susp = next(i for i, h in enumerate(header) if h.startswith("RUHSATI ASKIDA"))

groups = defaultdict(lambda: {"products": [], "unmatched": set()})
stats = defaultdict(int)
unmatched_counter = defaultdict(int)
atc_conflicts = []
fuzzy_log = []
for r in rows:
    if not r or not r[i_name] or not r[i_ing]:
        continue
    product = str(r[i_name]).strip()
    ing_field = str(r[i_ing]).strip()
    atc = str(r[i_atc] or "").replace("\xa0", "").strip()
    suspended = str(r[i_susp]).strip() not in ("0", "", "None")
    stats["ürün"] += 1
    stats["ruhsatı askıda"] += int(suspended)
    pf = fold(product).upper()
    route = next((rt for rt, pat in FORM_ROUTE if re.search(pat, pf)), "")
    ings = [x for x in split_ingredients(ing_field) if not is_fragment(x)]
    ids, unmatched = [], []
    for ing in ings:
        did, _how = match(ing, route)
        if did is None and len(ings) == 1:
            did = fuzzy_atc(ing, atc)
            if did is not None:
                stats["ad+ATC ile eşlenen"] += 1
                fuzzy_log.append((ing, atc, name_of[did]))
        elif did is None:
            did = fuzzy_combo(ing, atc)
            if did is not None:
                stats["ad+ATC ile eşlenen (kombinasyon)"] += 1
                fuzzy_log.append(("[kombinasyon] " + ing, atc, name_of[did]))
        if did is None:
            unmatched.append(ing)
            unmatched_counter[fold(ing)] += 1
        elif did not in ids:
            ids.append(did)
    if len(ings) == 1 and ids and atc and atc_of[ids[0]] and atc not in atc_of[ids[0]]:
        # ATC kodu farklı: aynı madde için farklı bir ATC alt grubu olabilir (ör. topikal / sistemik).
        if atc[:5] not in {c[:5] for c in atc_of[ids[0]]}:
            atc_conflicts.append((product, ing_field, atc, name_of[ids[0]], sorted(atc_of[ids[0]])))
    stats["tamamı eşlenen"] += int(not unmatched)
    stats["kısmen eşlenen"] += int(bool(unmatched) and bool(ids))
    stats["hiç eşlenmeyen"] += int(not ids)
    brand = brand_of(product)
    g = groups[(fold(brand), tuple(ids), tuple(sorted(fold(u) for u in unmatched)))]
    g["brand"] = brand
    g["ids"] = ids
    g["unmatched"] = unmatched
    g["products"].append(product)
    g["active"] = g.get("active", False) or not suspended

entries = []
for (_b, ids, _u), g in groups.items():
    if not ids and not g["unmatched"]:
        continue
    flags = 1 | (0 if g["active"] else 4)
    entries.append([g["brand"], list(ids), g["unmatched"], g["products"][0][:90], len(g["products"]), flags])

# ------------------------------------------------------------ RxNorm (ABD)
us_source = None
if rxnorm_path:
    rx = json.load(open(rxnorm_path, encoding="utf-8"))
    us_source = rx["source"]
    rx_to_ids = defaultdict(list)
    for did, rxcui in rx["ingredients"].items():
        rx_to_ids[rxcui].append(int(did))
    by_name = {(fold(e[0]), tuple(sorted(e[1]))): e for e in entries}
    for bn in rx["brands"].values():
        ids, missing = [], []
        for rxcui, in_name in bn.get("in", []):
            hit = rx_to_ids.get(rxcui)
            did = min(hit) if hit else match(in_name, "")[0]
            if did is None:
                missing.append(in_name)
            elif did not in ids:
                ids.append(did)
        if not ids and not missing:
            continue
        stats["ABD piyasa adı"] += 1
        stats["ABD tamamı eşlenen"] += int(not missing)
        k = (fold(bn["name"]), tuple(sorted(ids)))
        if k in by_name:
            by_name[k][5] |= 2
        else:
            e = [bn["name"], ids, missing, "", 0, 2]
            by_name[k] = e
            entries.append(e)
entries.sort(key=lambda e: (fold(e[0]), e[1]))

out = {
    "sources": {
        "tr": {
            "name": "TİTCK Ruhsatlı Beşeri Tıbbi Ürünler Listesi",
            "url": "https://www.titck.gov.tr/dinamikmodul/85",
            "date": list_date,
            "retrieved": dt.date.today().isoformat(),
        },
        **({"us": us_source} if us_source else {}),
    },
    "counts": {k: v for k, v in stats.items()},
    "brands": entries,
}
dest = os.path.join(ROOT, "src", "data", "brands.json")
with open(dest, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))

print("ürünler:", dict(stats))
print("piyasa adı girdisi:", len(entries), "→", dest, os.path.getsize(dest), "bayt")
if report_path:
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# En sık eşlenemeyen bileşenler (ürün sayısı)\n")
        for k, v in sorted(unmatched_counter.items(), key=lambda x: -x[1])[:400]:
            f.write(f"{v}\t{k}\n")
        f.write("\n# Ad benzerliği + birebir ATC ile eşlenenler\n")
        for x in sorted(set(fuzzy_log)):
            f.write("\t".join(x) + "\n")
        f.write("\n# ATC çelişkileri (tek bileşen)\n")
        for c in atc_conflicts:
            f.write("\t".join(map(str, c)) + "\n")
    print("rapor:", report_path, "| ATC çelişkisi:", len(atc_conflicts))
