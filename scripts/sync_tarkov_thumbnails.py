"""
Descargador idempotente de miniaturas oficiales reales de Escape from Tarkov
desde assets.tarkov.dev y mapeos BSG de sp-tarkov/server-csharp + TarkovTracker.
Genera cache/<categoria>/manifest.json para uso 100% offline.
"""
from __future__ import annotations

import concurrent.futures
import json
import os
import re
import sys
import threading
from typing import Any, Dict, List, Optional, Set, Tuple

import requests
from requests.adapters import HTTPAdapter

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from core.config import CACHE_DIR, DATA_DIR
from core.web_api import TTCWebAPI

SPT_RAW = "https://raw.githubusercontent.com/sp-tarkov/server-csharp/main/Libraries/SPTarkov.Server.Assets/SPT_Data"
TT_ITEMS_URL = "https://raw.githubusercontent.com/TarkovTracker/tarkovdata/master/items.en.json"
TT_QUESTS_URL = "https://raw.githubusercontent.com/TarkovTracker/tarkovdata/master/quests.json"

HEX24_RE = re.compile(r"^[0-9a-f]{24}$", re.IGNORECASE)

CURRENCY_MAP = {
    "rub": "5449016a4bdc2d6f028b456f",
    "rouble": "5449016a4bdc2d6f028b456f",
    "roubles": "5449016a4bdc2d6f028b456f",
    "eur": "569668774bdc2da2298b4568",
    "euro": "569668774bdc2da2298b4568",
    "euros": "569668774bdc2da2298b4568",
    "usd": "5696686a4bdc2da3298b456a",
    "dollar": "5696686a4bdc2da3298b456a",
    "dollars": "5696686a4bdc2da3298b456a",
    "gp": "5d235b4d86f7742e017bc88a",
    "gpcoin": "5d235b4d86f7742e017bc88a",
}

ACH_ALIAS_BSG: Dict[str, str] = {
    "usecyourhead": "65141b9859647d2cb3213ca2",
    "dormskingreshala": "65140c00b1c08b0feb216d50",
    "dormsking": "65140c00b1c08b0feb216d50",
    "tracksuitenjoyerkilla": "6514143d59647d2cb3213c93",
    "thestylishone": "6512f1e3be73cc7f07358ed5",
    "hammertimetagilla": "65140b55cf2f1c285e606414",
    "hammertime": "65140b55cf2f1c285e606414",
    "woodskepershturman": "65140bbec31fcb0e163577b9",
    "woodskeeper": "65140bbec31fcb0e163577b9",
    "woodskepershturman": "65140bbec31fcb0e163577b9",
    "woodskeepershturman": "65140bbec31fcb0e163577b9",
    "reservecommanderglukhar": "651415feb49e3253755f4b68",
    "noswornenemysanitar": "651411f1cf2f1c285e606423",
    "justbusinessthegoons": "6513f1feec10ff011f17c7ea",
    "lexosbosskaban": "651412b8c31fcb0e163577c5",
    "policebrutalitykollontay": "655b4a576689c676ce57acb6",
    "oldschoolpartisan": "66c328de9dc78468f4040f35",
    "isthislegalzryachiy": "6527d2e2c656a951ad1528c3",
    "dawnofaneweracollector": "664f1f8768508d74604bf556",
    "dawnofanewera": "664f1f8768508d74604bf556",
    "patientzeroinfectedlab": "670febed5ee0fc738a0965a4",
    "hammeroflightcultistcircle": "6514134eec10ff011f17cc26",
    "inferno": "66e01aca214f88109006a4b5",
    "thelightkeeper": "625d700cc48e6c62a440fab5",
}

