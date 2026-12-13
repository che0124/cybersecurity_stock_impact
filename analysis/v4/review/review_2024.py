"""T2.1：2024 年候選的人工上市查核（盲化：只看組織名稱、UMD 描述與公開資料，不看任何報酬）。

判斷依據寫在 CONFIRMED 的 note。未列在 CONFIRMED 的候選列一律為 name_collision（名稱相同或相近，
但受害者不是該發行人），或列在 OTHER 的特殊狀態。

    python analysis/v4/review/review_2024.py → review/listing_2024.csv（每筆紀錄一列）
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from lib import write_listing  # noqa: E402

# slug: (listing_status, symbol, exchange, relation, note)
CONFIRMED = {
    # ---- 營運影響（Disruptive / Mixed）
    "0125ec0cf911480e": ("unique_direct_match", "BDN", "NYSE", "issuer", "Brandywine Realty Trust 本身"),
    "1acd03b3cc43b17d": ("unique_direct_match", "WLFC", "Nasdaq", "issuer", "向 SEC 揭露"),
    "1ec82dfa8d6f49f2": ("confirmed_name_or_parent", "EA", "Nasdaq", "brand",
                         "Apex Legends 為 EA 旗下遊戲（Respawn），EA 延後賽事；EA 事件當時在 Nasdaq 上市，現已下市"),
    "30c1075d1ebae750": ("unique_direct_match", "MCHP", "Nasdaq", "issuer", "製造據點受影響"),
    "3ef3fa8bc9da328f": ("confirmed_controlled_subsidiary", "UNH", "NYSE", "subsidiary",
                         "Change Healthcare／Optum 為 UnitedHealth 子公司"),
    "407vbtd76iuqapmf": ("unique_direct_match", "CDRE", "NYSE", "issuer", ""),
    "5a80950fdbdb7136": ("unique_direct_match", "HAL", "NYSE", "issuer", ""),
    "61c7225a649e1679": ("confirmed_controlled_subsidiary", "MSFT", "Nasdaq", "social_account",
                         "Microsoft India 官方 X 帳號遭盜用；main 也納入官方社群帳號事件（如 WBD）"),
    "662ef9b5faa142c0": ("unique_direct_match", "RGEN", "Nasdaq", "issuer", "INC 勒索軟體"),
    "68fq0lbflpd3xd7i": ("unique_direct_match", "AORT", "NYSE", "issuer", ""),
    "6966cd5353e6b418": ("confirmed_controlled_subsidiary", "DIS", "NYSE", "subsidiary",
                         "前員工入侵 Walt Disney World 菜單系統"),
    "8be33c46a7e35fdd": ("unique_direct_match", "PRU", "NYSE", "issuer", ""),
    "8c45974a39dcdf2c": ("confirmed_controlled_subsidiary", "TTWO", "Nasdaq", "subsidiary",
                         "Rockstar Games 為 Take-Two 子公司"),
    "90c7341dc609975e": ("unique_direct_match", "OMAB", "Nasdaq", "issuer", "Nasdaq ADS"),
    "a3ekep0jpej3ucil": ("unique_direct_match", "MSFT", "Nasdaq", "issuer", "Azure DDoS 中斷"),
    "ba841c54e6ff54cf": ("unique_direct_match", "NTGR", "Nasdaq", "social_account", "官方 X 帳號遭盜用"),
    "c0140040b52767e0": ("unique_direct_match", "BSET", "Nasdaq", "issuer", ""),
    "d0ceea31d8a62d2e": ("unique_direct_match", "AER", "NYSE", "issuer", "AllianceBernstein 別名為錯誤比對"),
    "df2aced715b9ac9d": ("unique_direct_match", "RLGT", "NYSE American", "issuer", "加拿大業務"),
    "e1b4cfa27d985630": ("unique_direct_match", "AWK", "NYSE", "issuer", ""),
    "e480ca428434b678": ("unique_direct_match", "MCD", "NYSE", "social_account", "官方 Instagram 遭盜用"),
    "e73bd8976aa08b4f": ("unique_direct_match", "LDI", "NYSE", "issuer", ""),
    "qf8egti63g4ajcwi": ("unique_direct_match", "IGT", "NYSE", "issuer", ""),
    # 以下 2 筆在加入 Wikidata 歷史上市名單（wikidata_hist）後才出現候選（Phase 7 前補做，2026-12-12）
    "b1dea3184b2a8dfc": ("confirmed_controlled_subsidiary", "SBSW", "NYSE", "subsidiary",
                         "Stillwater Mining 為 Sibanye-Stillwater（NYSE ADS: SBSW）子公司；歷史名單比對到舊代號 SWC"),
    "d69245468fac2232": ("confirmed_name_or_parent", "NPKI", "NYSE", "issuer",
                         "Newpark Resources（NYSE: NR）2024 年更名 NPK International，代號改為 NPKI，同一證券"),
    # ---- Exploitive 抽樣
    # 以下 3 筆在加入 wikidata_hist 後才出現候選
    "21e0333d2ff07459": ("confirmed_name_or_parent", "ROKU", "Nasdaq", "issuer", "Roku 事件時在 Nasdaq 上市（現行清單已無）"),
    "899151263e1a0d6e": ("confirmed_name_or_parent", "ROKU", "Nasdaq", "issuer", "Roku 第二波撞庫；事件時在 Nasdaq 上市"),
    "f6a9b2d3e8h1k4m7": ("confirmed_name_or_parent", "KLG", "NYSE", "issuer",
                         "WK Kellogg 2023-10 分拆上市 NYSE，2025-09 被 Ferrero 收購下市；事件與首次公開時皆在上市期間"),
    "04afae2bdfd7a4d1": ("unique_direct_match", "SAN", "NYSE", "issuer",
                         "Banco Santander S.A.（NYSE ADS）；BSAC 為智利子公司，非受害者"),
    "0806646c7555f260": ("unique_direct_match", "DIS", "NYSE", "issuer", "Club Penguin 粉絲入侵 Disney Confluence"),
    "1188ca53b8a1267d": ("unique_direct_match", "HD", "NYSE", "issuer", "SaaS 供應商外洩 Home Depot 員工資料，Home Depot 證實"),
    "147b2f102d8fe897": ("unique_direct_match", "CSCO", "Nasdaq", "issuer", "DevHub"),
    "184cf8855fd3f417": ("unique_direct_match", "DBX", "Nasdaq", "issuer", "Dropbox Sign"),
    "2320824fa89dce9a": ("confirmed_controlled_subsidiary", "LYV", "NYSE", "subsidiary", "Ticketmaster"),
    "28f9025d8df226bb": ("confirmed_controlled_subsidiary", "HRB", "NYSE", "subsidiary", "H&R Block Canada"),
    "37950aa501e189fd": ("unique_direct_match", "CHT", "NYSE", "issuer", "NYSE ADS"),
    "3gxxzcvmojjqb4si": ("unique_direct_match", "DNUT", "Nasdaq", "issuer", "MGM 別名為錯誤比對"),
    "4738cee723855647": ("confirmed_controlled_subsidiary", "BRK-B", "NYSE", "subsidiary", "GEICO；駭客宣稱"),
    "51695a4ed36ea245": ("unique_direct_match", "NOK", "NYSE", "issuer", "NYSE ADS；駭客宣稱，經由第三方供應商"),
    "55503797d82c20de": ("unique_direct_match", "GM", "NYSE", "issuer", ""),
    "56ea2343d6a77e41": ("unique_direct_match", "CAR", "Nasdaq", "issuer", ""),
    "5d1720e4d7b70c5f": ("unique_direct_match", "ACN", "NYSE", "issuer", "駭客宣稱經由第三方取得 Accenture 員工資料"),
    "68c60373f0a28841": ("unique_direct_match", "DCGO", "Nasdaq", "issuer", ""),
    "6a51c730e8eed98a": ("unique_direct_match", "DELL", "NYSE", "issuer", "grep 第三次宣稱"),
    "7de11e76ba464c3c": ("unique_direct_match", "DELL", "NYSE", "issuer", "grep 第一次宣稱（2024-09）"),
    "6eba1710413dcfa0": ("unique_direct_match", "HQY", "Nasdaq", "issuer", ""),
    "6efe3b137e22bc7b": ("unique_direct_match", "TWLO", "NYSE", "issuer", "Authy"),
    "74ab0e2986e5a54b": ("unique_direct_match", "DELL", "NYSE", "issuer", "4,900 萬筆客戶資料"),
    "753de1a505e29633": ("unique_direct_match", "CSCO", "Nasdaq", "issuer", "商品商店網站"),
    "7w3ojb8wfpzna2a4": ("confirmed_controlled_subsidiary", "PHR", "NYSE", "subsidiary", "ConnectOnCall"),
    "803fbde95f403cc4": ("unique_direct_match", "GL", "NYSE", "issuer", "AFG 描述比對為錯誤"),
    "89af70980a86b1d6": ("unique_direct_match", "AAPL", "Nasdaq", "issuer", "IntelBroker 宣稱"),
    "8ad62aff29887e75": ("unique_direct_match", "PAYS", "Nasdaq", "issuer", ""),
    "8cb7b61b03b7d9c3": ("unique_direct_match", "TYL", "NYSE", "issuer",
                         "LockBit 入侵 Tyler 私有雲，外洩 DISB 資料；Tyler 證實"),
    "9358770f98e8d908": ("unique_direct_match", "HPE", "NYSE", "issuer", "Midnight Blizzard；HPQ 別名為錯誤比對"),
    "94l9royo2yvx3psr": ("unique_direct_match", "GD", "NYSE", "issuer", "MGF 別名為錯誤比對"),
    "9821b2e18ae77e7c": ("unique_direct_match", "DAL", "NYSE", "issuer",
                         "Delta 員工資料（MOVEit 供應商）外洩；比對器誤配 MNSB，人工更正為 DAL"),
    "a25885358be85f55": ("unique_direct_match", "HPE", "NYSE", "issuer", "IntelBroker 宣稱"),
    "b0ce296463b0d503": ("unique_direct_match", "AXP", "NYSE", "issuer", "收單商遭駭，Amex 卡資料外洩，Amex 通知持卡人"),
    "b69420d3bae99a45": ("unique_direct_match", "T", "NYSE", "issuer", "7,100 萬筆"),
    "bb5c1eb26f219b08": ("unique_direct_match", "UHAL.B", "NYSE", "issuer", "U-Haul Holding；採流動性較高的 Series N 無投票權股"),
    "c30d251cb636927a": ("unique_direct_match", "DKS", "NYSE", "issuer", ""),
    "cdb106675d828da3": ("unique_direct_match", "AMZN", "Nasdaq", "issuer", "MOVEit 供應商外洩，Amazon 證實"),
    "d68c42508302df68": ("unique_direct_match", "T", "NYSE", "issuer", "Snowflake 通話紀錄"),
    "dac6694be961934b": ("confirmed_controlled_subsidiary", "TREE", "Nasdaq", "subsidiary",
                         "QuoteWizard 為 LendingTree 子公司；比對器誤配 DTST，人工更正"),
    "ea2be95a4465a2ff": ("unique_direct_match", "RXT", "Nasdaq", "issuer", ""),
    "f56c2a3ee5f40e97": ("unique_direct_match", "AAP", "NYSE", "issuer", "Snowflake；駭客宣稱"),
    "ff7aac44b128b05e": ("unique_direct_match", "STT", "NYSE", "issuer", ""),
    "h4k3f9g0j2l1m8n5": ("unique_direct_match", "CHKP", "Nasdaq", "issuer", "公開宣稱在 2025-03-30"),
    "hj6ybqe5niign7ol": ("unique_direct_match", "ADT", "NYSE", "issuer", ""),
    "j4m8v2c9p1x7r5k3": ("unique_direct_match", "IHRT", "Nasdaq", "issuer", "通報信在 2025 年"),
    "q1m7x4v9c2t8r5k0": ("unique_direct_match", "AVGO", "Nasdaq", "issuer", "ADP 合作商遭勒索，Broadcom 員工資料外洩"),
    "t9h4m2k8v5q1r7sd": ("unique_direct_match", "HCSG", "Nasdaq", "issuer", "通報在 2025 年"),
    "uyq4ac78ji44aa6k": ("unique_direct_match", "F", "NYSE", "issuer", "駭客宣稱"),
    "v9r3c2m1t8p7a6n5": ("unique_direct_match", "BTM", "Nasdaq", "issuer", ""),
    "w4y6g21drxuq37q4": ("confirmed_controlled_subsidiary", "MET", "NYSE", "subsidiary", "Fondo Genesis（厄瓜多子公司），MetLife 證實"),
    "w8s8pn69qqpzmwqm": ("unique_direct_match", "LKQ", "Nasdaq", "issuer", "加拿大事業單位"),
    "3e746434f5e6214b": ("unique_direct_match", "DIS", "NYSE", "issuer", "NullBulge 外洩 Slack 資料"),
}
# 候選中有對到發行人名稱、但不符合納入條件者
OTHER = {
    "936bd7e6264ea033": ("delisted_before_event", "NJ", "Nidec ADS 已於 2016-05-02 自 NYSE 下市，僅 OTC"),
    "d0e45cfec5a99017": ("not_us_exchange_listed", "", "VARTA AG 在法蘭克福上市，與 Energizer 無控股關係"),
    "ecm4owtdhk85954f": ("not_us_exchange_listed", "", "Beeline 俄羅斯業務 2023 年已由 VEON 出售；BLNE 為無關公司"),
    "tx1y4e73dp9v248j": ("issuer_not_exchange_listed_at_event", "LIF",
                         "Life360 於 2024-06 才在 Nasdaq 上市，事件時（2024-03）只在 ASX"),
    "c91e2a7f4b6d3e8a": ("nonvictim_role", "COIN", "冒充 Coinbase 的釣魚，受害者是使用者"),
    "09f332369c24c2c8": ("issuer_not_exchange_listed_at_event", "MGI", "MoneyGram 2023-06 已被 Madison Dearborn 私有化下市"),
    "e8e188af9fd7da97": ("issuer_not_exchange_listed_at_event", "PNRA", "Panera Bread 2017 年已被 JAB 私有化"),
    "15bbef62a6393e0a": ("issuer_not_exchange_listed_at_event", "RAD", "Rite Aid 2023-10 破產後自 NYSE 下市"),
}


def main():
    write_listing(2024, CONFIRMED, OTHER)


if __name__ == "__main__":
    main()
