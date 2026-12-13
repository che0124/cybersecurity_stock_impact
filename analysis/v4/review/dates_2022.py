"""T2.2：2022 年納入事件（selected，含 A3 抽樣）的首次公開日（依 analysis/v4/date_rule.md）。

每筆：announcement_date, first_source_type, first_source_url, first_time_et, date_status,
      confirm_date, confirm_source_url, note
url 寫 UMD 表示沿用 UMD 匯出的 source_url（執行時代入）。

    python analysis/v4/review/dates_2022.py → review/dates_2022.csv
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
JDS = "JD Supra 轉述州 AG／監管通報；通報日依 UMD"

DATES = {
    # ---- 營運影響（34）
    "d3b26135ce9b1207": ("2022-01-05", "company", "https://www.businesswire.com/news/home/20220105005143/en",
                         "", "day_only", "2022-01-05", "", "Business Wire 新聞稿（無 8-K）"),
    "df3cb17736425c0f": ("2022-01-31", "regulator", UMD, "", "umd_source_only", "", "", "兩起資料外洩的州通報；日期依 UMD"),
    "f2e15a04f4ee620f": ("2022-02-08", "company", "https://www.vodafone.pt/en/press-releases/2022/2/cyberattack-on-vodafone-portugal.html",
                         "", "day_only", "2022-02-08", "", "02-07 夜間開始中斷，隔日新聞稿證實攻擊"),
    "654945e0dd26f0f7": ("2022-02-20", "company", UMD, "", "day_only", "2022-02-20", "", "週日公告關閉全球系統"),
    "6bae8871a3d4350b": ("2022-02-24", "media", UMD, "", "umd_source_only", "", "",
                         "KA-SAT 中斷當天即公開；Viasat 稱「cyber event」的日期未確認，03-30 發布完整說明"),
    "3633e8887ae68588": ("2022-06-27", "claim", "https://www.bleepingcomputer.com/news/security/amd-investigates-claims-of-network-hack-and-theft-of-450gb-data/",
                         "", "day_only", "2022-06-28", "", "RansomHouse 約 06-27 列名；UMD 03-09 早於公開（宣稱的竊取日為 01-05）"),
    "db2b502218948d17": ("2022-04-01", "claim", "https://www.infosecurity-magazine.com/news/parker-conti-ransomware/",
                         "", "day_only", "2022-04-05", "https://www.sec.gov/Archives/edgar/data/76334/000007633422000009/ph-20220314.htm",
                         "Conti 04-01 公開部分資料；8-K（事件日 03-14）申報日依第三方追蹤為 04-05，EDGAR 未核"),
    "89f3fe1f19c03d01": ("2022-03-30", "company", UMD, "", "day_only", "2022-03-30", "", "Globant 證實遭 Lapsus$ 入侵"),
    "f2f20aad0562bbbc": ("2022-04-16", "claim", UMD, "", "umd_source_only", "", "", "Killnet Telegram 宣稱（週六）"),
    "d011cbd237f31f50": ("2022-04-26", "company", "https://investor.tenethealth.com/press-releases/press-release-details/2022/Tenet-Reports-Cybersecurity-Incident/default.aspx",
                         "", "day_only", "2022-04-26", "", "新聞稿；事件發生於 04-18 那週"),
    "b2a776a506d1eb9c": ("2022-04-22", "claim", UMD, "", "umd_source_only", "", "", "Black Basta 洩漏站；日期依 UMD"),
    "40df0a4496e30ec1": ("2022-04-26", "media", UMD, "", "umd_source_only", "", "", "Stormous 宣稱、Coca-Cola 表示調查；日期依 UMD"),
    "b27fccc8e979db2b": ("2022-05-06", "company", "https://news.agcocorp.com/2022-05-06-AGCO-Announces-Ransomware-Attack",
                         "", "day_only", "2022-05-06", "", "新聞稿；05-05 發現"),
    "42125f015bd81d8a": ("2022-05-09", SEC, "https://www.sec.gov/Archives/edgar/data/926326/000092632622000014/omcl-20220331.htm",
                         "", "day_only", "2022-05-09", "", "10-Q 期後事項揭露（05-04 判定）"),
    "238545c29b25da17": ("2022-06-10", "claim", UMD, "", "umd_source_only", "", "", "NoName057(16) Telegram 宣稱"),
    "506f1c36363d0e22": ("2022-06-19", "regulator", UMD, "", "umd_source_only", "", "", "Maine AG 通報；日期依 UMD"),
    "c6cc63ae80875639": ("2022-06-22", "claim", UMD, "", "umd_source_only", "", "", "Snatch 洩漏站；日期依 UMD"),
    "277912eef48667fc": ("2022-07-07", "media", UMD, "", "day_only", "", "", "Disneyland 社群帳號遭盜用當天報導"),
    "5bc0b41c6e104aa8": ("2022-07-20", "claim", UMD, "", "umd_source_only", "", "", "Killnet Telegram 宣稱"),
    "382e2c3005de8a7e": ("2022-08-01", "claim", UMD, "", "umd_source_only", "", "", "Killnet 宣稱；日期依 UMD"),
    "9c6dfd2d07073832": ("2022-08-06", "media", UMD, "", "umd_source_only", "", "", "Elbit America 證實資料外洩；日期依 UMD"),
    "be5d5551300b862b": ("2022-08-08", "media", "https://www.theglobeandmail.com/business/article-ski-doo-maker-brp-hit-by-cyberattack-temporarily-suspends-operations/",
                         "", "day_only", "2022-08-09", "https://ir.brp.com/news-releases/news-release-details/brp-reports-cyberattack",
                         "Canadian Press 08-08 首報；BRP 新聞稿 08-09"),
    "b5302436f806a3d7": ("2022-05-31", SEC, "https://www.sec.gov/Archives/edgar/data/1359841/000119312522163002/d366152d8k.htm",
                         "", "day_only", "2022-05-31", "", "8-K 揭露勒索軟體（05-24 發現）；UMD 08-16 為後來的資料外洩通報"),
    "f8194492eabdbe04": ("2022-08-31", "media", UMD, "", "day_only", "", "", "Eni 證實遭網路攻擊（Reuters／Security Affairs）"),
    "6e55f2b5d7d219ed": ("2022-10-07", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "cb4b54f9be66d206": ("2022-10-11", "claim", UMD, "", "umd_source_only", "", "", "Killnet Telegram 宣稱"),
    "f848d8d82bfe34fb": ("2022-10-27", "media", UMD, "", "day_only", "2022-10-27", "", "New York Post 網站與 Twitter 遭竄改，當天證實"),
    "7d87775d56177c20": ("2022-11-02", "company", UMD, "", "day_only", "2022-11-02", "", "Jeppesen 證實事件致航班規劃中斷"),
    "d598cd7a4c117543": ("2022-11-17", "company", "https://business.ticketmaster.com/press-release/taylor-swift-the-eras-tour-onsale-explained/",
                         "", "day_only", "2022-11-17", "", "Ticketmaster 歸因於機器人攻擊；UMD 11-14 早於聲明"),
    "03fe076ef70686f2": ("2022-12-03", "claim", UMD, "", "umd_source_only", "", "", "NoName057(16) Telegram 宣稱"),
    "96235c09b6e7d736": ("2022-12-08", "media", UMD, "", "umd_source_only", "", "", "databreaches.net；日期依 UMD"),
    "6c2f7ce10aaad971": ("2022-12-15", "company", "https://www.cnbc.com/2022/12/15/fubotv-hit-with-cyber-attack-during-world-cup-semifinal-match.html",
                         "", "day_only", "2022-12-15", "", "12-14 中斷，12-15 聲明歸因網路攻擊"),
    "a9406efec70a883e": ("2022-12-22", "media", UMD, "", "day_only", "", "", "BleepingComputer 12-22；客戶論壇約 12-20 起回報"),
    "b3736d24801d8eca": ("2022-12-19", "claim", UMD, "", "umd_source_only", "", "", "Mirai Telegram 宣稱"),

    # ---- Exploitive（A3 抽樣 34）
    "ce3649e570c5bce5": ("2022-02-25", "media", UMD, "", "day_only", "2022-03-01", "", "The Telegraph 02-25 首報；Nvidia 03-01 證實資料遭竊"),
    "65d68e61dd4297d8": ("2022-03-17", "company", UMD, "", "day_only", "2022-03-17", "", "TransUnion South Africa 聲明；BleepingComputer 03-18"),
    "e7b938b622cf7430": ("2022-03-18", "regulator", UMD, "", "umd_source_only", "", "", "州 AG 通報（客戶帳戶遭社交工程）；日期依 UMD"),
    "da3548fd1c2b96a3": ("2022-03-19", "media", UMD, "", "umd_source_only", "", "", "加密服務客戶通知（週六）；日期依 UMD"),
    "ffb0c94807bf30a4": ("2022-04-05", "company", UMD, "", "day_only", "2022-04-05", "", "U-Haul 公告資料外洩"),
    "7ed7556113cb640b": ("2022-05-05", "media", UMD, "", "umd_source_only", "", "", "子網域遭劫持；日期依 UMD"),
    "d02ae073d66ec0d6": ("2022-05-16", "regulator", UMD, "", "umd_source_only", "", "", "加州 AG 通報；日期依 UMD"),
    "ff641f6f689245fb": ("2022-05-25", "company", "https://www.chinanews.com.cn/cj/2022/05-25/9763115.shtml",
                         "", "day_only", "2022-05-25", "", "搜狐回應員工遭工資補助郵件詐騙（郵件 05-18）"),
    "1d9da1cf2bf32f39": ("2022-05-26", "media", UMD, "", "umd_source_only", "", "", "Vice 報導員工資料；日期依 UMD"),
    "d510a817a59e83bb": ("2022-07-05", "media", UMD, "", "day_only", "2022-07-06", "", "databreaches.net 獨家；Marriott 07-06 證實"),
    "67e975f7e54d39df": ("2022-07-09", "claim", UMD, "", "umd_source_only", "", "", "論壇兜售資料庫宣稱"),
    "baefb766ffd2fb9b": ("2022-07-22", "claim", UMD, "", "day_only", "2022-08-05", "", "駭客兜售 540 萬帳戶（BleepingComputer 07-22）；Twitter 08-05 證實"),
    "37c72230c10159ed": ("2022-08-05", "claim", UMD, "", "umd_source_only", "", "", "匿名來源釋出資料；日期依 UMD"),
    "22ccb82a18fd2e0b": ("2022-08-09", "company", UMD, "", "day_only", "2022-08-09", "", "Cloudflare 部落格"),
    "2574f2a0ca80c565": ("2022-08-15", "company", UMD, "", "day_only", "2022-08-15", "", "DigitalOcean 部落格（Mailchimp 事件波及）"),
    "45737c84a0526485": ("2022-08-25", "company", UMD, "", "day_only", "2022-08-25", "", "DoorDash 部落格（Twilio 事件波及）"),
    "0e285403efa86b43": ("2022-09-02", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "d8021da8b5e746d9": ("2022-09-06", "company", UMD, "", "day_only", "2022-09-06", "", "IHG 向倫敦證交所公告；UMD 09-05 為美國勞動節"),
    "b4dd4814d3fda063": ("2022-09-16", "regulator", UMD, "", "umd_source_only", "", "", "客戶通知信；日期依 UMD"),
    "a5deb932bd110def": ("2022-09-18", "claim", UMD, "", "day_only", "2022-09-19", "", "GTA 6 影片與原始碼外洩（週日）；Rockstar 09-19 證實"),
    "63c493e9b1d65fcb": ("2022-09-23", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "f6720ad58f2bb2ef": ("2022-09-26", "company", UMD, "", "umd_source_only", "", "", "Auth0 安全公告；日期依 UMD"),
    "46dac63281221094": ("2022-11-01", "company", "https://dropbox.tech/security/a-recent-security-incident-involving-dropbox-email",
                         "", "day_only", "2022-11-01", "", "Dropbox 部落格；UMD 10-14 為發現日"),
    "66b1f7ffe9c54723": ("2023-01-13", "company", UMD, "", "day_only", "2023-01-13", "",
                         "Zendesk 2023-01-13 寄客戶通知（Kraken 11 月曾告知客戶，日期不明）；公開時 ZEN 已於 2022-11-22 下市"),
    "0a4c94b86b87c4e6": ("2022-10-27", "company", UMD, "", "day_only", "2022-10-27", "", "Twilio 事件報告更新"),
    "480476d73920314f": ("2022-10-28", SEC, UMD, "", "day_only", "2022-10-28", "", "8-K 10-28 揭露；UMD 10-29 為報導日"),
    "a3f6195757492f0f": ("2022-11-07", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "84f92d0ad71249d4": ("2022-11-10", "claim", UMD, "", "umd_source_only", "", "", "0x_dump 宣稱"),
    "46c38d0119e8425c": ("2022-11-11", "regulator", UMD, "", "umd_source_only", "", "", JDS),
    "6b1bf310b5e83f78": ("2022-11-21", "media", UMD, "", "day_only", "2022-11-21", "", "撞庫事件；DraftKings 11-21 表示將賠償"),
    "54213a5d1ca5247d": ("2023-01-30", "company", "https://github.blog/2023-01-30-latest-update-on-certificates/",
                         "", "day_only", "2023-01-30", "", "GitHub 部落格；UMD 2022-12-07 為入侵日"),
    "30a8697a6a19f3bc": ("2023-01-09", "regulator", "https://blog.barracuda.com/2023/01/24/cybersecurity-threat-advisory--nortonlifelock-compromised",
                         "", "registry_proxy", "", "", "Vermont AG 通知 2023-01-09；UMD 2022-12-12 為偵測日"),
    "90cd181df54de0e9": ("2023-01-18", "regulator", UMD, "", "registry_proxy", "", "",
                         "Maine AG 通知約 2023-01-18；UMD 2022-12-21 為偵測日"),
    "1ca695d8d32bcc98": ("2022-12-31", "company", UMD, "", "day_only", "2022-12-31", "", "Slack 安全更新（週六）；媒體 2023-01-04"),
}


def main():
    raw = load_new_export(check=False)
    dates = {s: (t[0], t[1], raw[s]["source_url"] if t[2] == UMD else t[2], *t[3:]) for s, t in DATES.items()}
    dates, used = apply(dates)  # T7.6 重查／EDGAR 修正（review/recheck_t76.py）
    print('T7.6 修正套用', len(used), '筆')
    write_dates(2022, dates)


if __name__ == "__main__":
    main()
