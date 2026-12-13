"""Phase 7（2021）b：候選的人工上市查核（盲化：只看組織名稱、UMD 描述與公開資料，不看任何報酬）。

規則同 review_2022.py。代號：改代號者用現行代號（Copel ELP→ELPC、Royal Dutch Shell→SHEL）；
已下市者用事件當時代號（RRD、SWIR、SAVE、WRK、ACOR、MIME、VGR）。

    python analysis/v4/review/review_2021.py → review/listing_2021.csv
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from lib import write_listing  # noqa: E402

U, S, N = "unique_direct_match", "confirmed_controlled_subsidiary", "confirmed_name_or_parent"
NY, NQ, AM = "NYSE", "Nasdaq", "NYSE American"
# slug: (listing_status, symbol, exchange, relation, note)
CONFIRMED = {
    # ---- 營運影響（Disruptive / Mixed）
    "20aafee385b2a42a": (U, "ACN", NY, "issuer", "LockBit 勒索"),
    "98f452e404989124": (U, "CNA", NY, "issuer", "Phoenix Locker 勒索；CNA 本身在 NYSE 上市（Loews 控股）"),
    "7ed7005d351017c2": (U, "CIGI", NQ, "issuer", "Nefilim 宣稱"),
    "1c0da608d111ca0c": (N, "ELPC", NY, "issuer", "Copel ADR 在 NYSE（代號 ELP，現 ELPC）"),
    "80a6111a0d8f94a1": (S, "ODP", NQ, "subsidiary", "CompuCom 事件時為 ODP 子公司（2023 年後出售）"),
    "80df95583e88092a": (U, "GDEN", NQ, "issuer", ""),
    "1383b1a6fbfd8dbc": (U, "GES", NY, "issuer", "DarkSide 列名"),
    "255f15fb51e76a56": (U, "HON", NQ, "issuer", "惡意程式致部分 IT 系統中斷"),
    "12f804876004fb14": (U, "IBEX", NQ, "issuer", "2020-08 上市"),
    "1e1cd5e4dc73d503": (U, "TAP", NY, "issuer", ""),
    "0be6edb78c673477": (S, "OMC", NY, "subsidiary", "Omnicom Media Group 為 Omnicom 旗下"),
    "17f9ed69be3d6312": (U, "RLGT", AM, "issuer", ""),
    "6546b89c569ac59e": (N, "RRD", NY, "issuer", "RR Donnelley 事件時在 NYSE，2022-02 私有化下市"),
    "4c0769fad76543a5": (N, "SWIR", NQ, "issuer", "Sierra Wireless 事件時在 Nasdaq，2023-01 被 Semtech 收購"),
    "f98b8839bdff45ab": (N, "SBGI", NQ, "issuer", "Sinclair Broadcast Group（今 Sinclair, Inc.，代號不變）"),
    "b82a35f5fd366da4": (U, "SNA", NY, "issuer", "Conti 洩漏後揭露"),
    "5a03a5e0f2db7d88": (N, "SAVE", NY, "issuer", "Spirit Airlines 事件時在 NYSE"),
    "a29901c14159fe98": (U, "SUPN", NQ, "issuer", "Hive 勒索"),
    "9267a24b0bec8945": (U, "TTEC", NQ, "issuer", "Ragnar Locker"),
    "760694b78e6d458e": (U, "UGP", NY, "issuer", "Ultrapar ADR 在 NYSE"),
    "b3093bf782702b39": (N, "WRK", NY, "issuer", "WestRock 事件時在 NYSE，2024-07 併入 Smurfit WestRock"),
    # ---- Exploitive
    "49b7943b46c9bdb8": (N, "ACOR", NQ, "issuer", "Acorda 事件時在 Nasdaq"),
    "1668069d34f32f9e": (S, "WMT", NY, "subsidiary", "Bonobos 2017–2023 為 Walmart 子公司"),
    "b5cfb40c097e83fb": (U, "CCL", NY, "issuer", ""),
    "0ebab1f540bb3294": (S, "AMX", NY, "subsidiary", "Claro Brasil 為 América Móvil 子公司"),
    "c814a5aa56035120": (U, "COST", NQ, "issuer", "單一門市側錄器"),
    "0e7bd8a3c5727260": (U, "DHR", NY, "issuer", "Accellion"),
    "380163e7c78b1572": (U, "DOCN", NY, "issuer", "2021-03-24 上市"),
    "5767eaec166ef97e": (S, "VGR", NY, "subsidiary", "Douglas Elliman 2021-12 才分拆上市；事件時為 Vector Group 子公司"),
    "bf067c2eef0ccb4e": (U, "ELMD", AM, "issuer", ""),
    "4dc5ac4b583149e3": (U, "EA", NQ, "issuer", ""),
    "7fda0c6b91bae560": (U, "FHN", NY, "issuer", ""),
    "dc388a10c89d3aaf": (S, "BRK.B", NY, "subsidiary", "GEICO 為 Berkshire Hathaway 子公司"),
    "2cec7df72c608c5a": (U, "GDDY", NY, "issuer", ""),
    "a6bb73d2841f8a01": (S, "CNC", NY, "subsidiary", "Health Net 為 Centene 子公司；Accellion"),
    "f50380720661e753": (U, "HPE", NY, "issuer", "Aruba Central"),
    "e259a5038aecee2b": (S, "INTU", NQ, "subsidiary", "TurboTax 為 Intuit 產品"),
    "5a322af4f57766af": (U, "KR", NY, "issuer", "Accellion"),
    "e63c988b0fbf8688": (U, "MMS", NY, "issuer", ""),
    "7acc90299cd30f1d": (U, "MCD", NY, "issuer", ""),
    "dc0cff943a0299db": (N, "MIME", NQ, "issuer", "Mimecast 事件時在 Nasdaq，2022-05 私有化"),
    "4b28c57fba16515e": (U, "NWSA", NQ, "issuer", ""),
    "e9aa73a6867c4fef": (U, "PFE", NY, "issuer", ""),
    "7168c0f1bd4e97c0": (U, "REGN", NQ, "issuer", "仿冒網域遭查扣"),
    "0abda05abe276ab8": (U, "HOOD", NQ, "issuer", "2021-07 上市"),
    "9026fcbc901afc41": (S, "SHEL", NY, "subsidiary", "Shell（事件時代號 RDS.A/RDS.B，2022-01 改為 SHEL）；Accellion"),
    "03feebba28b75b8c": (U, "TMUS", NQ, "issuer", "SIM swap"),
    "4373ab5ed2c5e791": (U, "TMUS", NQ, "issuer", "1 億筆資料宣稱（與 02-26 不同事件）"),
    "ef2100fb41e9e457": (U, "TSLA", NQ, "issuer", "Verkada 監視器遭入侵，含 Tesla 廠區"),
    "0ce73101903213e7": (U, "UI", NY, "issuer", ""),
    "f75cd6fd0050ac51": (N, "VIV", NY, "issuer", "Vivo 為 Telefônica Brasil 品牌，ADR 在 NYSE"),
    "41eccfe457139d1b": (S, "VOD", NQ, "subsidiary", "Vodafone Egypt 為 Vodafone 控股子公司"),
    "24ac004abf36f927": (U, "WMT", NY, "issuer", "供應商資料託管服務遭入侵"),
    "54b0f49145e28c98": (S, "WM", NY, "subsidiary", "Waste Management 員工健康資料外洩"),
}

OTHER = {
    "9fa498f2437462bc": ("issuer_not_exchange_listed_at_event", "ZGN", "Zegna 2021-12 才經 SPAC 上市"),
    "fccafd2353a7416f": ("issuer_not_exchange_listed_at_event", "ZGN", "Zegna 2021-12 才經 SPAC 上市"),
    "40bb72b509604a41": ("issuer_not_exchange_listed_at_event", "FYBR", "Frontier 2021-04 才脫離破產重新上市；事件時在 OTC"),
    "d5ab3df826a5afc2": ("issuer_not_exchange_listed_at_event", "TMUS", "Mint Mobile 2024 年才被 T-Mobile 收購"),
    "810073608041138a": ("delisted_before_event", "SFLY", "Shutterfly 2019 年私有化"),
    "b6e95f2df75d24b2": ("delisted_before_event", "DEST", "Destination Maternity 2019 年破產下市"),
    "334e7d7a4541d17f": ("delisted_before_event", "DMND", "Diamond Foods 2016 年被收購"),
    "07c4475c19706f40": ("not_us_exchange_listed", "HYMTF", "Hyundai Motor 只在 OTC"),
    "f48c06eb4cd7e136": ("not_us_exchange_listed", "", "Superior Plus 只在 TSX"),
    "160059d14579b6a4": ("not_us_exchange_listed", "", "Tesco 只在 LSE"),
    "bfbce51eda6b6786": ("not_us_exchange_listed", "CSGP", "Domain Group 事件時只在 ASX（CoStar 2025 年收購）"),
    "b7f20e75ef13c452": ("nonvictim_role", "SHEL", "Colonial Pipeline 為多家股東共有，非 Shell 受控制子公司"),
    "aba6b8bb938bf09c": ("nonvictim_role", "DELL", "SonicWall 2016 年已由 Dell 出售"),
    "68faab030804584e": ("nonvictim_role", "STZ", "Matthew Clark Bibendum 屬 C&C Group，非 Constellation"),
    "23a3e08912cef5b3": ("nonvictim_role", "CHH", "Nordic Choice Hotels 為未上市的加盟夥伴"),
    "455e4412a55be778": ("nonvictim_role", "KKR", "Hensoldt 在德國上市，KKR 非控股"),
    "8750e7e5ecca6686": ("nonvictim_role", "PG", "Ferrara Candy 屬未上市的 Ferrero 集團"),
    "acdc383c7b73aa3c": ("nonvictim_role", "DNB", "Dun & Bradstreet Malaysia 是否為 D&B 子公司無法確認，保守排除"),
    "fa48ffb4ba314928": ("nonvictim_role", "AXP", "organization 為持卡人資料，來源不明，非 AmEx 系統"),
}


def main():
    write_listing(2021, CONFIRMED, OTHER)


if __name__ == "__main__":
    main()