FIR_KEYWORD_BSG: List[Tuple[str, str]] = [
    ("ms2000 marker", "5991b51486f77447b112d44f"),
    ("wi-fi camera", "5b4391a586f7745321235ab2"),
    ("wifi camera", "5b4391a586f7745321235ab2"),
    ("signal jammer", "5ac78a9b86f7741cca0bbd8d"),
    ("bear pmc dogtag", "59f32bb586f774757e1e8442"),
    ("usec pmc dogtag", "59f32c3b86f77472a31742f0"),
    ("pmc dogtag", "59f32c3b86f77472a31742f0"),
    ("dogtag", "59f32c3b86f77472a31742f0"),
    ("makarov pm", "5448bd6b4bdc2dfc2f8b4569"),
    ("m4a1", "5447a9cd4bdc2dbd208b4567"),
    ("golden neck chain", "5734758f24597738025ee253"),
    ("antique teapot", "590de52486f774226a0c2402"),
    ("antique vase", "590de4a286f77423d9312a32"),
    ("rolex", "59faf7ca86f7740dbe19f6c2"),
    ("iskra", "590c5d4b86f774784e1b9c45"),
    ("salewa", "544fb45d4bdc2dee738b4568"),
    ("morphine", "544fb3f34bdc2d03748b456a"),
    ("flash drive", "590c621186f774138d11ea29"),
    ("graphics card", "57347ca924597744596b4e71"),
    ("ledx", "5c0530ee86f774697952d952"),
]


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def clean_item_query(s: str) -> str:
    t = (s or "").strip().lower()
    t = re.sub(r"\([^)]*\)", " ", t)
    t = re.sub(r"^(\d+x\s+|\d+\s+)", "", t)
    t = re.sub(r"\bfound in raid\b", " ", t)
    t = re.sub(r"\b(a|an|the|any|piece of|pair of|set of)\b\s+", "", t)
    return re.sub(r"\s+", " ", t).strip()


def tokenize(s: str) -> Set[str]:
    cleaned = re.sub(r"[^a-z0-9.]+", " ", (s or "").lower())
    stop = {"a", "an", "the", "any", "of", "and", "in", "raid", "found", "mm"}
    return {tok for tok in cleaned.split() if tok and tok not in stop}


def best_jaccard_match(query: str, index_tokens: List[Tuple[Set[str], str]], min_score: float = 0.72) -> Optional[str]:
    qtok = tokenize(query)
    if len(qtok) < 2:
        return None
    best_id = None
    best_score = 0.0
    for ctok, bsg_id in index_tokens:
        if not ctok:
            continue
        inter = len(qtok & ctok)
        if inter == 0:
            continue
        union = len(qtok | ctok)
        score = inter / union
        if score > best_score:
            best_score = score
            best_id = bsg_id
    return best_id if best_score >= min_score else None


def make_session() -> requests.Session:
    s = requests.Session()
    adapter = HTTPAdapter(pool_connections=32, pool_maxsize=32, max_retries=1)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    s.headers.update({"User-Agent": "TarkovScope-AssetSync/2.2"})
    return s


def download_first_ok(session: requests.Session, urls: List[str], dest_base: str) -> Optional[str]:
    for u in urls:
        ext = ".png" if u.endswith(".png") else ".webp"
        dest = dest_base + ext
        if os.path.isfile(dest) and os.path.getsize(dest) > 200:
            return os.path.basename(dest)
    for u in urls:
        ext = ".png" if u.endswith(".png") else ".webp"
        dest = dest_base + ext
        try:
            r = session.get(u, timeout=12)
            if r.status_code == 200 and len(r.content) > 200:
                tmp = dest + ".tmp"
                with open(tmp, "wb") as f:
                    f.write(r.content)
                os.replace(tmp, dest)
                return os.path.basename(dest)
        except Exception:
            continue
    return None


