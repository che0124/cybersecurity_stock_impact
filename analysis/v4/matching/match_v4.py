"""T1.1–T1.3：抽樣框、自動名稱比對、以 main 樣本驗證比對器召回率。

代號清單來源：Nasdaq Trader Symbol Directory（nasdaqlisted.txt、otherlisted.txt，現行上市清單，
存在 analysis/v4/.cache/）。只保留 Nasdaq、NYSE、NYSE American 的非 ETF、非測試證券。
限制：只含現行上市公司，事件後才下市或被併購者會漏掉（存續偏差，於報告中揭露）。

    python analysis/v4/matching/match_v4.py --year 2024
輸出：matching/frame_<year>.csv、matching/candidates_<year>.csv、matching/recall_main.md
"""
import argparse
import csv
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import CACHE, OPIMPACT, ROOT, US, load_new_export, write_csv  # noqa: E402

SEED = 20261212
SUFFIX = {"inc", "incorporated", "corp", "corporation", "co", "company", "companies", "ltd", "limited", "plc",
          "llc", "lp", "holdings", "holding", "group", "the", "sa", "ag", "nv", "se", "spa", "asa", "ab", "oyj",
          "bv", "kk", "de", "cv", "sab", "na", "of", "and", "international", "intl", "global", "worldwide",
          "technologies", "technology", "systems", "services", "solutions", "enterprises", "industries"}
CUT = re.compile(r"\s+(-|common stock|class [a-z]\b|ordinary shares?|american depositary|american depository|"
                 r"depositary shares?|warrants?|units?|rights?|\d|series [a-z]|preferred|subordinate|"
                 r"capital stock|shares of beneficial|beneficial interest|new york registry|sponsored ads|ads\b)",
                 re.I)
SKIP = re.compile(r"warrant|\bunits?\b|\bright(s)?\b|preferred|notes? due|debentures|%|depositary shares, each "
                  r"representing a 1/", re.I)
EXCHANGES = {"N": "NYSE", "A": "NYSE American"}


MOJIBAKE = {"Ã¢â‚¬â„¢": "'", "Ã¢â‚¬Ëœ": "'", "Ã¢â‚¬Å“": '"', "Ã¢â‚¬\x9d": '"', "Ã¢â‚¬â€œ": "-", "Ã¢â‚¬â€\x9d": "-",
            "â€™": "'", "â€˜": "'", "â€œ": '"', "â€\x9d": '"', "â€“": "-", "â€”": "-"}


def norm_tokens(text):
    for bad, good in MOJIBAKE.items():
        text = text.replace(bad, good)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower().replace("&", " and ")
    text = re.sub(r"[.'’`]", "", text)
    return [t for t in re.sub(r"[^a-z0-9]+", " ", text).split()]


def core(tokens):
    return [t for t in tokens if t not in SUFFIX]


def load_issuers():
    issuers = []
    with (CACHE / "nasdaqlisted.txt").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="|"):
            if r["Symbol"].startswith("File Creation") or r["ETF"] == "Y" or r["Test Issue"] == "Y":
                continue
            issuers.append((r["Symbol"], r["Security Name"], "Nasdaq"))
    with (CACHE / "otherlisted.txt").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="|"):
            if r["ACT Symbol"].startswith("File Creation") or r["ETF"] == "Y" or r["Test Issue"] == "Y":
                continue
            if r["Exchange"] in EXCHANGES:
                issuers.append((r["ACT Symbol"], r["Security Name"], EXCHANGES[r["Exchange"]]))
    out = {}
    for sym, sec, exch in issuers:
        if SKIP.search(sec):
            continue
        name = CUT.split(sec, maxsplit=1)[0].strip(" ,")
        toks = core(norm_tokens(re.sub(r"\([^)]*\)", " ", name)))
        if not toks:
            continue
        key = " ".join(toks)
        out.setdefault(key, []).append({"symbol": sym, "issuer_name": name, "exchange": exch,
                                        "via": "", "alias_source": "listing"})
    return out


def variants(org):
    parts = {org}
    for m in re.findall(r"\(([^)]*)\)", org):
        parts.add(m)
    parts.add(re.sub(r"\([^)]*\)", " ", org))
    for sep in ("/", ";", ",", " via ", " and its ", " subsidiary of ", " owned by "):
        for p in list(parts):
            parts.update(p.split(sep))
    return {" ".join(core(norm_tokens(p))) for p in parts} - {""}


def ngrams(text, nmax=6):
    toks = text.split()
    return {" ".join(toks[i:i + n]) for n in range(1, nmax + 1) for i in range(len(toks) - n + 1)}


def strong(key):
    toks = key.split()
    return len(toks) >= 2 or len(toks[0]) >= 5


