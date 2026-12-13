"""T7.6b：用 EDGAR 核對新期間事件的公開日（date_rule 第 3 節第 1 層）。

    python analysis/v4/sec/edgar_dates.py → sec/edgar_hits.csv

每筆事件：
1. 用 submissions 列出窗口 [UMD event_date − 30 天, announcement_date + 3 天] 內的 8-K、6-K、10-Q、10-K、20-F、40-F（含 /A）。
   EDGAR 全文檢索會漏掉用詞不同的申報（例如 RRD 2021-12-27 的 8-K 寫 "systems intrusion"），所以逐份讀全文。
2. 讀主文件；8-K／6-K 另讀 EX-99 附件。
3. 找含資安關鍵字、且描述已發生事件（experienced、identified、detected 等）的句子；8-K／6-K 只要有資安關鍵字就列出。
4. acceptanceDateTime 換成美東時間，供 16:00 判定。
命中只是候選，由人工判讀後才改 dates_Y.py。只讀申報文字，不碰任何報酬資料。
"""
import csv
import html
import re
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sec_lib import get, in_period_events, submissions, to_et, write_csv  # noqa: E402

FORMS = {"8-K", "8-K/A", "6-K", "6-K/A", "10-Q", "10-Q/A", "10-K", "10-K/A", "20-F", "40-F"}
CURRENT = {"8-K", "8-K/A", "6-K", "6-K/A"}
KEY = re.compile(r"ransomware|cyber|intrusion|unauthori[sz]ed (?:access|party|third|actor)|security incident|"
                 r"data breach|malware|threat actor|hack(?:er|ed|ing)|network outage|systems? outage|"
                 r"encrypt(?:ed|ion) (?:of )?(?:certain|some|its|our)|extortion|DDoS|denial[- ]of[- ]service", re.I)
PAST = re.compile(r"\b(?:experienced|identified|detected|discovered|became aware|was the (?:target|victim)|"
                  r"was subject|were subject|has been|had been|announced|determined|occurred|impacted|affected|"
                  r"disrupted|suffered|attack on|incident on|incident that|incident in which)\b", re.I)


def text_of(url):
    try:
        raw = get(url, binary=True).decode("utf-8", "ignore")
    except OSError:
        return ""
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


def snippets(text, current):
    out = []
    for s in re.split(r"(?<=[.;])\s+", text):
        if KEY.search(s) and (current or PAST.search(s)) and len(s) < 1500:
            if re.search(r"\b(?:may|could|might|would)\b", s) and not PAST.search(s):
                continue  # 風險因素式的假設語句
            out.append(s.strip()[:400])
        if len(out) >= 3:
            break
    return out


def docs(cik, acc, primary, form):
    base = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/"
    urls = [base + primary]
    if form in CURRENT:
        try:
            idx = get(base + "index.json")["directory"]["item"]
            urls += [base + i["name"] for i in idx
                     if re.search(r"ex-?99|ex99|dex99", i["name"], re.I) and i["name"].lower().endswith((".htm", ".html", ".txt"))
                     and base + i["name"] not in urls]
        except (OSError, KeyError, ValueError):
            pass
    return urls


def main():
    cik = {r["symbol"]: r["cik"] for r in csv.DictReader((HERE / "cik_v4.csv").open(encoding="utf-8-sig"))}
    events = in_period_events()
    out, done = [], 0
    for y, e in events:
        c = cik[e["symbol"]]
        lo = (date.fromisoformat(min(e["umd_event_date"], e["announcement_date"])) - timedelta(days=30)).isoformat()
        hi = (date.fromisoformat(e["announcement_date"]) + timedelta(days=3)).isoformat()
        _, rows = submissions(c)
        base = {k: e[k] for k in ("slug", "symbol", "event_type", "umd_event_date", "announcement_date",
                                  "first_source_type", "date_status")}
        n = 0
        for r in rows:
            if r["form"] in FORMS and lo <= r["filingDate"] <= hi:
                for u in docs(c, r["accessionNumber"], r["primaryDocument"], r["form"]):
                    sn = snippets(text_of(u), r["form"] in CURRENT)
                    if sn:
                        d, t = to_et(r["acceptanceDateTime"])
                        out.append({"year": y, **base, "form": r["form"], "filing_date": r["filingDate"],
                                    "accept_et_date": d, "accept_et_time": t, "url": u,
                                    "snippet": " || ".join(sn)})
                        n += 1
                        break
        done += 1
        if done % 25 == 0:
            print(done, "/", len(events), flush=True)
    write_csv(HERE / "edgar_hits.csv", out)
    print("events", len(events), "with hits", len({o["slug"] for o in out}), "hit rows", len(out))


if __name__ == "__main__":
    main()
