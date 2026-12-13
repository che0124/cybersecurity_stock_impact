# v4 日期規則（把 joseph 的規則寫成固定程序）

依據：main `README.md` 第 10 行。`announcement_date` 採可查證的同一事件最早公開報導、公司公告或監管公示日期。休市日或盤後發布順延到下一個交易日。監管清冊只列通報日的，以通報日代替。

v4 不改變這個規則，只把搜尋程序固定下來，並多記錄來源類型與證實日。

## 1. 定義

- **公開揭露：** 公開來源中，第一次指名該發行人（或其受控子公司、品牌）受到**這一起**事件影響。
  - 駭客在洩漏站上的宣稱也算，與 main 相同。
  - 只描述攻擊手法、沒有指名受害者的報導不算。
- **同一事件：** 同一發行人在同一起事件中的多筆 UMD 紀錄，合併為一筆，取最早日期。
  - 不同事件分開計算。
  - 同一股票在同一分析交易日只保留一筆，與 main 相同。

## 2. 起點

UMD 的 `event_date`、`source_url`、`description`。2025 年以前沒有 `reported_date`。

## 3. 固定搜尋順序

每一層都要查，最後取所有層中最早的日期，不是查到就停。

| 層 | 來源 | 來源類型代碼 |
|---|---|---|
| 1 | SEC EDGAR：8-K（1.05、7.01、8.01）、6-K、10-Q/10-K 提及；EDGAR 全文檢索 | `sec` |
| 2 | 公司官網、投資人關係、新聞稿、官方聲明、客戶通知信 | `company` |
| 3 | 監管機關：州檢察長資料外洩清冊（CA、ME、VT、MA、WA、TX、IN、IA、NH、MT、OR 等）、HHS OCR 通報網站；外國發行人查所在國監管機關 | `regulator` |
| 4 | 固定媒體：Reuters、Bloomberg、WSJ、AP、BleepingComputer、The Record、SecurityWeek、TechCrunch、Cybersecurity Dive、DataBreaches.net；外加 UMD 的 `source_url` | `media` |
| 5 | 勒索軟體洩漏站追蹤網站：ransomware.live、RansomLook，以及 main 曾使用的 galaxywarden、dexpose、socradar | `claim` |

**時間上限：** 每筆事件最多 4 次搜尋。查不到更早的來源時，用 UMD `source_url` 的發布日期。

## 4. 記錄欄位

| 欄位 | 內容 |
|---|---|
| `announcement_date` | 各層中最早的公開日（主分析用） |
| `first_source_type`、`first_source_url` | 最早來源的類型與網址 |
| `first_time_et` | 美東時間，例如 `16:05`；不知道就留空 |
| `t0` | 分析交易日（見第 5 節） |
| `date_status` | `exact`（有時間）、`day_only`（只有日期）、`registry_proxy`（清冊通報日代替）、`umd_source_only`（只找到 UMD 來源） |
| `confirm_date`、`confirm_source_url` | 公司或監管機關第一次證實的日期（敏感度分析用）；沒有證實就留空 |

## 5. 分析交易日（t0）

- 非交易日公開：順延到下一個交易日。
- 已知時間，且在美東 16:00 以後：順延到下一個交易日。
- 時間不明：用公開當日。這與 main 的「依現有資料暫定 t0」相同；以 `date_status` 標示。
