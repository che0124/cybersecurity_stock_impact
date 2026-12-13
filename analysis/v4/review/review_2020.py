"""Phase 7（2020）b：候選的人工上市查核（盲化：只看組織名稱、UMD 描述與公開資料，不看任何報酬）。

規則同 review_2022.py。代號：改代號者用現行代號（Embraer ERJ→EMBJ、J2 Global→ZD、Brookfield BAM→BN、
ViacomCBS→SKYD，與 main 一致）；已下市者用事件當時代號（ATVI、CZZ、MGLN、TWTR、VOXX、RCM、MGI、SCS、
CTXS、FEYE、SWI、VMW、CAJ 2023 下市、ORAN 2024 下市）。

另立一類 `disclosed_before_period`：UMD 紀錄是更早已公開事件的後續（判決、認罪）或年份誤植，
依 date_rule 第 1 節「同一事件取最早公開日」會落在 2020 年以前，研究期之外。

    python analysis/v4/review/review_2020.py → review/listing_2020.csv
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from lib import write_listing  # noqa: E402

U, S, N = "unique_direct_match", "confirmed_controlled_subsidiary", "confirmed_name_or_parent"
NY, NQ = "NYSE", "Nasdaq"
# slug: (listing_status, symbol, exchange, relation, note)
CONFIRMED = {
    # ---- 營運影響（Disruptive / Mixed）
    "17143b7e0528ff1f": (U, "EME", NY, "issuer", "Ryuk 勒索"),
    "7e4f3a662f85bde1": (U, "NRC", NQ, "issuer", "NRC Health = National Research Corp"),
    "83d27cfc91488459": (S, "GCI", NY, "subsidiary", "The National（蘇格蘭）屬 Newsquest，Gannett 子公司；比對器誤配，人工更正"),
    "8d551993c484abae": (S, "ATVI", NQ, "subsidiary", "Blizzard 事件時為 Activision Blizzard 子公司（2023 年被 MSFT 收購下市）"),
    "dc5dc6b60ba20c52": (U, "CB", NY, "issuer", "Maze 宣稱"),
    "660595497f9e2763": (U, "GDDY", NY, "issuer", "客服員工遭魚叉式釣魚，竄改客戶 DNS 紀錄"),
    "6f4510b8d1162922": (N, "CZZ", NY, "issuer", "Cosan Ltd 事件時在 NYSE（2021 年併入 Cosan S.A. 下市）"),
    "bccdc624c47d0cea": (U, "TXG", NQ, "issuer", "Sodinokibi 勒索"),
    "a8574193c3fedfe6": (N, "MGLN", NQ, "issuer", "Magellan Health（2022 年被 Centene 收購下市）"),
    "89243f6e385cbeb8": (N, "EA", NQ, "issuer", "EA Sports 為 Electronic Arts 品牌"),
    "8ed55ffa09379235": (U, "CTSH", NQ, "issuer", "Maze 勒索"),
    "4858180fd9096e21": (N, "SEAC", NQ, "issuer", "Sodinokibi 勒索"),
    "637732ede666486d": (U, "PBI", NY, "issuer", "Maze；同年第二次"),
    "836979c797110170": (U, "DBD", NY, "issuer", "ProLock 勒索"),
    "928149e3a8248ae8": (U, "WTI", NY, "issuer", "Nefilim 宣稱"),
    "4055a5f050d4e7c0": (U, "CNDT", NQ, "issuer", "Maze 勒索"),
    "ba07a216101766dd": (N, "HMC", NY, "issuer", "Honda ADR 在 NYSE"),
    "25768ea964b708dd": (U, "SPNS", NQ, "issuer", "Sapiens 本身在 Nasdaq 上市（比對器配到母公司 Formula Systems，人工更正）"),
    "9e18cebb857315b2": (U, "MXL", NY, "issuer", "Maze 勒索"),
    "1b8525e2db3d5c41": (U, "XRX", NQ, "issuer", "Maze 列名"),
    "852e90111f49b295": (N, "ORAN", NY, "issuer", "Orange Business Services 為 Orange 部門；ADS 2024-10 才自 NYSE 下市"),
    "f36d552be7cc4964": (N, "VOXX", NQ, "issuer", "勒索；VOXX 2025 年被收購下市"),
    "61bb100cfa3059a5": (U, "NET", NY, "issuer", "Cloudflare 自述偵測並緩解 DDoS"),
    "1a1c575555ca32cd": (N, "TWTR", NY, "issuer", "高知名度帳號遭劫持（Twitter 2022 年下市，用當時代號）"),
    "b7961fd01b5d77ef": (U, "BLKB", NQ, "issuer", "Blackbaud 勒索"),
    "9f5d0730f219b650": (U, "TEO", NY, "issuer", "REvil 勒索"),
    "4c06a188015d3751": (U, "AMPH", NQ, "issuer", "DoppelPaymer 外洩"),
    "c92e360da2d0f360": (U, "GRMN", NY, "issuer", "WastedLocker 勒索"),
    "8d61cb7cd910e836": (U, "MAT", NQ, "issuer", "勒索；部分業務功能受影響"),
    "5fb7628d5686da27": (N, "CAJ", NY, "issuer", "Canon ADS 2023-03 才自 NYSE 下市"),
    "263646b3a5b7735e": (U, "VIRT", NQ, "issuer", "BEC 詐騙損失 690 萬美元"),
    "a6c7496f8aee3904": (N, "RCM", NQ, "issuer", "R1 RCM 勒索"),
    "a8fc02f9e0ab9a92": (N, "CCL", NY, "issuer", "Carnival 旗下品牌遭勒索（8-K）"),
    "6604610efb22d04c": (U, "GEO", NY, "issuer", "GEO Group 勒索；比對器誤配 GM，人工更正"),
    "e0633e08ce66a68d": (S, "BN", NY, "subsidiary", "Brookfield Residential 2015 年起為 Brookfield Asset Management（現 BN）全資子公司"),
    "205b5fe917449443": (N, "MGI", NQ, "issuer", "勒索型 DDoS（MoneyGram 2023 年私有化下市）"),
    "96b6d5c32d066d7f": (U, "PYPL", NQ, "issuer", "勒索型 DDoS；Venmo、Braintree 同一事件併入此筆"),
    "d191dc508cd5c23c": (N, "CSCO", NQ, "issuer", "前員工刪除 WebEx Teams 虛擬機；DOJ 2020 年起訴與認罪才公開"),
    "a50e9b4eb4f128ae": (U, "EQIX", NQ, "issuer", "Netwalker 勒索"),
    "45421bad3fc610df": (U, "IPGP", NQ, "issuer", "勒索干擾營運"),
    "b3a37e4128b17b43": (U, "TYL", NY, "issuer", "勒索"),
    "40801a01c7feefa7": (U, "AJG", NY, "issuer", "勒索（8-K）"),
    "0e1ce57217b63cf5": (U, "UHS", NY, "issuer", "Ryuk 勒索，醫院系統停機"),
    "09298b001dda197a": (N, "SCS", NY, "issuer", "Ryuk 勒索（Steelcase 2025 年被 HNI 收購下市）"),
    "64306c33e5670568": (U, "MTX", NY, "issuer", "勒索"),
    "2813534ddfcf85ac": (U, "COLD", NY, "issuer", "勒索"),
    "73b9b88d42a20752": (N, "MANU", NY, "issuer", "勒索"),
    "d396cba7077c3491": (U, "EMBJ", NY, "issuer", "RansomExx；Embraer 代號 ERJ→EMBJ 同一證券"),
    "33d158f683731cb5": (U, "SPOT", NY, "issuer", "藝人頁面遭劫持"),
    "038af1ca0470f7d4": (S, "INTC", NQ, "subsidiary", "Habana Labs 2019-12 起為 Intel 子公司"),
    "b94ce6d71e5292d7": (U, "FWRD", NQ, "issuer", "Hades 勒索"),
    "6f929c37777c4eef": (N, "CTXS", NQ, "issuer", "Citrix ADC 遭 DDoS 放大濫用（Citrix 2022 年私有化下市）"),
    "24dcbe3a946e04ec": (U, "WHR", NY, "issuer", "Nefilim 勒索"),
    "a98b7e5f4cf15676": (S, "CCL", NY, "subsidiary", "AIDA Cruises 為 Carnival 品牌；取消部分航程"),
    # ---- Exploitive
    "7d5b7fc4fbbff387": (N, "RAMP", NY, "issuer", "員工 Facebook 帳號遭劫持進入 Business Manager"),
    "94011cd00df09bfa": (N, "GDEN", NQ, "issuer", "釣魚"),
    "4794a910f4be02d6": (U, "MGM", NY, "issuer", "1,060 萬筆住客資料在論壇公開"),
    "46922334ead66761": (U, "PYPL", NQ, "issuer", "PayPal 漏洞遭利用盜刷德國用戶"),
    "ca8044ab2ce0eaa2": (S, "WBA", NQ, "subsidiary", "Boots 為 Walgreens Boots Alliance 子公司"),
    "35d36d36b640b239": (N, "CCL", NY, "issuer", "Holland America、Princess 釣魚"),
    "bc752e5f7ca3ecb3": (S, "TU", NY, "subsidiary", "Koodo 為 Telus 品牌"),
    "d3304a108c3bbacd": (U, "GNW", NY, "issuer", "代理人帳號遭撞庫"),
    "9513cb7ed2857fd4": (U, "GDDY", NY, "issuer", "主機帳號 SSH 遭未授權存取"),
    "3c05fe5b5d34cfa1": (U, "CHGG", NY, "issuer", "員工資料外洩"),
    "4f7ba592ad9efd8c": (U, "MSFT", NQ, "issuer", "ShinyHunters 宣稱竊取私有 GitHub repo"),
    "c069531887445234": (U, "GILD", NQ, "issuer", "伊朗相關駭客鎖定員工"),
    "b52699437f7ce8cd": (U, "MSFT", NQ, "issuer", "Azure ML 叢集遭劫持挖礦"),
    "49dfac6af450b287": (U, "TWLO", NY, "issuer", "S3 bucket 設定錯誤，SDK 遭竄改"),
    "f34fde3c3f6e751e": (U, "MRNA", NQ, "issuer", "中國駭客鎖定"),
    "63d4e58cb9caa8e1": (U, "INTC", NQ, "issuer", "20 GB 內部文件外洩"),
    "f24ee8c1b08dc39f": (U, "BF.B", NY, "issuer", "Brown-Forman 用 B 股（流通較大）"),
    "eb0d73f07f0cf077": (S, "SAN", NY, "subsidiary", "Santander Bank N.A. ATM 漏洞遭利用；Banco Santander ADR 在 NYSE"),
    "34fd9908187e06b3": (U, "PYPL", NQ, "issuer", "PayPal 帳號遭入侵（青少年被捕）"),
    "9e1b425af686d835": (S, "TWLO", NY, "subsidiary", "SendGrid 2019 年起為 Twilio 子公司"),
    "bb58ed7d8424dcf5": (U, "WMG", NQ, "issuer", "Magecart；WMG 2020-06 已上市"),
    "1549801f9989943d": (U, "SHOP", NY, "issuer", "支援團隊內鬼"),
    "9aeefd1aa38f42f1": (S, "WMT", NY, "subsidiary", "Sam's Club 為 Walmart 部門"),
    "557c112892276d22": (S, "VFC", NY, "subsidiary", "The North Face 為 VF 品牌"),
    "5ce8892277d128a2": (U, "RDY", NY, "issuer", "Dr. Reddy's ADR 在 NYSE"),
    "8664864dc84fb0ee": (S, "SAN", NY, "subsidiary", "PagoFX 為 Santander 子公司"),
    "3d26ecb4895c6d91": (N, "AMZN", NQ, "issuer", "員工外洩客戶 email"),
    "0914aef2d4b15cd8": (S, "ZD", NQ, "subsidiary", "Mashable 為 J2 Global（現 Ziff Davis，代號 JCOM→ZD）子公司"),
    "e0ff83376fc20738": (S, "KR", NY, "subsidiary", "Home Chef 2018 年起為 Kroger 子公司"),
    "9d8d8c61b08642b4": (S, "SKYD", NQ, "subsidiary", "Pluto TV 2019 年起為 ViacomCBS 子公司；代號比照 main（VIAC→PARA→SKYD 同一 Class B）"),
    "3c03e379c32d1a02": (U, "AZN", NQ, "issuer", "北韓相關駭客鎖定"),
    "c27525a7d3c5d82b": (S, "BABA", NY, "subsidiary", "Lazada 為阿里巴巴控股子公司"),
    "1d47ab70804ecb59": (U, "BDC", NY, "issuer", "員工與合作夥伴資料遭竊"),
    "5cdd448bc30a478d": (N, "FEYE", NQ, "issuer", "紅隊工具遭竊（FireEye→Mandiant 2022 年被收購下市，用當時代號）"),
    "2d9bf888130ca451": (N, "SWI", NY, "issuer", "SolarWinds 供應鏈攻擊（2025 年私有化下市）"),
    "76dbbe91121bad8c": (U, "MSFT", NQ, "issuer", "SolarWinds 駭客入侵內部網路"),
    "8797bb794f5d872b": (U, "CSCO", NQ, "issuer", "SolarWinds 駭客入侵"),
    "2390de8ee1ad0886": (N, "VMW", NY, "issuer", "SolarWinds 相關入侵（VMware 2023 年被 Broadcom 收購下市）"),
    "df096e6fbcfadc73": (S, "FRHC", NQ, "subsidiary", "Freedom Finance 為 Freedom Holding 子公司"),
    "682031a4f33b0bc4": (U, "ACB", NY, "issuer", "員工資料外洩"),
    "39988e16077f16d5": (U, "TMUS", NQ, "issuer", "CPNI 外洩約 20 萬人"),
}
OTHER = {
    # 同一事件重複列
    "fc4c3dffc3dd7c08": ("duplicate_record", "SPNS", "與 25768ea964b708dd 同一事件"),
    "a276e7c822d2cb35": ("duplicate_record", "PYPL", "Venmo 勒索型 DDoS，與 PayPal 96b6d5c32d066d7f 同一事件"),
    "c5ee3be1a7300a55": ("duplicate_record", "PYPL", "Braintree 勒索型 DDoS，與 PayPal 96b6d5c32d066d7f 同一事件"),
    "4b266addde0202c7": ("duplicate_record", "SWI", "SUPERNOVA 揭露與 SolarWinds 2d9bf888130ca451 同一事件群、窗口重疊"),
    # 公開日早於研究期
    "be777220e317494b": ("disclosed_before_period", "MU", "UMC 認罪；Micron 營業秘密遭竊 2018 年起訴時已公開"),
    "c97dc77d9a311f57": ("disclosed_before_period", "MSFT", "前員工竊取禮品卡；2019-07 逮捕時已公開"),
    "f9afc3cf4bb8c40c": ("disclosed_before_period", "MSFT", "SEA 公開 Microsoft 向 FBI 收費發票為 2014 年事件，UMD 年份誤植"),
    # 事件時未在美國交易所上市
    "62c994af85b89543": ("issuer_not_exchange_listed_at_event", "CNCK", "Coincheck 2024 年才經 SPAC 在 Nasdaq 上市"),
    "2856b78905681aa2": ("issuer_not_exchange_listed_at_event", "RBLX", "Roblox 2021-03 才上市"),
    "67cf084316be3c65": ("issuer_not_exchange_listed_at_event", "COIN", "Coinbase 2021-04 才上市"),
    "2c6de5ba475a902b": ("issuer_not_exchange_listed_at_event", "RDDT", "Reddit 2024 年才上市"),
    "0bd687af5d17563e": ("issuer_not_exchange_listed_at_event", "SKHY", "SK hynix 事件時只在韓國上市"),
    "de3beec0ac602e80": ("issuer_not_exchange_listed_at_event", "SANG", "Sangoma 2021 年才在 Nasdaq 上市；事件時只在 TSXV"),
    "54afb123aa322a22": ("issuer_not_exchange_listed_at_event", "SWVL", "Swvl 2022 年才經 SPAC 上市"),
    "ce6652af2696f682": ("issuer_not_exchange_listed_at_event", "WOOF", "Petco 2021-01 才 IPO"),
    "7324cdca5b9b2334": ("issuer_not_exchange_listed_at_event", "RCBC", "River City Bank 2026-08 才在 Nasdaq 上市；事件時在 OTC"),
    # 事件前已下市
    "8043874177cc8b75": ("delisted_before_event", "BKS", "Barnes & Noble 2019-08 私有化"),
    "8d8beff6916141fc": ("delisted_before_event", "SPLS", "Staples 2017 年私有化"),
    "584368c41f597650": ("delisted_before_event", "SHLD", "Sears Holdings 2018 年破產下市，Kmart 2019 年售予 Transformco"),
    # 非美國交易所上市
    "098f36b218db8cdd": ("not_us_exchange_listed", "", "NEC 只在東京（OTC ADR）"),
    "9f3f211589a2afa0": ("not_us_exchange_listed", "", "Tesco 只在 LSE"),
    "9b5759475b957d99": ("not_us_exchange_listed", "NTT", "NTT ADR 2017 年已自 NYSE 下市"),
    "7effea4696557ecc": ("not_us_exchange_listed", "NTDOY", "Nintendo 只在 OTC"),
    "e3172010d99ee2b0": ("not_us_exchange_listed", "", "Leonardo S.p.A. 只在米蘭（DRS 2022 年才上市）"),
    "06184edd3aa936ce": ("not_us_exchange_listed", "", "Fresenius SE 只在法蘭克福（OTC ADR）；FMS 為其子公司，非 UMD 指名的組織"),
    "994453a27d5c8acd": ("not_us_exchange_listed", "", "Light S.A. 只在 B3；Cemig 非控股"),
    "43e745829cd81465": ("not_us_exchange_listed", "", "Lion（澳洲飲料）屬 Kirin，Kirin 只在東京"),
    "dc9d747434f2d910": ("not_us_exchange_listed", "BIRG", "Bank of Ireland 事件時無美國交易所上市；且為罰款新聞"),
    # 非受害角色
    "89642a51ed2c7756": ("nonvictim_role", "UPS", "約 100 家 The UPS Store 加盟店"),
    "e7622d9f2bac1eff": ("nonvictim_role", "INTC", "Wind River 2018 年已由 Intel 出售給 TPG（Aptiv 2022 年才收購）"),
    "4ceba284a85850e9": ("nonvictim_role", "BCS", "Absa 2017 年起 Barclays 已非控股"),
    "14c790e62cf37662": ("nonvictim_role", "WFC", "冒充 Wells Fargo 的釣魚活動，對象為客戶，非公司系統"),
    "4c9387d40f9cc830": ("nonvictim_role", "WFC", "同上（重複列）"),
    "3fdf071bc37ab0dd": ("nonvictim_role", "BAC", "冒充 Bank of America 的釣魚活動，對象為客戶"),
    "9d83cb79820a88fd": ("nonvictim_role", "BAC", "同上（重複列）"),
}


def main():
    write_listing(2020, CONFIRMED, OTHER)


if __name__ == "__main__":
    main()
