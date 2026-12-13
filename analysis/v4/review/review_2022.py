"""Phase 7（2022）b：候選的人工上市查核（盲化：只看組織名稱、UMD 描述與公開資料，不看任何報酬）。

規則同 review_2023.py：UMD organization 必須指向上市公司本身、受控制子公司或品牌；
加盟店、授權經營者、未控股合資公司不算（例如 Starbucks Singapore、McDonald's Costa Rica、PT Astra Honda Motor）。
同一事件重複列兩筆者只納入一筆，另一筆列 duplicate_record。
代號：改代號者用現行代號；已下市者用事件當時代號（TWTR、ZEN、ONEM、BBBY、SOND）。

    python analysis/v4/review/review_2022.py → review/listing_2022.csv
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from lib import write_listing  # noqa: E402

U, S, N = "unique_direct_match", "confirmed_controlled_subsidiary", "confirmed_name_or_parent"
NY, NQ, AM = "NYSE", "Nasdaq", "NYSE American"
DUP = "duplicate_record"
# slug: (listing_status, symbol, exchange, relation, note)
CONFIRMED = {
    # ---- 營運影響（Disruptive / Mixed）
    "df3cb17736425c0f": (N, "AYI", NY, "issuer", "Acuity Brands（2025 改名 Acuity Inc.，代號不變）"),
    "3633e8887ae68588": (U, "AMD", NQ, "issuer", "RansomHouse 宣稱"),
    "b27fccc8e979db2b": (U, "AGCO", NY, "issuer", "勒索軟體影響部分生產設施"),
    "b2a776a506d1eb9c": (U, "AGCO", NY, "issuer", "Black Basta 洩漏宣稱（與 05-05 事件不同日）"),
    "5bc0b41c6e104aa8": (U, "BA", NY, "issuer", "Killnet DDoS 宣稱"),
    "be5d5551300b862b": (N, "DOOO", NQ, "issuer", "BRP Inc. 在 Nasdaq 代號 DOOO（比對器列 DOO 為 TSX 代號）"),
    "a9406efec70a883e": (S, "CMCSA", NQ, "subsidiary", "Xfinity 為 Comcast 品牌"),
    "f2f20aad0562bbbc": (U, "DVN", NY, "issuer", "Killnet DDoS 宣稱（官網）"),
    "277912eef48667fc": (S, "DIS", NY, "subsidiary", "Disneyland 社群帳號遭盜用"),
    "9c6dfd2d07073832": (S, "ESLT", NQ, "subsidiary", "Elbit Systems of America 為 Elbit Systems 子公司"),
    "d3b26135ce9b1207": (U, "ESI", NY, "issuer", ""),
    "f8194492eabdbe04": (U, "E", NY, "issuer", "Eni ADR 在 NYSE"),
    "654945e0dd26f0f7": (U, "EXPD", NQ, "issuer", ""),
    "6c2f7ce10aaad971": (U, "FUBO", NY, "issuer", "世界盃串流中斷"),
    "6e55f2b5d7d219ed": (U, "JOB", AM, "issuer", ""),
    "89f3fe1f19c03d01": (U, "GLOB", NY, "issuer", "Lapsus$"),
    "b5302436f806a3d7": (N, "HBI", NY, "issuer", "Hanesbrands 事件時在 NYSE（比對器 wikidata_hist）"),
    "238545c29b25da17": (U, "ITT", NY, "issuer", "NoName057(16) DDoS 宣稱"),
    "96235c09b6e7d736": (U, "JAKK", NQ, "issuer", ""),
    "7d87775d56177c20": (S, "BA", NY, "subsidiary", "Jeppesen 為 Boeing 全資子公司"),
    "cb4b54f9be66d206": (U, "JPM", NY, "issuer", "KillNet DDoS 宣稱"),
    "03fe076ef70686f2": (S, "VEON", NQ, "subsidiary", "Kyivstar 為 VEON 子公司（Kyivstar Group 2025 年才上市）"),
    "382e2c3005de8a7e": (U, "LMT", NY, "issuer", "Killnet DDoS 宣稱"),
    "c6cc63ae80875639": (U, "MCD", NY, "issuer", "Snatch 宣稱"),
    "f848d8d82bfe34fb": (S, "NWSA", NQ, "subsidiary", "New York Post 為 News Corp 旗下"),
    "42125f015bd81d8a": (U, "OMCL", NQ, "issuer", ""),
    "db2b502218948d17": (U, "PH", NY, "issuer", "Conti 洩漏"),
    "506f1c36363d0e22": (U, "PBYI", NQ, "issuer", ""),
    "b3736d24801d8eca": (U, "SPOT", NY, "issuer", "Mirai DDoS 宣稱（客服網頁）"),
    "d011cbd237f31f50": (U, "THC", NY, "issuer", ""),
    "40df0a4496e30ec1": (U, "KO", NY, "issuer", "Stormous 宣稱"),
    "d598cd7a4c117543": (S, "LYV", NY, "subsidiary", "Ticketmaster 為 Live Nation 子公司"),
    "6bae8871a3d4350b": (U, "VSAT", NQ, "issuer", "KA-SAT 地面設施攻擊"),
    "f2e15a04f4ee620f": (S, "VOD", NQ, "subsidiary", "Vodafone Portugal 為 Vodafone Group 子公司（ADR 在 Nasdaq）"),
    # ---- Exploitive
    "ef324fbe9f308044": (S, "TTWO", NQ, "subsidiary", "2K 為 Take-Two 旗下發行品牌"),
    "83d94fd587f94606": (U, "ACI", NY, "issuer", ""),
    "b4dd4814d3fda063": (U, "AAL", NQ, "issuer", ""),
    "b0fcbe28b67d091a": (U, "AMP", NY, "issuer", ""),
    "352e1f4ddd796e62": (U, "AON", NY, "issuer", "02-25 網路攻擊"),
    "34079496b3a005f3": (U, "AON", NY, "issuer", "05-27 州通報（與 02-25 事件不同日）"),
    "8e59fe9e2fa743de": (S, "OMI", NY, "subsidiary", "Apria 2022-03-29 被 Owens & Minor 收購（比對器誤配 HCSG，人工更正）"),
    "07ad81a6cc275fd0": (U, "ARHS", NQ, "issuer", "2021-11 上市"),
    "804f38c78da33f00": (U, "T", NY, "issuer", "Everest 兜售存取宣稱"),
    "f6720ad58f2bb2ef": (S, "OKTA", NQ, "subsidiary", "Auth0 為 Okta 子公司"),
    "480476d73920314f": (N, "BBBY", NQ, "issuer", "Bed Bath & Beyond 事件時在 Nasdaq，2023 年破產下市"),
    "d510a817a59e83bb": (S, "MAR", NQ, "subsidiary", "Marriott 證實旗下 BWI Airport 物業遭入侵"),
    "30ea7a47138110c6": (U, "CWH", NY, "issuer", ""),
    "37c72230c10159ed": (U, "CLBT", NQ, "issuer", "2021-08 上市"),
    "702b1a63b3e5566c": (U, "CSCO", NQ, "issuer", ""),
    "22ccb82a18fd2e0b": (U, "NET", NY, "issuer", "Twilio 同類簡訊釣魚"),
    "c67a266980fe5a67": (U, "DVA", NY, "issuer", ""),
    "84f92d0ad71249d4": (U, "DB", NY, "issuer", "0x_dump 宣稱"),
    "2574f2a0ca80c565": (U, "DOCN", NY, "issuer", "Mailchimp 事件波及"),
    "63c493e9b1d65fcb": (U, "DIOD", NQ, "issuer", ""),
    "45737c84a0526485": (U, "DASH", NQ, "issuer", "Twilio 事件波及"),
    "6b1bf310b5e83f78": (U, "DKNG", NQ, "issuer", "撞庫攻擊"),
    "46dac63281221094": (U, "DBX", NQ, "issuer", ""),
    "5dee81fcf3ede3e8": (S, "CI", NY, "subsidiary", "Express Scripts 2018 年起為 Cigna 子公司"),
    "7ed7556113cb640b": (U, "RACE", NY, "issuer", "子網域遭劫持"),
    "30a8697a6a19f3bc": (U, "GEN", NQ, "issuer", ""),
    "d02ae073d66ec0d6": (U, "GM", NY, "issuer", "撞庫攻擊"),
    "54213a5d1ca5247d": (S, "MSFT", NQ, "subsidiary", "GitHub 為 Microsoft 子公司"),
    "94d0f69b2b96b957": (S, "CRM", NY, "subsidiary", "Heroku 為 Salesforce 子公司"),
    "da3548fd1c2b96a3": (U, "HUBS", NY, "issuer", ""),
    "d8021da8b5e746d9": (U, "IHG", NY, "issuer", "IHG ADR 在 NYSE"),
    "46c38d0119e8425c": (U, "LDOS", NY, "issuer", ""),
    "818384b3ae1ae8fb": (U, "LMT", NY, "issuer", "Killnet 洩漏員工資料宣稱（與 08-01 DDoS 不同事件）"),
    "635af047d72c40e0": (S, "INTU", NQ, "subsidiary", "Mailchimp 2021-11 起為 Intuit 子公司"),
    "97fc7afab16f338a": (U, "MATV", NY, "issuer", "2022-07 由 SWM 與 Neenah 合併成立"),
    "1c1a7f620b29d3c2": (U, "MGM", NY, "issuer", ""),
    "dd5b152e32b00b0d": (U, "MSFT", NQ, "issuer", "Lapsus$"),
    "e7b938b622cf7430": (S, "MS", NY, "subsidiary", "Morgan Stanley Wealth Management"),
    "dbbc7fdff47e85e2": (S, "NNI", NY, "subsidiary", "Nelnet Servicing 為 Nelnet 子公司"),
    "25818fc1e151ffc8": (S, "PEBO", NQ, "subsidiary", "North Star Leasing 為 Peoples Bancorp 全資子公司"),
    "4d8969e9353aba73": (U, "NTRS", NQ, "issuer", ""),
    "990a43567feeeb63": (U, "NVS", NY, "issuer", "Industrial Spy 宣稱"),
    "ce3649e570c5bce5": (U, "NVDA", NQ, "issuer", "Lapsus$"),
    "1fb1290ea5284e5e": (U, "OKTA", NQ, "issuer", "Lapsus$"),
    "0e285403efa86b43": (S, "OPOF", NQ, "subsidiary", "Old Point National Bank 為 Old Point Financial 子公司（比對器誤配 NBHC，人工更正）"),
    "5f35d87087c73ed1": (N, "ONEM", NQ, "issuer", "1Life Healthcare（One Medical）事件時在 Nasdaq，2023-02 被 Amazon 收購"),
    "90cd181df54de0e9": (U, "PYPL", NQ, "issuer", "撞庫攻擊"),
    "cf9ed58fa2886480": (U, "PRTA", NQ, "issuer", ""),
    "508af4fc1f441687": (U, "RXT", NQ, "issuer", "Hosted Exchange 事件"),
    "0a303f58e759fe86": (U, "RHI", NY, "issuer", ""),
    "760d178e17466fc8": (U, "RBLX", NY, "issuer", ""),
    "a5deb932bd110def": (S, "TTWO", NQ, "subsidiary", "Rockstar Games 為 Take-Two 旗下"),
    "67e975f7e54d39df": (N, "RCI", NY, "issuer", "Rogers Communications 在 NYSE 代號 RCI（比對器誤配 ROG，人工更正）"),
    "c81f3c4fd5c91c6e": (U, "SABR", NQ, "issuer", ""),
    "1ca695d8d32bcc98": (S, "CRM", NY, "subsidiary", "Slack 2021-07 起為 Salesforce 子公司"),
    "ff641f6f689245fb": (U, "SOHU", NQ, "issuer", ""),
    "f5481feaef374315": (N, "SOND", NQ, "issuer", "Sonder 2022-01 經 SPAC 上市 Nasdaq，後下市"),
    "ac52c57022039edb": (U, "TMUS", NQ, "issuer", "Lapsus$"),
    "aa8e8295dbe1e168": (S, "VFC", NY, "subsidiary", "The North Face 為 VF 品牌"),
    "a3f6195757492f0f": (U, "TRU", NY, "issuer", ""),
    "65d68e61dd4297d8": (S, "TRU", NY, "subsidiary", "TransUnion South Africa"),
    "0a4c94b86b87c4e6": (U, "TWLO", NY, "issuer", ""),
    "baefb766ffd2fb9b": (N, "TWTR", NY, "issuer", "Twitter 事件時在 NYSE（2022-10-28 下市）"),
    "ffb0c94807bf30a4": (N, "UHAL", NQ, "issuer", "AMERCO（今 U-Haul Holding）事件時在 Nasdaq，代號 UHAL"),
    "5afa1a79bbe8dadf": (U, "UBER", NY, "issuer", "Lapsus$"),
    "70bdd0cd50b81414": (S, "UNH", NY, "subsidiary", "United HealthCare Services 為 UnitedHealth 子公司（比對器誤配 HCSG，人工更正）"),
    "1d9da1cf2bf32f39": (U, "VZ", NY, "issuer", "員工資料外洩"),
    "bdef3ff9bbd6e5cb": (U, "VZ", NY, "issuer", "預付卡帳戶遭入侵（與 05-26 不同事件）"),
    "d523ebfc44c8ddd4": (U, "VOD", NQ, "issuer", "Lapsus$ 宣稱"),
    "66b1f7ffe9c54723": (N, "ZEN", NY, "issuer", "Zendesk 事件時在 NYSE，2022-11-22 私有化下市"),
}

OTHER = {
    "6a13f795d1e62d0b": (DUP, "LMT", "與 382e2c3005de8a7e 同一事件重複列"),
    "bc1adf82421ed367": (DUP, "JAKK", "與 96235c09b6e7d736 同一事件重複列"),
    "88e6eb5cfba1dc0d": (DUP, "NET", "與 22ccb82a18fd2e0b 同一事件重複列"),
    "5b025ee3ce47f9da": (DUP, "RHI", "與 0a303f58e759fe86 同一事件重複列"),
    "a88b4baa78951624": ("delisted_before_event", "TWTR", "Twitter 2022-10-28 已下市"),
    "e48b6e99107288ba": ("delisted_before_event", "TWTR", "Twitter 2022-10-28 已下市"),
    "c68ad884c1095d3d": ("delisted_before_event", "WSTC", "West Corporation 2017 年私有化"),
    "25fb10186c0eced0": ("issuer_not_exchange_listed_at_event", "LIFE", "Ethos Group（汽車金融）非 Ethos Technologies；兩者事件時都未上市"),
    "13ce9d4f83a3b60c": ("issuer_not_exchange_listed_at_event", "LIFE", "Ethos Technologies 事件時未上市"),
    "30449c7617e863e7": ("issuer_not_exchange_listed_at_event", "KVYO", "Klaviyo 2023-09 才上市"),
    "fcea3d11daab5163": ("issuer_not_exchange_listed_at_event", "KVYO", "Klaviyo 2023-09 才上市"),
    "a9cb5bc37e5d0c84": ("not_trading_at_event", "QIWI", "Nasdaq 自 2022-02-28 暫停俄羅斯 ADR 交易"),
    "cbb563f83fbff7be": ("nonvictim_role", "HTZ", "Donlen 2021-03 已由 Hertz 售予 Athene，事件時非 Hertz 子公司"),
    "0d9a3712df012702": ("nonvictim_role", "HMC", "PT Astra Honda Motor 為 Honda 與 Astra 各半的合資，非受控制子公司"),
    "ec8cad524852b22c": ("nonvictim_role", "MCD", "McDonald's Costa Rica 由加盟經營者營運，非 MCD 子公司"),
    "c0cc97c5a47d8d4b": ("nonvictim_role", "SBUX", "Starbucks Singapore 由授權經營者營運，非 SBUX 子公司"),
    "b59a278c36deed41": ("nonvictim_role", "HLT", "加盟飯店自行通報，非 Hilton 本身"),
    "3be705602437c67e": ("nonvictim_role", "T", "organization 為不明信用機構；AT&T 否認資料來自其系統"),
    "707a7de6850f5c92": ("nonvictim_role", "WMG", "Vevo 為 UMG／Sony／Alphabet 合資，非 WMG 子公司"),
    "79ab04ef7805b238": ("issuer_not_exchange_listed_at_event", "SPCX", "SpaceX（Starlink）事件時未上市"),
    "37ddfd4eaf0fb5a4": ("nonvictim_role", "CHTR", "Cox Communications 為未上市的 Cox Enterprises 所有；Wikidata 別名錯誤"),
}


def main():
    write_listing(2022, CONFIRMED, OTHER)


if __name__ == "__main__":
    main()
