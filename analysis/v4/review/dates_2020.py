"""T2.2：2020 年納入事件（selected；Exploitive 41 筆少於營運影響 54 筆，A3 不抽樣）的首次公開日（依 analysis/v4/date_rule.md）。

每筆：announcement_date, first_source_type, first_source_url, first_time_et, date_status,
      confirm_date, confirm_source_url, note
url 寫 UMD 表示沿用 UMD 匯出的 source_url（執行時代入）。
u(date, type, note) 是「只找到 UMD 來源」的簡寫：url=UMD、date_status=umd_source_only。

    python analysis/v4/review/dates_2020.py → review/dates_2020.csv
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from common import load_new_export  # noqa: E402
from lib import SEC, write_dates  # noqa: E402

UMD = "<umd>"


def u(date, typ, note="日期依 UMD"):
    return (date, typ, UMD, "", "umd_source_only", "", "", note)


DATES = {
    # ---- 營運影響（54）
    "17143b7e0528ff1f": u("2020-02-15", "company", "官網公告 Ryuk 事件（週六）；日期依 UMD"),
    "7e4f3a662f85bde1": u("2020-02-25", "company", "NRC Health 證實；日期依 UMD"),
    "83d27cfc91488459": u("2020-03-13", "media"),
    "8d551993c484abae": u("2020-03-18", "media"),
    "dc5dc6b60ba20c52": ("2020-03-26", "claim", UMD, "", "day_only", "2020-03-26", "", "Maze 列名，Chubb 向 TechCrunch 表示調查中"),
    "660595497f9e2763": u("2020-03-30", "media", "Krebs 報導；日期依 UMD"),
    "6f4510b8d1162922": u("2020-03-31", "claim", "Nefilim 洩漏；UMD source_url 誤植（Marriott 文章），日期依 UMD"),
    "bccdc624c47d0cea": u("2020-04-01", "company", "10x Genomics 證實 Sodinokibi；日期依 UMD"),
    "a8574193c3fedfe6": ("2020-05-12", "media", UMD, "", "day_only", "2020-05-12", "",
                         "客戶通知信與 BleepingComputer 05-12；UMD 04-11 為攻擊日"),
    "89243f6e385cbeb8": u("2020-04-15", "media"),
    "8ed55ffa09379235": ("2020-04-18", "company", UMD, "", "day_only", "2020-04-18", "", "Cognizant 致客戶 email 證實 Maze（週六）"),
    "4858180fd9096e21": u("2020-04-23", "claim", "Sodinokibi 宣稱；日期依 UMD"),
    "637732ede666486d": u("2020-05-11", "claim", "Maze 宣稱、Pitney Bowes 證實；日期依 UMD"),
    "836979c797110170": u("2020-05-11", "media", "Krebs 報導；日期依 UMD"),
    "928149e3a8248ae8": u("2020-05-12", "claim"),
    "4055a5f050d4e7c0": u("2020-05-29", "claim", "Maze 宣稱；日期依 UMD"),
    "ba07a216101766dd": ("2020-06-08", "company", UMD, "", "day_only", "2020-06-08", "", "Honda 推特證實客服與財務服務中斷"),
    "25768ea964b708dd": ("2020-06-14", "media", UMD, "", "day_only", "", "", "Calcalist 報導付贖金（週日）；公司未證實"),
    "9e18cebb857315b2": u("2020-06-15", "company", "MaxLinear 資料外洩通知；日期依 UMD"),
    "1b8525e2db3d5c41": u("2020-06-25", "claim", "Maze 列名；日期依 UMD"),
    "852e90111f49b295": ("2020-07-15", "media", UMD, "", "day_only", "2020-07-15", "",
                         "Nefilim 洩漏後 Orange 向 BleepingComputer 證實；UMD 07-04 為攻擊日"),
    "f36d552be7cc4964": u("2020-07-07", "regulator", "員工健保計畫通報；日期依 UMD"),
    "61bb100cfa3059a5": u("2020-07-09", "company", "Cloudflare 部落格；日期依 UMD"),
    "1a1c575555ca32cd": ("2020-07-15", "media", UMD, "", "day_only", "2020-07-15", "", "週三下午帳號劫持即時擴散；Twitter 當晚證實"),
    "b7961fd01b5d77ef": ("2020-07-16", "company", UMD, "", "day_only", "2020-07-16", "", "Blackbaud 官網事件聲明 07-16；UMD 07-15"),
    "9f5d0730f219b650": u("2020-07-18", "media"),
    "4c06a188015d3751": u("2020-07-21", "regulator", "資料外洩通報；日期依 UMD"),
    "c92e360da2d0f360": ("2020-07-23", "media", UMD, "", "day_only", "2020-07-27", "",
                         "07-23 全球服務中斷並傳出勒索；Garmin 07-27 證實"),
    "8d61cb7cd910e836": ("2020-07-28", SEC, UMD, "", "day_only", "2020-07-28", "", "10-Q 揭露"),
    "5fb7628d5686da27": ("2020-08-05", "media",
                         "https://www.bleepingcomputer.com/news/security/canon-hit-by-maze-ransomware-attack-10tb-data-allegedly-stolen/",
                         "", "day_only", "2020-08-06", UMD,
                         "BleepingComputer 08-05 首報 Maze；08-06 內部備忘錄證實"),
    "263646b3a5b7735e": u("2020-08-10", "media", "10-Q 揭露後報導；日期依 UMD"),
    "a6c7496f8aee3904": u("2020-08-14", "media", "Krebs 報導；日期依 UMD"),
    "a8fc02f9e0ab9a92": ("2020-08-17", SEC, UMD, "", "day_only", "2020-08-17", "", "8-K（08-15 週末偵測）；UMD 08-15"),
    "6604610efb22d04c": u("2020-08-19", "media", "10-Q 揭露後報導；日期依 UMD"),
    "e0633e08ce66a68d": u("2020-08-25", "claim", "DarkSide 列名；日期依 UMD"),
    "205b5fe917449443": u("2020-08-27", "media"),
    "96b6d5c32d066d7f": u("2020-08-27", "media"),
    "d191dc508cd5c23c": ("2020-08-26", "regulator", UMD, "", "day_only", "", "", "DOJ 認罪新聞稿約 08-26；BleepingComputer 08-28"),
    "a50e9b4eb4f128ae": u("2020-09-10", "company", "Equinix 聲明；日期依 UMD"),
    "45421bad3fc610df": u("2020-09-21", "media"),
    "b3a37e4128b17b43": u("2020-09-23", "company", "Tyler 證實；日期依 UMD"),
    "40801a01c7feefa7": ("2020-09-28", SEC, UMD, "", "day_only", "2020-09-28", "", "8-K（09-26 週末偵測）；UMD 09-26"),
    "0e1ce57217b63cf5": ("2020-09-27", "media", UMD, "", "day_only", "2020-09-28", "", "週日員工貼文與報導；UHS 09-28 聲明"),
    "09298b001dda197a": u("2020-10-22", "media"),
    "64306c33e5670568": ("2020-10-26", SEC, "https://www.sec.gov/ix?doc=/Archives/edgar/data/891014/000089101420000047/form8k_102620.htm",
                         "", "day_only", "2020-10-26", "", "8-K（檔名 102620）；UMD 10-22 為偵測日"),
    "2813534ddfcf85ac": u("2020-11-16", "company", "Americold 證實；日期依 UMD"),
    "73b9b88d42a20752": ("2020-11-20", "company", UMD, "", "day_only", "2020-11-20", "", "球會聲明"),
    "d396cba7077c3491": u("2020-11-30", "company", "Embraer 公告；日期依 UMD"),
    "33d158f683731cb5": u("2020-12-02", "media"),
    "038af1ca0470f7d4": u("2020-12-13", "claim", "Pay2Key 洩漏（週日）；日期依 UMD"),
    "b94ce6d71e5292d7": u("2020-12-15", "media"),
    "6f929c37777c4eef": u("2020-12-24", "company", "Citrix 證實；日期依 UMD"),
    "24dcbe3a946e04ec": u("2020-12-28", "claim", "Nefilim 宣稱；日期依 UMD"),
    "a98b7e5f4cf15676": u("2020-12-28", "media"),
    # ---- Exploitive（41）
    "7d5b7fc4fbbff387": u("2020-01-29", "media"),
    "94011cd00df09bfa": u("2020-02-04", "regulator", "資料外洩通報；日期依 UMD"),
    "4794a910f4be02d6": ("2020-02-19", "media", UMD, "", "day_only", "2020-02-19", "", "ZDNet 獨家；MGM 證實為 2019 年事件"),
    "46922334ead66761": u("2020-02-24", "media"),
    "ca8044ab2ce0eaa2": u("2020-03-04", "media"),
    "35d36d36b640b239": u("2020-03-05", "media"),
    "bc752e5f7ca3ecb3": u("2020-03-06", "company", "Koodo 通知客戶；日期依 UMD"),
    "d3304a108c3bbacd": u("2020-04-20", "regulator", "資料外洩通報；日期依 UMD"),
    "9513cb7ed2857fd4": ("2020-05-04", "company", UMD, "", "day_only", "2020-05-04", "",
                         "客戶通知信 05-04；UMD 04-23 為發現日"),
    "3c05fe5b5d34cfa1": u("2020-04-29", "media"),
    "4f7ba592ad9efd8c": u("2020-05-06", "claim"),
    "c069531887445234": u("2020-05-08", "media"),
    "b52699437f7ce8cd": u("2020-06-10", "media"),
    "49dfac6af450b287": u("2020-07-22", "company", "Twilio 事件報告；日期依 UMD"),
    "f34fde3c3f6e751e": u("2020-07-30", "media"),
    "63d4e58cb9caa8e1": u("2020-08-06", "media"),
    "f24ee8c1b08dc39f": u("2020-08-14", "media"),
    "eb0d73f07f0cf077": u("2020-08-19", "media"),
    "34fd9908187e06b3": u("2020-08-26", "media"),
    "9e1b425af686d835": u("2020-08-28", "media", "Krebs 報導；日期依 UMD"),
    "bb58ed7d8424dcf5": u("2020-09-03", "regulator", "資料外洩通報；日期依 UMD"),
    "1549801f9989943d": u("2020-09-22", "company", "Shopify 公告；日期依 UMD"),
    "9aeefd1aa38f42f1": u("2020-09-24", "media"),
    "557c112892276d22": u("2020-10-08", "media"),
    "5ce8892277d128a2": u("2020-10-22", "company", "Dr. Reddy's 向交易所揭露；日期依 UMD"),
    "8664864dc84fb0ee": u("2020-10-27", "media"),
    "3d26ecb4895c6d91": u("2020-10-28", "media"),
    "0914aef2d4b15cd8": u("2020-11-04", "media"),
    "e0ff83376fc20738": u("2020-11-12", "claim"),
    "9d8d8c61b08642b4": u("2020-11-15", "media"),
    "3c03e379c32d1a02": ("2020-11-27", "media", UMD, "", "day_only", "", "", "Reuters 獨家 11-27；UMD 11-16 早於報導"),
    "c27525a7d3c5d82b": u("2020-11-21", "media"),
    "1d47ab70804ecb59": u("2020-11-25", "company", "Belden 公告；日期依 UMD"),
    "5cdd448bc30a478d": ("2020-12-08", "company", UMD, "", "day_only", "2020-12-08", "", "部落格與 8-K；盤後公告，時間待 T7.6 核對"),
    "2d9bf888130ca451": ("2020-12-13", "media", UMD, "", "day_only", "2020-12-14", "", "Reuters 12-13（週日）；SolarWinds 8-K 12-14"),
    "76dbbe91121bad8c": u("2020-12-17", "media"),
    "8797bb794f5d872b": ("2020-12-18", "media", UMD, "", "day_only", "", "", "Bloomberg 網址日期 12-18；UMD 12-17"),
    "2390de8ee1ad0886": u("2020-12-21", "media"),
    "df096e6fbcfadc73": u("2020-12-24", "company", "Freedom Finance 承認；日期依 UMD"),
    "682031a4f33b0bc4": u("2020-12-25", "media"),
    "39988e16077f16d5": u("2020-12-30", "company", "T-Mobile 客戶通知；日期依 UMD"),
}


def main():
    raw = load_new_export(check=False)
    sub = lambda s, v: raw[s]["source_url"] if v == UMD else v  # noqa: E731
    dates = {s: (t[0], t[1], sub(s, t[2]), t[3], t[4], t[5], sub(s, t[6]), t[7]) for s, t in DATES.items()}
    write_dates(2020, dates)


if __name__ == "__main__":
    main()