class Matcher:
    """名稱比對。issuers：正規化名稱 → 代號列表；aliases：子公司或品牌正規化名稱 → 代號列表。"""

    def __init__(self, issuers, aliases=None):
        self.issuers = issuers
        self.aliases = aliases or {}
        self.prefix = {}
        for key in issuers:
            toks = key.split()
            for k in range(1, len(toks)):
                pre = " ".join(toks[:k])
                if strong(pre):
                    self.prefix.setdefault(pre, set()).add(key)

    def match(self, rec):
        """回傳 [(basis, key, entry)]。
        exact：名稱變體與發行人名稱相同；prefix：名稱變體是發行人名稱的開頭（如 Digital Realty → Digital Realty Trust）；
        org：組織名稱含發行人名稱；desc：描述含兩個字以上的發行人名稱；alias_exact／alias_org：子公司或品牌名稱。"""
        out = {}
        vs = variants(rec["organization"])
        org_grams = ngrams(" ".join(core(norm_tokens(rec["organization"]))))
        desc_grams = ngrams(" ".join(core(norm_tokens(rec.get("description", "")))))

        def add(basis, key, table):
            for e in table[key]:
                out.setdefault((e["symbol"], basis), (basis, key, e))

        for v in vs:
            if v in self.issuers:
                add("exact", v, self.issuers)
            for key in self.prefix.get(v, ()):
                add("prefix", key, self.issuers)
            if v in self.aliases:
                add("alias_exact", v, self.aliases)
        for g in org_grams:
            if g in self.issuers and strong(g):
                add("org", g, self.issuers)
            if g in self.aliases and len(g.split()) >= 2:
                add("alias_org", g, self.aliases)
        for g in desc_grams:
            if g in self.issuers and len(g.split()) >= 2:
                add("desc", g, self.issuers)
        # 同一代號只保留最強的依據
        rank = ["exact", "alias_exact", "prefix", "org", "alias_org", "desc"]
        best = {}
        for (sym, basis), v in out.items():
            if sym not in best or rank.index(basis) < rank.index(best[sym][0]):
                best[sym] = v
        return list(best.values())


def load_wikidata_aliases():
    """Wikidata：在 NYSE／Nasdaq／NYSE American 有代號的母公司，其子公司（P355／P749）、所有者（P127）、品牌（P1716）。"""
    aliases = {}
    path = CACHE / "wikidata_subs.csv"
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key = " ".join(core(norm_tokens(re.sub(r"\([^)]*\)", " ", r["subLabel"] or ""))))
            if not r["ticker"] or not key or re.fullmatch(r"q\d+", key):
                continue
            exch = {"New York Stock Exchange": "NYSE", "Nasdaq": "Nasdaq", "NASDAQ": "Nasdaq",
                    "NYSE American": "NYSE American"}.get(r["exLabel"], r["exLabel"])
            entry = {"symbol": r["ticker"], "issuer_name": r["parentLabel"], "exchange": exch,
                     "via": r["subLabel"], "alias_source": "wikidata"}
            if entry not in aliases.setdefault(key, []):
                aliases[key].append(entry)
    return aliases


def load_hist_aliases(current_symbols):
    """Wikidata：曾在 NYSE／Nasdaq／NYSE American 上市、但代號不在現行清單的公司（已下市、被併購或改代號）。
    來源 .cache/wikidata_listed_hist.csv（P414 交易所陳述，含 P249 代號、P580/P582 起訖）。涵蓋不完整，
    只用來補召回；事件當時是否上市一律人工查核。2026-12-12 加入（Phase 7 開始前，適用所有年份）。"""
    aliases = {}
    path = CACHE / "wikidata_listed_hist.csv"
    exch_map = {"New York Stock Exchange": "NYSE", "Nasdaq": "Nasdaq", "NYSE American": "NYSE American"}
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not r["ticker"] or r["ticker"] in current_symbols:
                continue
            key = " ".join(core(norm_tokens(re.sub(r"\([^)]*\)", " ", r["coLabel"] or ""))))
            if not key or re.fullmatch(r"q\d+", key):
                continue
            entry = {"symbol": r["ticker"], "issuer_name": r["coLabel"], "exchange": exch_map.get(r["exLabel"], r["exLabel"]),
                     "via": f"hist {r['start'][:10]}~{r['end'][:10]}", "alias_source": "wikidata_hist"}
            if entry not in aliases.setdefault(key, []):
                aliases[key].append(entry)
    return aliases


def load_main_aliases():
    """main 上市比對表中已納入事件的組織名稱 → 代號（只用於正式比對，不用於召回率測試，避免循環）。"""
    aliases = {}
    for r in csv.DictReader((ROOT / "data" / "listing_review.csv").open(encoding="utf-8-sig")):
        if not r["analysis_status"].startswith("included") or not r["candidate_symbols"]:
            continue
        for v in variants(r["organization"]):
            if strong(v):
                for sym in r["candidate_symbols"].split("|"):
                    entry = {"symbol": sym.strip(), "issuer_name": r["issuer_names"].strip('"'),
                             "exchange": "", "via": r["organization"], "alias_source": "main_review"}
                    if entry not in aliases.setdefault(v, []):
                        aliases[v].append(entry)
    return aliases


