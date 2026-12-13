"""T7.6：SEC EDGAR 共用工具。

- 聯絡字串從 analysis/v4/.env 的 SEC_USER_AGENT 讀取（.env 已被 .gitignore 排除）；沒有設定就停止，不用預設值。
- 每秒最多 5 次請求（SEC 上限 10 次）。
- 原始回應快取在 analysis/v4/.cache/sec/（gitignored）；同一網址只抓一次。
"""
import csv
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
V4 = HERE.parent
sys.path.insert(0, str(V4))
from common import CACHE, write_csv  # noqa: E402,F401

SEC_CACHE = CACHE / "sec"
ET = ZoneInfo("America/New_York")
START = "2021-04-16"  # A4：新期間起點（t0）
YEARS = (2021, 2022, 2023, 2024)
_last = [0.0]


def agent():
    ua = os.environ.get("SEC_USER_AGENT")
    if not ua:
        env = V4 / ".env"
        if env.exists():
            for line in env.read_text(encoding="utf-8").splitlines():
                if line.startswith("SEC_USER_AGENT="):
                    ua = line.split("=", 1)[1].strip()
    if not ua:
        raise SystemExit("SEC_USER_AGENT 未設定（analysis/v4/.env）")
    return ua


def get(url, binary=False):
    """抓網址（有快取）。回傳 JSON 物件，binary=True 時回傳 bytes。"""
    SEC_CACHE.mkdir(parents=True, exist_ok=True)
    path = SEC_CACHE / hashlib.sha256(url.encode()).hexdigest()[:32]
    if not path.exists():
        for attempt in range(4):
            wait = 0.2 - (time.monotonic() - _last[0])
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.monotonic()
            try:
                with urlopen(Request(url, headers={"User-Agent": agent(), "Accept-Encoding": "identity"}),
                             timeout=30) as r:
                    body = r.read()
                break
            except OSError as e:
                if attempt == 3 or getattr(e, "code", None) == 404:
                    raise
                time.sleep(2 * (attempt + 1))
        path.write_bytes(body)
    body = path.read_bytes()
    return body if binary else json.loads(body)


def to_et(acceptance):
    """EDGAR acceptanceDateTime（UTC，例如 2021-11-08T21:05:12.000Z）→ (美東日期, HH:MM)。"""
    if not acceptance:
        return "", ""
    t = datetime.fromisoformat(acceptance.replace("Z", "+00:00")).astimezone(ET)
    return t.date().isoformat(), t.strftime("%H:%M")


def in_period_events():
    """新期間（公開日 ≥ 2021-04-16）的事件；回傳 [(year, row)]。t0 的精確判定留給 T6.1。"""
    out = []
    for y in YEARS:
        for r in csv.DictReader((V4 / f"events_v4_{y}.csv").open(encoding="utf-8-sig")):
            if r["announcement_date"] >= START:
                out.append((y, r))
    return out


def submissions(cik):
    """合併 recent 與所有封存檔，回傳 list of dict（form, filingDate, acceptanceDateTime, items, accessionNumber, primaryDocument）。"""
    doc = get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json")
    blocks = [doc["filings"]["recent"]]
    for f in doc["filings"].get("files", []):
        blocks.append(get(f"https://data.sec.gov/submissions/{f['name']}"))
    keys = ("form", "filingDate", "acceptanceDateTime", "items", "accessionNumber", "primaryDocument")
    rows = []
    for b in blocks:
        for vals in zip(*(b[k] for k in keys)):
            rows.append(dict(zip(keys, vals)))
    return doc, rows