def main() -> None:
    session = make_session()
    print("[1/4] Descargando índices BSG (SPT server-csharp + TarkovTracker)...")
    en_data = session.get(f"{SPT_RAW}/database/locales/global/en.json", timeout=30).json()
    ach_tpl = session.get(f"{SPT_RAW}/database/templates/achievements.json", timeout=30).json()
    quest_tpl = session.get(f"{SPT_RAW}/database/templates/quests.json", timeout=30).json()
    tt_items = session.get(TT_ITEMS_URL, timeout=30).json()
    tt_quests = session.get(TT_QUESTS_URL, timeout=30).json()

    item_by_norm: Dict[str, str] = {}
    item_tokens: List[Tuple[Set[str], str]] = []
    quest_by_norm: Dict[str, str] = {}
    ach_by_norm: Dict[str, str] = {}

    ach_img_map: Dict[str, str] = {}
    for a in ach_tpl:
        if isinstance(a, dict) and a.get("id"):
            img_u = str(a.get("imageUrl") or "").strip()
            if img_u:
                ach_img_map[str(a["id"]).lower()] = img_u.split("/")[-1]
    ach_ids: Set[str] = set(ach_img_map.keys()) | {
        str(a.get("id", "")).lower() for a in ach_tpl if isinstance(a, dict) and a.get("id")
    }
    quest_ids: Set[str] = set()
    if isinstance(quest_tpl, dict):
        quest_ids = {str(k).lower() for k in quest_tpl.keys()}
    elif isinstance(quest_tpl, list):
        quest_ids = {str(q.get("_id") or q.get("id") or "").lower() for q in quest_tpl if isinstance(q, dict)}

    for k, v in en_data.items():
        if not isinstance(v, str) or not v.strip():
            continue
        if k.endswith(" Name") or k.endswith(" ShortName"):
            bid = k.rsplit(" ", 1)[0].strip().lower()
            if HEX24_RE.match(bid):
                nk = norm(v)
                if nk and nk not in item_by_norm:
                    item_by_norm[nk] = bid
                if k.endswith(" Name"):
                    tk = tokenize(v)
                    if tk:
                        item_tokens.append((tk, bid))
        elif k.endswith(" name"):
            bid = k.rsplit(" ", 1)[0].strip().lower()
            if HEX24_RE.match(bid):
                nk = norm(v)
                if nk:
                    if bid in ach_ids and nk not in ach_by_norm:
                        ach_by_norm[nk] = bid
                    if bid in quest_ids and nk not in quest_by_norm:
                        quest_by_norm[nk] = bid
                    # También guardar en mapa general para logros que no estén en ach_ids
                    if bid not in quest_ids and nk not in ach_by_norm:
                        ach_by_norm[nk] = bid
                    if bid not in ach_ids and nk not in quest_by_norm:
                        quest_by_norm[nk] = bid

    for bid, info in tt_items.items():
        if isinstance(info, dict) and HEX24_RE.match(bid):
            for fld in ("name", "shortName"):
                val = info.get(fld, "")
                nk = norm(val)
                if nk and nk not in item_by_norm:
                    item_by_norm[nk] = bid.lower()
            if info.get("name"):
                tk = tokenize(info["name"])
                if tk:
                    item_tokens.append((tk, bid.lower()))

    for q in tt_quests:
        if isinstance(q, dict) and HEX24_RE.match(str(q.get("gameId", ""))):
            gid = str(q["gameId"]).lower()
            for t in (q.get("title", ""), (q.get("locales") or {}).get("en", "")):
                nk = norm(t)
                if nk and nk not in quest_by_norm:
                    quest_by_norm[nk] = gid

    api = TTCWebAPI()
    lock = threading.Lock()

    def process_tasks(subdir: str, jobs: List[Tuple[List[str], str, List[str]]]) -> Tuple[int, int, int]:
        out_dir = os.path.join(CACHE_DIR, subdir)
        os.makedirs(out_dir, exist_ok=True)
        manifest_path = os.path.join(out_dir, "manifest.json")
        manifest: Dict[str, str] = {}
        if os.path.isfile(manifest_path):
            try:
                with open(manifest_path, "r", encoding="utf-8") as mf:
                    manifest = json.load(mf)
            except Exception:
                manifest = {}

        matched = len(jobs)
        downloaded = 0

        def worker(job: Tuple[List[str], str, List[str]]) -> None:
            nonlocal downloaded
            keys, file_stem, urls = job
            dest_base = os.path.join(out_dir, file_stem)
            fn = download_first_ok(session, urls, dest_base)
            if fn:
                with lock:
                    downloaded += 1
                    for kk in keys:
                        if kk:
                            manifest[kk] = fn

        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
            ex.map(worker, jobs)

        with open(manifest_path, "w", encoding="utf-8") as mf:
            json.dump(manifest, mf, ensure_ascii=False, indent=2)
        return matched, downloaded, len(manifest)

    # ---- 1. ACHIEVEMENTS ----
    print("[2/4] Sincronizando miniaturas de Achievements, Quests y Munición...")
    achs = api.get_pmc_systems_data().get("achievements", [])
    ach_jobs: List[Tuple[List[str], str, List[str]]] = []
    for a in achs:
        raw_nm = a.get("name", "")
        nk = norm(raw_nm)
        stripped_pve = re.sub(r"\s*\((PVE\s*ZONE|PvE)\)\s*", "", raw_nm, flags=re.IGNORECASE)
        nk_noparen = norm(re.sub(r"\([^)]*\)", "", stripped_pve))
        nk_pve = norm(stripped_pve)
        bid = (
            ach_by_norm.get(nk)
            or ach_by_norm.get(nk_pve)
            or ach_by_norm.get(nk_noparen)
            or ACH_ALIAS_BSG.get(nk)
            or ACH_ALIAS_BSG.get(nk_pve)
            or ACH_ALIAS_BSG.get(nk_noparen)
        )
        if bid:
            urls = [
                f"https://assets.tarkov.dev/achievement-{bid}-icon.webp",
                f"https://assets.tarkov.dev/{bid}.webp",
                f"{SPT_RAW}/images/achievement/{bid}.png",
            ]
            if bid in ach_img_map:
                urls.append(f"{SPT_RAW}/images/achievement/{ach_img_map[bid]}")
            ach_jobs.append(([str(a["id"]), nk, nk_pve], bid, urls))
    m_cnt, d_cnt, _ = process_tasks("achievements", ach_jobs)
    print(f"  Achievements: {d_cnt}/{len(achs)} descargados (mapeados={m_cnt})")

    # Fallbacks auténticos de BSG/Tarkov para categorías sin coincidencia 1:1
    fallback_downloads = [
        ("achievements", "_default_common", [f"{SPT_RAW}/images/achievement/Standard_2.png"]),
        ("achievements", "_default_rare", [f"{SPT_RAW}/images/achievement/Rare_29.png"]),
        ("achievements", "_default_legendary", [f"{SPT_RAW}/images/achievement/Legendary_19.png"]),
        ("ammo", "_default_ammo", ["https://assets.tarkov.dev/54527a984bdc2d4e668b4567-icon.webp"]),
        ("mods", "_default_mod", ["https://assets.tarkov.dev/5c1cd46f2e22164bef5cfedb-icon.webp"]),
        ("items", "_default_item", ["https://assets.tarkov.dev/590c657e86f77412b013051d-icon.webp"]),
        ("quests", "625d700cc48e6c62a440fab5", ["https://assets.tarkov.dev/625d700cc48e6c62a440fab5.webp"]),
    ]
    for subdir, stem, urls in fallback_downloads:
        dest_dir = os.path.join(CACHE_DIR, subdir)
        os.makedirs(dest_dir, exist_ok=True)
        download_first_ok(session, urls, os.path.join(dest_dir, stem))

    # ---- 2. QUESTS ----
    with open(os.path.join(DATA_DIR, "wiki_quests_459.json"), "r", encoding="utf-8") as f:
        wqs = json.load(f)
    q_jobs: List[Tuple[List[str], str, List[str]]] = []
    for q in wqs:
        title = q.get("title", "")
        nk = norm(title)
        bid = (
            quest_by_norm.get(nk)
            or quest_by_norm.get(nk + "part1")
            or quest_by_norm.get(nk + "parti")
            or quest_by_norm.get(nk.replace("part", ""))
        )
        if not bid:
            for qk, qbid in quest_by_norm.items():
                if len(nk) >= 6 and qk.startswith(nk + "part"):
                    bid = qbid
                    break
        if bid:
            q_jobs.append(([str(q["id"]), nk], bid, [f"https://assets.tarkov.dev/{bid}.webp"]))
    m_cnt, d_cnt, _ = process_tasks("quests", q_jobs)
    print(f"  Quests:       {d_cnt}/{len(wqs)} descargados (mapeados={m_cnt})")

    # ---- 3. AMMO ----
    ammos = api.get_ballistics_data().get("ammunition", [])
    ammo_jobs: List[Tuple[List[str], str, List[str]]] = []
    for a in ammos:
        name = a.get("name", "")
        sname = a.get("short_name", "")
        base = name.replace("mmR", "mm R").replace(" Tracer", "").strip()
        cands = [
            name, sname, base, base + " gs", base + " gzh", base + " ps", base + " pt",
            name.replace("mm ", " "), sname.replace("Tracer", "").strip(),
        ]
        bid = None
        for cand in cands:
            bid = item_by_norm.get(norm(cand))
            if bid:
                break
        if not bid:
            bid = best_jaccard_match(base, item_tokens, min_score=0.60)
        if bid:
            ammo_jobs.append(([str(a["id"]), norm(name)], bid, [f"https://assets.tarkov.dev/{bid}-icon.webp"]))
    m_cnt, d_cnt, _ = process_tasks("ammo", ammo_jobs)
    print(f"  Ammunition:   {d_cnt}/{len(ammos)} descargados (mapeados={m_cnt})")

    # ---- 4. FIR ITEMS ----
    print("[3/4] Sincronizando miniaturas de Items FiR y Weapon Mods...")
    fir_items = api.get_hideout_and_flea_data().get("fir_items", [])
    item_jobs: List[Tuple[List[str], str, List[str]]] = []
    for it in fir_items:
        raw_name = it.get("item_name", "")
        nk_raw = norm(raw_name)
        cleaned = clean_item_query(raw_name)
        singular = cleaned[:-1] if cleaned.endswith("s") and len(cleaned) > 4 else cleaned
        bid = None
        low_full = raw_name.lower()
        for kw, kbid in FIR_KEYWORD_BSG:
            if kw in low_full:
                bid = kbid
                break
        low_toks = re.findall(r"[a-z]+", cleaned)
        if not bid and any(t in CURRENCY_MAP for t in low_toks) and any(ch.isdigit() for ch in raw_name):
            for t in low_toks:
                if t in CURRENCY_MAP:
                    bid = CURRENCY_MAP[t]
                    break
        if not bid:
            for cand in (raw_name, cleaned, singular, cleaned.replace("assault rifle", "").strip()):
                bid = item_by_norm.get(norm(cand))
                if bid:
                    break
        if not bid:
            bid = best_jaccard_match(singular or raw_name, item_tokens, min_score=0.65)
        if bid:
            item_jobs.append(([nk_raw, norm(cleaned)], bid, [f"https://assets.tarkov.dev/{bid}-icon.webp"]))
    m_cnt, d_cnt, _ = process_tasks("items", item_jobs)
    print(f"  FiR Items:    {d_cnt}/{len(fir_items)} descargados (mapeados={m_cnt})")

    # ---- 5. WEAPON MODS ----
    with open(os.path.join(DATA_DIR, "weapon_mods_wiki.json"), "r", encoding="utf-8") as f:
        mods = json.load(f)
    mod_jobs: List[Tuple[List[str], str, List[str]]] = []
    for m in mods:
        name = m.get("name", "")
        nk = norm(name)
        bid = item_by_norm.get(nk) or best_jaccard_match(name, item_tokens, min_score=0.72)
        if bid:
            mod_jobs.append(([str(m.get("id", "")), nk], bid, [f"https://assets.tarkov.dev/{bid}-icon.webp"]))
    m_cnt, d_cnt, _ = process_tasks("mods", mod_jobs)
    print(f"  Weapon Mods:  {d_cnt}/{len(mods)} descargados (mapeados={m_cnt})")
    print("[4/4] Pipeline de miniaturas finalizado.")


if __name__ == "__main__":
    main()
