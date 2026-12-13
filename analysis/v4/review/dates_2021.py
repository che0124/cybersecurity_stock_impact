"""T2.2：2021 年納入事件（selected，含 A3 抽樣）的首次公開日（依 analysis/v4/date_rule.md）。

每筆：announcement_date, first_source_type, first_source_url, first_time_et, date_status,
      confirm_date, confirm_source_url, note
url 寫 UMD 表示沿用 UMD 匯出的 source_url（執行時代入）。

    python analysis/v4/review/dates_2021.py → review/dates_2021.csv
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from common import load_new_export  # noqa: E402
from lib import SEC, write_dates  # noqa: E402
from recheck_t76 import apply  # noqa: E402

UMD = "<umd>"
JDS = "州 AG／監管通報（JD Supra／databreaches.net 轉述）；通報日依 UMD"

DATES = {
    # ---- 營運影響（21）
    "760694b78e6d458e": ("2021-01-12", "company", UMD, "", "umd_source_only", "", "", "Ultrapar 向 CVM 公告；日期依 UMD"),
    "7ed7005d351017c2": ("2021-01-20", "claim", "https://databreaches.net/2021/01/22/colliers-international-group-gets-slammed-by-cyberattack",
                         "", "day_only", "", "", "Nefilim 洩漏站列名、IT World Canada 詢問後公司承認（2020-11 發現）"),
    "b3093bf782702b39": ("2021-01-25", "company", UMD, "", "day_only", "2021-01-25", "", "週一新聞稿（01-23 偵測）；未直接核對原文"),
    "80df95583e88092a": ("2021-01-24", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "1383b1a6fbfd8dbc": ("2021-02-02", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "1c0da608d111ca0c": ("2021-02-04", "claim", UMD, "", "umd_source_only", "", "", "駭客宣稱取得 CyberArk 存取；日期依 UMD"),
    "0be6edb78c673477": ("2021-02-15", "media", UMD, "", "umd_source_only", "", "", "報導稱遭攻擊；日期依 UMD"),
    "80a6111a0d8f94a1": ("2021-03-03", "media", "https://www.bleepingcomputer.com/news/security/compucom-msp-confirms-ongoing-outage-following-malware-incident/",
                         "", "day_only", "2021-03-03", "", "02-27 週末起客戶入口中斷；BleepingComputer 報導 CompuCom 證實，日期約略"),
    "5a03a5e0f2db7d88": ("2021-03-05", "claim", UMD, "", "umd_source_only", "", "", "Nefilim 列名"),
    "b82a35f5fd366da4": ("2021-03-07", "company", UMD, "", "umd_source_only", "", "", "Conti 洩漏後公司通知；日期依 UMD"),
    "1e1cd5e4dc73d503": ("2021-03-11", SEC, UMD, "", "day_only", "2021-03-11", "", "8-K（UMD 03-10）"),
    "255f15fb51e76a56": ("2021-03-23", "company", UMD, "", "day_only", "2021-03-23", "", "Honeywell 向媒體證實"),
    "4c0769fad76543a5": ("2021-03-23", "company", UMD, "", "day_only", "2021-03-23", "", "新聞稿：所有製造廠停產"),
    "98f452e404989124": ("2021-03-23", "company", UMD, "", "day_only", "2021-03-23", "", "官網聲明"),
    "17f9ed69be3d6312": ("2021-06-12", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "20aafee385b2a42a": ("2021-08-11", "claim", UMD, "", "day_only", "2021-08-11", "", "LockBit 列名（CNBC），Accenture 同日證實"),
    "12f804876004fb14": ("2021-08-17", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "9267a24b0bec8945": ("2021-09-15", "media", "https://krebsonsecurity.com/2021/09/customer-care-giant-ttec-hit-by-ransomware/",
                         "", "day_only", "", "", "Krebs 09-15；UMD 09-12 為中斷開始日（週日）"),
    "f98b8839bdff45ab": ("2021-10-18", "company", UMD, "", "day_only", "2021-10-18", "", "週一新聞稿＋8-K（10-16 週末遭攻擊）"),
    "a29901c14159fe98": ("2021-11-24", "company", "https://ir.supernus.com/news-releases/news-release-details/supernus-pharmaceuticals-targeted-ransomware-incident",
                         "", "day_only", "2021-11-24", "", "新聞稿＋8-K；UMD 11-14 為 Hive 宣稱入侵日"),
    "6546b89c569ac59e": ("2021-12-27", SEC, "https://sec.gov/Archives/edgar/data/29669/000119312521367028/d280996d8k.htm",
                         "", "day_only", "2021-12-27", "", "8-K（12-23 偵測）；UMD 12-01 早於公開"),

    # ---- Exploitive（A3 抽樣 21）
    "dc0cff943a0299db": ("2021-01-12", "company", UMD, "", "day_only", "2021-01-12", "", "Mimecast 公告憑證遭濫用"),
    "24ac004abf36f927": ("2021-01-20", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "dc388a10c89d3aaf": ("2021-04-15", "regulator", "https://www.insurancejournal.com/news/national/2021/04/22/610750.htm",
                         "", "registry_proxy", "", "", "加州 AG 通報約 04-15（客戶信 04-09）；UMD 01-21 為入侵開始日"),
    "f75cd6fd0050ac51": ("2021-02-11", "media", UMD, "", "day_only", "", "", "ZDNet：ANPD 啟動調查"),
    "e9aa73a6867c4fef": ("2021-02-16", "media", UMD, "", "day_only", "", "", "Yonhap 引述南韓國情院"),
    "0e7bd8a3c5727260": ("2021-02-22", "claim", UMD, "", "day_only", "", "", "Clop 洩漏站列名（Accellion）"),
    "03feebba28b75b8c": ("2021-02-26", "company", UMD, "", "day_only", "2021-02-26", "", "T-Mobile 通知 SIM swap 受害者"),
    "7168c0f1bd4e97c0": ("2021-03-09", "regulator", UMD, "", "day_only", "", "", "DOJ 公告查扣仿冒網域"),
    "ef2100fb41e9e457": ("2021-03-09", "media", UMD, "", "day_only", "", "", "Bloomberg 報導 Verkada 監視器遭入侵"),
    "a6bb73d2841f8a01": ("2021-03-11", "regulator", UMD, "", "umd_source_only", "", "", "Accellion 通報；日期依 UMD"),
    "b5cfb40c097e83fb": ("2021-03-19", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "9026fcbc901afc41": ("2021-03-16", "company", "https://www.shell.com/energy-and-innovation/digitalisation/news-room/third-party-cyber-security-incident-impacts-shell.html",
                         "", "day_only", "2021-03-16", "", "Shell 聲明 03-16；媒體 03-22；UMD 03-23"),
    "5767eaec166ef97e": ("2021-04-07", "media", UMD, "", "umd_source_only", "", "", "databreaches.net；日期依 UMD"),
    "4dc5ac4b583149e3": ("2021-06-10", "media", UMD, "", "day_only", "2021-06-10", "", "Vice 首報，EA 同日證實"),
    "e259a5038aecee2b": ("2021-06-12", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "bf067c2eef0ccb4e": ("2021-06-16", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "2cec7df72c608c5a": ("2021-11-22", SEC, UMD, "", "day_only", "2021-11-22", "", "8-K 揭露；UMD 09-06 為入侵開始日"),
    "f50380720661e753": ("2021-11-15", "media", "https://techcrunch.com/2021/11/15/hpe-aruba-data-breach",
                         "", "day_only", "", "", "HPE 通知客戶（TechCrunch 11-15）；UMD 10-09 為金鑰首次被用日"),
    "0abda05abe276ab8": ("2021-11-08", "company", UMD, "", "day_only", "2021-11-08", "", "Robinhood 部落格 11-08（收盤後公告，時間未核）；UMD 11-03 為事件日"),
    "c814a5aa56035120": ("2021-11-05", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "49b7943b46c9bdb8": ("2021-12-15", "regulator", UMD, "", "umd_source_only", "", "", JDS),
}


def main():
    raw = load_new_export(check=False)
    dates = {s: (t[0], t[1], raw[s]["source_url"] if t[2] == UMD else t[2], *t[3:]) for s, t in DATES.items()}
    dates, used = apply(dates)  # T7.6 重查／EDGAR 修正（review/recheck_t76.py）
    print('T7.6 修正套用', len(used), '筆')
    write_dates(2021, dates)


if __name__ == "__main__":
    main()