def frame(new, year):
    recs = [r for r in new.values() if r["event_date"][:4] == str(year)]
    op = sorted((r for r in recs if r["event_type"] in OPIMPACT), key=lambda r: r["slug"])
    exp = sorted((r for r in recs if r["event_type"] == "Exploitive"), key=lambda r: r["slug"])
    exp_s = random.Random(SEED + year).sample(exp, min(len(op), len(exp)))
    rows = []
    for r in op + sorted(exp_s, key=lambda r: r["slug"]):
        rows.append({"slug": r["slug"], "event_date": r["event_date"], "organization": r["organization"],
                     "country": r["country"], "industry": r["industry"], "event_type": r["event_type"],
                     "frame_group": "opimpact_all" if r["event_type"] in OPIMPACT else "exploitive_sample",
                     "us": int(r["country"] == US)})
    return rows, len(op), len(exp)


def recall_on_main(new, matcher):
    """main 已納入的事件中，比對器是否產生與 main 相同代號的候選（不用 main 的別名，避免循環）。"""
    events = [e for e in csv.DictReader((ROOT / "data" / "events.csv").open(encoding="utf-8-sig"))
              if e["analysis_status"].startswith("included")]
    current = {e["symbol"] for lst in matcher.issuers.values() for e in lst}
    res, misses = Counter(), []
    for e in events:
        if e["symbol"] not in current:
            res["symbol_not_in_current_list"] += 1
            continue
        found = matcher.match(new[e["source_slug"]])
        res["candidates_total"] += len(found)
        basis = [b for b, _, x in found if x["symbol"] == e["symbol"]]
        if basis:
            res["hit"] += 1
            res["hit_" + basis[0]] += 1
        else:
            res["miss"] += 1
            misses.append((e["symbol"], new[e["source_slug"]]["organization"][:60]))
    return res, len(events), misses


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024)
    args = ap.parse_args()
    new = load_new_export()
    issuers = load_issuers()
    wiki = load_wikidata_aliases()
    main_alias = load_main_aliases()
    print("issuer keys", len(issuers), "wikidata alias keys", len(wiki), "main alias keys", len(main_alias))

    lines = ["# 比對器召回率（main 已納入事件；不使用 main 的別名）", "",
             f"- 代號清單：現行 Nasdaq／NYSE／NYSE American 非 ETF 證券，正規化名稱 {len(issuers)} 個。",
             f"- 子公司／品牌別名：Wikidata {len(wiki)} 個名稱。"]
    for label, m in [("只用上市名稱", Matcher(issuers)), ("上市名稱 + Wikidata 別名", Matcher(issuers, wiki))]:
        res, n, misses = recall_on_main(new, m)
        ev = res["hit"] + res["miss"]
        lines += ["", f"## {label}", "",
                  f"- main 已納入 {n} 筆；代號不在現行清單 {res['symbol_not_in_current_list']} 筆（已下市、改名或 OTC）。",
                  f"- 可評估 {ev} 筆：命中 {res['hit']}，未命中 {res['miss']}，召回率 {res['hit'] / max(1, ev):.2f}。",
                  "- 命中依據：" + "、".join(f"{b} {res['hit_' + b]}" for b in
                                           ["exact", "alias_exact", "prefix", "org", "alias_org", "desc"]),
                  f"- 每筆平均候選數 {res['candidates_total'] / max(1, ev):.1f}。"]
    lines += ["", "## 未命中（上市名稱 + Wikidata 別名；代號、UMD 組織名稱）", ""] + [f"- {s_}：{o}" for s_, o in misses]
    (HERE / "recall_main.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(l for l in lines if not l.startswith("- ") or "召回率" in l or "依據" in l or "候選數" in l))

    aliases = {k: list(v) for k, v in wiki.items()}
    for k, v in main_alias.items():
        aliases.setdefault(k, []).extend(x for x in v if x not in aliases[k])
    current = {e["symbol"] for lst in issuers.values() for e in lst}
    for k, v in load_hist_aliases(current).items():
        aliases.setdefault(k, []).extend(x for x in v if x not in aliases[k])
    matcher = Matcher(issuers, aliases)
    rows, n_op, n_exp = frame(new, args.year)
    write_csv(HERE / f"frame_{args.year}.csv", rows)
    cands = []
    for r in rows:
        for basis, key, x in sorted(matcher.match(new[r["slug"]]), key=lambda t: (t[0], t[2]["symbol"])):
            cands.append({**{k: r[k] for k in ("slug", "event_date", "organization", "country",
                                                   "event_type", "frame_group")},
                          "basis": basis, "match_key": key, **x})
    fields = ["slug", "event_date", "organization", "country", "event_type", "frame_group", "basis",
              "match_key", "symbol", "issuer_name", "exchange", "via", "alias_source"]
    write_csv(HERE / f"candidates_{args.year}.csv", cands, fields)
    with_c = {c["slug"] for c in cands}
    print(f"frame {args.year}: opimpact {n_op}, exploitive pool {n_exp}, sampled {len(rows) - n_op}")
    print(f"records with candidates {len(with_c)} / {len(rows)}; candidate rows {len(cands)}")
    print(Counter((c["frame_group"], c["basis"]) for c in cands))
    print(Counter((r["frame_group"], r["us"], r["slug"] in with_c) for r in rows))


if __name__ == "__main__":
    main()
