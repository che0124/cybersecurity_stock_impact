# v4 任務清單：延長研究期間

> 依 `docs/research_plan_v4.md` 執行。每項完成後在「執行紀錄」寫下日期、結果、偏離與原因。
> 第一階段只做 2024 年試點。Phase 5 是檢查點，只看筆數決定是否繼續往前做；Phase 6 的分析在資料收集停止後才執行一次。

## 約束

- **不修改的檔案：** `data/`、`output/`、`analyze.py`、`plot_car.py`、`prepare_*.py`、`report_template.md`、根目錄 `README.md`、兩份舊匯出檔，以及 `new data/` 中的原始檔。
- **新檔案位置：** 只放在 `analysis/v4/` 與 `docs/`。網路快取放在 `analysis/v4/.cache/`，已被 gitignore。
- **盲化：** 事件清單（上市比對、日期、類型）與嚴重度編碼，都在**計算 CAR 之前**凍結並記錄雜湊；查核工作表不含任何報酬。
- **Git：** 不 commit、不 push。
- **SEC：** 使用通用 User-Agent，不放個人資訊；請求之間保持間隔（每秒 10 次以下）。
- **Python：** `C:\Users\alanchang\AppData\Local\Python\pythoncore-3.14-64\python.exe -X utf8`。

## Phase 0 準備

- [x] **T0.1 記錄輸入。**
  - 記錄新匯出檔的 SHA-256，並確認它是舊資料的超集合（3,001 筆內容相同）。
  - 寫 `analysis/v4/inputs/SOURCE.md`。
- [x] **T0.2 資料概況。**
  - `profile_v4.py`：依年份統計筆數、欄位缺漏、`original_method` 與事件類型分布。
  - 產生 `output/profile.md`。
- [x] **T0.3 日期規則文件。** 寫 `date_rule.md`：固定搜尋順序、來源類型、盤後規則、證實日欄位。
- [x] **T0.4 分析計畫。**
  - 寫 `analysis_plan_v4.md`，在任何新 CAR 之前寫定：RQ2a、RQ2b、RQ2c、分期檢查、穩健性、停止規則。
  - 揭露事前已知的 v3 結果。

## Phase 1 2024 年試點：候選比對

- [x] **T1.1 抽樣框。**
  - 2024 年全部營運影響紀錄，加上 Exploitive 固定種子抽樣（筆數相同）。
  - 依事件國家分為美國、非美國兩組。
- [x] **T1.2 自動名稱比對。**
  - 下載 SEC 代號表（`company_tickers_exchange.json`）與 EDGAR 公司名稱表，用正規化名稱比對組織名稱。
  - 產生候選清單；沒有候選者標為 `no_direct_match`，與 main 相同。
- [x] **T1.3 驗證比對器。**
  - 拿 main 的 2025–2026 年紀錄測試：main 已納入的 192 筆中，比對器能抓到多少（召回率）。
  - 召回率太低就先調整比對規則，再處理 2024 年。

## Phase 2 2024 年試點：人工查核（盲化）

- [x] **T2.1 上市查核。**
  - 每個候選逐筆確認：事件當時是否在美國交易所上市、母子公司關係、是否為受害者本身。
  - 狀態沿用 main 的類別，並記錄證據連結。
- [x] **T2.2 日期查核。** 依 `date_rule.md` 逐筆查最早公開日、來源類型、證實日與 t0。
- [x] **T2.3 凍結事件清單。** 存成 `events_v4_2024.csv`，記錄 SHA-256。

## Phase 3 行情與控制變數

- [x] **T3.1 行情。**（只抓價格、驗證抓法；新事件的 CAR 等到 Phase 6 才計算）
  - 從 Yahoo 抓個股與 SPY 的還原收盤價，存成 `prices_v4.csv`。
  - **驗證：** 用同一套抓法，重算 main 數筆事件的 CAR，結果要和 main 一致。
- [x] **T3.2 同期 8-K。** 用 SEC submissions 查事件窗內的指定項目，並分出 Item 2.02。（已併入 T7.7 完成；Item 2.02 的區分在 T6.1c 完成）
- [x] **T3.3 財務控制。** 比照 main 的 `prepare_controls` 邏輯：事件前市值與 P/B。（已併入 T7.7 完成，補值與修正見 T7.8、T7.9）

## Phase 4 嚴重度編碼（盲化）

- [x] **T4.1 編碼。**
  - 新營運影響事件依 v3 的 `severity_rules.md` 編碼：核心停擺、層級、停擺時間、勒索軟體。
  - 依據描述與來源，不看 CAR。
  - 凍結並記錄 SHA-256。

## Phase 5 檢查點（不看 CAR）

- [x] **T5.1 試點報告。**（`analysis/v4/checkpoint_2024.md`；等待使用者確認）
  - 報告：命中率、每筆耗時、存續偏差造成的流失、事件類型比例、營運影響事件累計數。
  - 依停止規則（只看筆數，見 `analysis_plan_v4.md`）建議是否繼續做 2023 年，交給使用者確認。
  - 繼續的話，對下一個年份重複 Phase 1–4；停止時才進入 Phase 6。

## Phase 5b 計畫修正（使用者已確認，2026-12-12）

- [x] **T5.2 寫入修正。** analysis_plan_v4.md 第 7 節 A1（固定做到 2020 年）、A2（補充嚴重度編碼）、A3（2020–2023 年 Exploitive 1:1 抽樣）；`coding/severity_rules_supplement.md`。
- [x] **T5.3 程式通用化。** review、dates、freeze、編碼工作表改為依年份執行；2024 年的輸出重跑後雜湊不變。
- [x] **T5.4 2024 年補充編碼。** 23 筆營運影響事件依 A2 編 `core_halt_src`、`downtime_src`，凍結雜湊。

## Phase 5c 計畫修正 A4（使用者已確認，2026-12-12；仍未計算任何新事件的 CAR）

- [x] **T5.5 寫入 A4。** analysis_plan_v4.md 第 8 節：排除 COVID 崩盤影響的事件（寬定義 2020-02-20～2020-04-30），新期間改為 t0 ≥ 2021-04-16；寫明理由、判定方式、對 RQ2b 筆數的影響，以及 2020 年凍結檔保留但不使用。
- [x] **T5.6 SEC 聯絡設定。** 聯絡字串只放在 `analysis/v4/.env`（已被 .gitignore 的 `.env` 排除），程式從環境變數 `SEC_USER_AGENT` 讀取；不寫進任何會進版本控制的檔案。驗證 `git check-ignore`。
- [x] **T5.7 更新後續任務範圍。** T7.5 行情改從 2020-04-01 抓（t0 = 2021-04-16 的估計窗起點約為 2020-04-17）；T7.6 與 Phase 6 只處理新期間內的事件；T6.1 合併時依實際交易日曆判定 t0 ≥ 2021-04-16。

## Phase 7 2023 → 2020 逐年處理（每年依序完成 a–g 再進下一年）

每個年份 Y（2023、2022、2021、2020）：

- a. **比對**：`match_v4.py --year Y`，輸出 frame 與 candidates（已先跑出筆數：2023 有候選 389 筆、2022 311、2021 179、2020 219）。
- b. **上市查核**：`review_Y.py`，人工確認每筆候選；事件當時的上市狀態要特別注意（越早年越多後來下市或被併購）。
- c. **A3 抽樣**：Exploitive 隨機抽到與營運影響同筆數。
- d. **日期查核**：`dates_Y.py`，依 `date_rule.md`。
- e. **凍結**：`events_v4_Y.csv` 與其 SHA-256。
- f. **嚴重度**：主編碼（v3 規則），加上 A2 補充編碼，各自凍結。
- g. **紀錄**：寫入執行紀錄。

| 年份 | a | b | c | d | e | f | g |
|---|---|---|---|---|---|---|---|
| 2023 | [x] | [x] | [x] | [x] | [x] | [x] | [x] |
| 2022 | [x] | [x] | [x] | [x] | [x] | [x] | [x] |
| 2021 | [x] | [x] | [x] | [x] | [x] | [x] | [x] |
| 2020 | [x] | [x] | [x] | [x] | [x] | [x] | [x] |

- [x] **T7.5 行情**：一次重跑 `fetch_prices.py`，期間改從 2020-04-01 起（A4），只抓新期間（t0 ≥ 2021-04-16）事件的代號；重做抓法驗證，產生各年的 t0。
  - [x] **T7.5a 改程式。** `prices/fetch_prices.py`：START 改為 2020-04-01；事件改讀 events_v4_2021～2024 中公開日 ≥ 2021-04-10 的列，依 SPY 交易日曆算 t0 後只保留 t0 ≥ 2021-04-16；輸出 `t0_v4.csv`（各年合併，附 year 欄），`t0_v4_2024.csv` 保留為試點紀錄不覆寫。只計算 price_coverage（估計窗天數、事件窗是否完整），不計算報酬。
  - [x] **T7.5b 抓取與失敗處理。** 執行後列出抓不到或幣別不符的代號；已下市或改代號者逐一查證替代來源或代號對照，寫入程式常數並註明理由；仍無法取得者標記 no_prices，留給 Phase 6 依「已比對發行人，行情缺漏」處理。
  - [x] **T7.5c 抓法驗證。** 重跑 validation（main 8 筆事件 CAR 差 ≤ 0.01 個百分點），結果寫入 `validation.md`。
  - [x] **T7.5d 紀錄。** 記錄 prices_v4.csv、t0_v4.csv 的 SHA-256，t0_rule 與 price_coverage 分布，更新本檔。
- [x] **T7.6 SEC 與日期重查**（使用者 2026-12-12 確認；範圍是新期間 t0 ≥ 2021-04-16 的 291 筆）。聯絡字串從 `analysis/v4/.env` 的 `SEC_USER_AGENT` 讀取。
  - [x] **T7.6a 工具與 CIK。** `sec/sec_lib.py`：讀 .env、每秒最多 5 次請求、原始回應快取在 `.cache/sec/`（gitignored）。`sec/cik_v4.py` → `sec/cik_v4.csv`：新期間全部代號對到 CIK；已下市代號用 EDGAR 公司名稱查詢補上並註明。
  - [x] **T7.6b EDGAR 日期核對。** `sec/edgar_dates.py` → `sec/edgar_hits.csv`：每筆事件用 EDGAR 全文檢索，條件為該 CIK、期間 [UMD event_date − 30 天, announcement_date + 3 天]、資安關鍵字；附表單、送件日與 acceptanceDateTime（換成美東時間）。人工判讀：SEC 揭露早於現有公開日，或同日且有時間，就更新 `dates_Y.py`。
  - [x] **T7.6c 重查只有 UMD 來源的日期。** 新期間 106 筆（2021 年 6、2022 年 30、2023 年 66、2024 年 4）依 date_rule 第 3 節逐層查：SEC 層由 T7.6b 涵蓋，company、regulator、media、claim 用網路搜尋，每筆最多 4 次。
  - [x] **T7.6d 補充編碼。** 2021 年新期間的 7 筆營運影響事件，實際讀首次來源原文後重編 `core_halt_src`、`downtime_src`。另查對話紀錄，確認 2022–2024 年的補充編碼是否讀過原文，結果寫入紀錄。
  - [x] **T7.6e 重新凍結。** 重跑 `dates_Y.py`、`lib.py --year Y`、補充編碼；記錄新舊 SHA-256；確認主編碼工作表不受影響。
- [x] **T7.7 同期 8-K 與財務控制（原 T3.2、T3.3）。** 需要交易日曆，排在 T7.5 之後。直接呼叫 main `prepare_controls.py` 的 `finance`、`filing_check`（快取路徑改到 `.cache/sec/`），邏輯與 main 相同。
  - [x] **T7.7a 程式。** `controls/controls_v4.py`：讀 `prices/t0_v4.csv`（290 筆）與 `sec/cik_v4.csv`；交易日曆用 prices_v4.csv 的 SPY；把 `prepare_controls.CACHE` 改指 `.cache/sec/controls/`，User-Agent 從 `.env` 讀。逐筆呼叫 main `finance(row, 公開日前一交易日, agent)` 與 `filing_check(row, [t0−1, t0+1], agent)`，不改 main 程式。價格代號沿用 fetch_prices 的 YAHOO_SYMBOL 對照（finance 內以該代號查 Yahoo 收盤價）。輸出 `controls/controls_v4.csv`（year、slug、symbol、cik、announcement_date、t0 與 main 相同的控制欄位）。
  - [x] **T7.7b 執行與檢查。** 列出 finance_status、confound_status 分布；抽查 5 筆市值與 8-K 命中的原始網址；說明缺漏原因（無 CIK、無 XBRL、下市無收盤價等）。不計算任何報酬。
  - [x] **T7.7c 紀錄。** SHA-256 與分布寫入本檔。

- [x] **T7.8 補財務控制缺值**（使用者 2026-12-12 同意）。main 欄位保留不動；補值另存 `controls/controls_supp_v4.csv`，並產生合併欄 `ln_market_cap_final`、`pb_final`、`finance_final_source`（main／main_split_adjusted／supp_A…F）。規則在看結果前寫定，全部只用公開日前已申報的資料（申報日與期末日都早於公開日，同 main 的 cutoff）。收盤價沿用 main 的做法：Yahoo close，取公開日前一交易日。
  - [x] **T7.8a 規則與程式** `controls/controls_supp_v4.py`：
    - A 權益非正（美國申報者）：市值 = 收盤價 × XBRL 股數；P/B 經濟上無定義，留空。狀態 cap_only_negative_equity。
    - B 美國申報者只揭露含非控制權益的權益：母公司權益 = StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest − MinorityInterest（同一期末日）；沒有 MinorityInterest 就直接用前者，並在附註註明。
    - C 股數缺（雙重或多重股權）：取公開日前最近一份 10-Q／10-K（外國申報者用 20-F／40-F）inline XBRL 封面上所有 dei:EntityCommonStockSharesOutstanding 的合計，乘上上市股類的收盤價。
    - D 外國申報者（20-F／40-F）：權益依序取 ifrs-full:EquityAttributableToOwnersOfParent、us-gaap:StockholdersEquity、ifrs-full:Equity，取期末日最新的一筆；非美元的，用公開日前一交易日的 Yahoo `<幣別>USD=X` 收盤匯率換算。股數依序用 companyfacts 的 dei 股數、封面 inline XBRL 的合計。美國上市為 ADS 者，市值 = ADS 價格 × 普通股數 ÷ 每 ADS 代表的普通股數；比率逐家從 20-F 原文查證，記錄網址。股權結構無法以固定比率換算者（如 KOF 的 units）標記 unresolved。
    - E 無收盤價或不向 SEC 申報（下市代號、EA、OZK、ZEN）：本任務不處理，等 CRSP 補行情。
    - 抽查後追加（看到 main 邏輯本身的缺陷後補寫，仍不涉及任何報酬）：
      - 分割還原：Yahoo chart 的 close 其實已回溯調整分割（含反向分割與 Yahoo 視為分割的分拆），不是原始價格。final 欄的收盤價乘回公開日前一交易日之後所有分割因子的乘積。
      - F 過舊資料：main 的股數或權益期末日早於公開日超過 400 天（標籤停用；例如 CMCSA 股數是 2009 年的，UNH 權益是 2015 年的）。股數改用封面；本國申報者的權益改用 B 規則標籤，外國申報者的權益改用 D 規則。
      - 封面股數排除優先股 context（SLF 40-F 封面列了 8 個優先股類）；BRK 的 A 股按 1 A = 1500 B 換算；RIO 為雙重上市公司，一律用封面合計。
  - [x] **T7.8b 執行與抽查**：列出各類補到的筆數；每類抽查 2 筆，與公開資料（年報或新聞報導的市值）核對數量級。
  - [x] **T7.8c 紀錄**：記錄 SHA-256 與分布，更新本檔。

- [x] **T7.9 修正 main 192 筆的控制變數**（使用者 2026-12-12 同意）。合併分析（T6.1）時新舊樣本要用同一套口徑。main 的 `data/events.csv` 只讀不改；輸出 `analysis/v4/controls/controls_main_v4.csv`（每個 main source_slug 一列），欄位與 controls_supp_v4.csv 相同，含 `ln_market_cap_final`、`pb_final`、`finance_final_source`。
  - [x] **T7.9a 規則與程式** `controls/controls_main_v4.py`：直接沿用 T7.8 的函式（supplement、split_factor），規則完全相同，不另訂規則：
    - 分割還原：所有有收盤價的列都乘回分割因子；Yahoo 代號取 finance_price_url 內的代號，沒有網址時用 symbol（「.」換成「-」）。
    - F 過舊（> 400 天）、A 權益非正、B 只有含非控制權益的權益、C 缺股數、D 外國申報者；ADS 比率一律逐家查 20-F／40-F 原文並記錄依據。
    - 例外：finance_basis 有人工註記的列（例如 A+B 股類合計、更正公開日後重查），保留 main 的股數與權益，只做分割還原；SKYD（合併、資本重組中）與 HPE（首次公開日在研究期外）保留 main 的判定，final 欄留空。
    - 交易日曆用 data/prices.csv 的 SPY；收盤價取公開日前一交易日。
    - 執行中追加（仍不涉及報酬）：一是 main 的收盤價須等於 Yahoo 現行的調整後收盤價才乘回因子，因為 UONE 人工列已手動移除 2026 年的 1:10 反向分割，不可再乘一次；二是 main 收盤價不是來自 Yahoo 的列（Stock Analysis、chartexchange），無法查分割，保留原值並標記 main_split_unverified。
  - [x] **T7.9b 執行與抽查**：列出各類筆數；每類抽查 2 筆，核對市值數量級；比較修正前後有變動的列。
  - [x] **T7.9c 紀錄**：記錄 SHA-256、分布與偏離，更新本檔。

## Phase 6 分析（資料收集停止後才執行一次）

- [x] **T6.1 合併。** main 的 192 筆加上 v4 新事件；依實際交易日曆只保留 t0 ≥ 2021-04-16 的新事件（A4）；去除同一股票同一交易日的重複。
  - 使用者決定（2026-12-12，未看任何新事件的 CAR）：KR 183b 納入，紀錄中註明公司稱為內部錯誤；同股同交易日的重複依 main 先例（ABT）保留原始紀錄，也就是其他紀錄在 date_note 中「併入」的那一筆。
  - [x] **T6.1a 合併程式** `analysis/v4/merge_v4.py` → `analysis/v4/merged_v4.csv`，不含任何報酬或 CAR 欄位：
    - main：data/events.csv 中研究期內的 192 筆（排除 HPE），沿用 main 的 t0 與 analysis_status；嚴重度用 v3 凍結的 `analysis/v3/coding/severity_coded.csv`（只讀）；證實日 t0 用 v3 events_v3.csv 的 audit_t0。
    - 新期間：t0_v4.csv 中 t0 ≥ 2021-04-16 的事件，以 events_v4_Y 補上 relation 與 confirm_date，以 severity_coded_Y、severity_src_Y 補上嚴重度；price_coverage 原樣保留，T6.2 據以判定能否估計。
    - 證實日 t0（穩健性 3）：confirm_date 是交易日就用當天，否則順延到下一個交易日（沒有時間資料，等同 date_rule 第 5 節的時間不明）。
    - 組別：Disruptive、Mixed 為營運影響（opimpact=1），Exploitive 為 0，其餘不比較。
    - 控制變數：controls_main_v4.csv、controls_supp_v4.csv 的 ln_market_cap_final、pb_final。
  - [x] **T6.1b 去重**：同股票同 t0 保留原始紀錄（AGCO b27f、CYH d40b、TCBK 238f、AZO 7a40、UNH 9d6a），被併入的紀錄列入 `merged_v4_dropped.csv` 並寫明原因；程式檢查合併後沒有重複的（symbol, t0）。
  - [x] **T6.1c 財報重疊自動判定**（新舊事件同一程序）：依 SEC submissions 的 items，在 [t0−1, t0+1] 交易日內，申報日落在窗內的 8-K／8-K/A：含 Item 2.02 → `earnings_202_auto`；含 1.01、2.01、2.02、2.05、5.02 任一 → `any_tagged_8k_auto`。只申報 6-K 的外國申報者無 items，標記 `foreign_6k_no_items`。與 v3 人工查證的 7 筆比對，並與 main／T7.7 的 confound_status 比對，不一致者逐筆列出。
  - [x] **T6.1d 紀錄**：各期、各組筆數，RQ2a／RQ2b 處理組筆數，SHA-256；更新本檔。
- [x] **T6.2 主要分析。** 依 `analysis_plan_v4.md` 跑 RQ2a、RQ2b、RQ2c、分期檢查與穩健性。
  - 使用者決定（2026-12-13，資料收集停止）：不用 CRSP 補行情（18 筆 no_prices 與 EA 不納入）；2022–2024 的補充編碼不回原文重編，RQ2b-S 照現有編碼，報告揭露其依據為搜尋摘要。
  - 操作定義（在計算任何新事件 CAR 前寫定，補足 analysis_plan_v4.md 未寫到的細節）：
    - **CAR**：一律呼叫 main `analyze.market_car`（SPY 市場模型，估計窗 −250…−31，CAR[−1,+1]，百分點）。main 期間用 `analyze.load_analyzed_events()` 的 car_m1_p1_pp 與 car_next_session_pp（沿用 main，含 main 的估計窗下限規則）；新期間用 prices_v4.csv 加上 data/prices.csv 的 SPY，至少 120 個配對日，算不出來的列為不可估計並列出。
    - **組別**：營運影響（opimpact = 1）對 Exploitive。財報重疊 = earnings_202_auto = 1。RQ2a、RQ2b 兩組都排除財報重疊；RQ2c 不排除。RQ2b 處理組 = 營運影響、entity_level = issuer、core_halt = Y；RQ2b-S 改用 core_halt_src。
    - **每個比較、每個樣本（新期間、main 期間、合併）都報告**：Welch 差距與 95% CI、秩和檢定 p、群聚 CI，以及 OLS（CAR ~ 組別 + ln 市值 + P/B + 年份固定效果，HC1）。
      - 群聚 CI：CAR ~ 組別的 OLS，用 cluster-robust 標準誤（CR1，自由度 G−1）。群聚沿用 v3：同一發行人，或 t0 相距不超過 2 個交易日，就連成同一群。
      - 控制變數用 ln_market_cap_final、pb_final；兩者有缺的事件不進 OLS。
    - **合併估計（期間固定效果）**：合併樣本做 CAR ~ 組別 + 年份固定效果（HC1）。年份 = t0 的年份；以樣本中最早的年份為基準，其餘每年一個虛擬變數。main 的 MUFG（t0 2024-12-26）因此與新期間的 2024 年同組。單一期間的 OLS 也用同樣的年份虛擬變數。
    - **判定**：
      - RQ2a「支持」須同時符合三點：合併估計的 95% CI 不含 0；新期間 Welch 差距與合併估計同號；Holm 校正後 p < 0.05。
      - RQ2b 只看新期間：Welch 95% CI 不含 0，且 Holm 校正後 p < 0.05。
      - Holm 對兩個 p 值做校正：RQ2a 用合併估計的 p，RQ2b 用新期間 Welch 的 p。
      - RQ2c 與 RQ2b-S 只描述，不進 Holm。
    - **穩健性**（RQ2a、RQ2b 各做，新期間、合併兩個樣本都做）：
      1. 拿掉絕對 CAR 最大的 1、2、3 筆。
      2. t0 順延一個交易日。
      3. 證實日：有 confirm_t0 且不同於 t0 者，在 confirm_t0 重算；main 用 v3 的 car_auditdate_pp。
      4. 兩組都排除 any_tagged_8k_auto = 1。
      5. 新期間 Disruptive、Mixed 各自對 Exploitive。
      6. A3 加權：每年 Exploitive 的權重 = 該年營運影響筆數 ÷ 該年 Exploitive 筆數，用加權 OLS（HC1）求差距。
    - 探索性（不作確認性結論）：新期間營運影響組內核心停擺 Y 對 N/U、停擺天數。
  - [x] **T6.2a 程式** `analysis/v4/analyze_v4.py`：先用 main 期間重現 v3 的 main 結果（例如 v3 RQ2a −1.97），驗證程式後才納入新期間。
  - [x] **T6.2b 執行一次**：輸出 `analysis/v4/output/events_car_v4.csv`、`summary_v4.json`，記錄 SHA-256。
  - [x] **T6.2c 紀錄**：結果摘要與判定寫入本檔。
- [x] **T6.3 測試。** 單元測試、重現 main 的平均 CAR、行情驗證。
  - 原則：測試只驗證程式與資料的正確性，不改分析定義。若發現錯誤，修正後重跑 T6.2，記為偏離並寫明修正前後的差異。
  - [x] **T6.3a 單元測試** `analysis/v4/test_v4.py`（unittest，比照 v3）：
    - OLS：HC1 與 v3 `ols_hc1` 相同；CR1 在每筆一群時等於 HC1；權重全為 1 時加權 OLS 等於未加權；整數權重等於複製列；能還原已知斜率。
    - 年份固定效果：以最早年份為基準，虛擬變數個數正確。
    - A3 權重：每年 Exploitive 權重 = 該年營運影響筆數 ÷ 該年 Exploitive 筆數。
    - 組別：RQ2a、RQ2b、RQ2b-S、RQ2c 在人工小樣本上的歸組；拿掉極端值的順序。
    - 輸入凍結：merged_v4.csv 的雜湊不符時拒絕執行。
    - merge_v4：`on_or_next` 的順延；`filings_check` 用假資料檢查窗口邊界、2.02 與其他指定 Item 的判定、只申報 6-K 者的標記、申報歷史不足的標記。
  - [x] **T6.3b 真實資料測試**（同一檔）：
    - 重現 main 的平均 CAR（−0.7291，n = 192），以及 v3 的兩個對照。
    - 重跑 analyze_v4.py 與 merge_v4.py，輸出 SHA-256 與已記錄的相同。
    - summary_v4.json 的筆數與 events_car_v4.csv 一致。
  - [x] **T6.3c 行情驗證** `analysis/v4/prices/validate_v4.py` → `prices/validation_v4.md`：
    1. prices_v4 與 data/prices.csv 重疊期間的 SPY 日報酬一致（容許差 1e-6）。
    2. 以獨立寫的市場模型（不呼叫 analyze.market_car）重算新期間 265 筆的 CAR，與 events_car_v4.csv 比較，容許差 1e-6 個百分點。
    3. 掃描新期間各事件估計窗與事件窗中單日報酬絕對值 > 50% 的紀錄，逐筆列出供人工判讀（可能是分割或代號錯配）。
    4. 改用新代號的 5 個代號（GCI→TDAY、HLX→HOS、COMM→VISN、DOOO→DOO、ABB→ABBNY）：確認行情涵蓋事件窗。
  - [x] **T6.3d 紀錄**：測試結果與發現寫入本檔。

- [x] **T6.4 報告與交付。** 寫 `analysis/v4/report_v4.md` 與 README；最終重跑；確認 `git diff HEAD` 為空。
  - 讀者：研究團隊（使用者、joseph、指導者），比照 v3 報告的結構與寫法。報告的數字只引用程式產生的檔案，不手打。
  - [x] **T6.4a 摘要** `analysis/v4/make_summary_v4.py` → `output/summary_v4.md`：由 summary_v4.json 與 events_car_v4.csv 產生，列出樣本、各組平均、RQ2a／RQ2b／RQ2c／RQ2b-S 三個樣本的所有檢定、判定、Holm、穩健性、探索性；另含樣本流程表（各年凍結事件、t0 ≥ 2021-04-16、去重、可估計）。
  - [x] **T6.4b 圖** `analysis/v4/plot_v4.py` → `output/car_by_group_v4.png`：各期（新期間、main、合併）營運影響、Exploitive、發行人核心停擺的平均 CAR 與 95% CI。
  - [x] **T6.4c 報告** `analysis/v4/report_v4.md`：重點、研究問題與計畫、資料與樣本、主要結果與判定、分期檢查、穩健性、探索性、計畫修正與偏離（A1–A4、T7.6 日期重查、T7.8／T7.9 控制變數修正、KR／TCBK、不補 CRSP、不重編）、與 v3 的比較、限制。
  - [x] **T6.4d README** `analysis/v4/README.md`：重跑步驟、輸入與雜湊、目錄。
  - [x] **T6.4e 最終重跑**：commit 後依 README 重跑控制變數、合併、分析、摘要、圖、行情驗證與測試；確認 `git diff HEAD` 為空，凍結檔的雜湊與 .sha256 一致。

## Phase 8 事後探索（看過 T6.2 主要結果後才提出；不改變任何確認性結論）

- [x] **T8.1 等價性檢定與更長事件窗**（使用者 2026-12-13 要求）。全部標為事後探索（post hoc），結果另存，不覆寫 T6.2 的凍結輸出。
  - **等價性檢定（TOST）**：
    - 對 RQ2a、RQ2b、RQ2c，在新期間、main、合併三個樣本做 Welch TOST，自由度用 Welch–Satterthwaite。
    - 主要等價界限 ±1 個百分點，另報 ±0.5、±1.5；同時報 90% CI 與「最小可宣稱等價界限」（即 90% CI 端點絕對值的最大者）。
    - 揭露：界限是看過結果後才選的。±1 的依據是文獻中資安事件平均 CAR 約 −0.3 至 −1 個百分點，以及本研究 H1 約 −0.8。
  - **更長事件窗**：
    - 窗口 CAR[0,+5]、CAR[0,+10]、CAR[0,+20]，以及對照用的 CAR[−1,+1]。
    - 估計窗與市場模型同 main（−250…−31；估計天數下限沿用 main 依 analysis_status 的規則，新期間 120）。
    - 窗內每個交易日都要有配對報酬，否則該窗記為缺值；main 行情只到 2026-11-03，最後幾筆事件的長窗會缺。
    - 先驗證自寫的窗口函式在 [−1,+1] 時與 events_car_v4.csv 完全相同（容許差 1e-9）。
    - 每個窗口報告：H1 平均（含群聚 CI），以及 RQ2a、RQ2b、RQ2c 的 Welch 差距與 95% CI。
  - 程式 `analysis/v4/exploratory/posthoc_v4.py` → `output/posthoc_v4.json`、`output/posthoc_v4.md`；紀錄寫入本檔。
  - 追加（第一次執行後發現）：main 的 data/prices.csv 每檔只存到 t0 後約 2–20 個交易日（main 只抓 CAR[−1,+1] 所需區間），長窗口大量缺值，且缺值與事件時間有關。處理方式：
    - `prices/fetch_main_ext.py` 用 fetch_prices.py 的同一個 Yahoo 抓法，抓 main 各代號與 SPY 的 2023-06-01～2026-12-12 行情，存為 `prices/prices_main_ext.csv`；main 的檔案不動。
    - main 行情不是來自 Yahoo 的 9 個代號（EA、FARM、MASI、SEM、SRDX、WBD、WOW、SKYD、BTM）不補，沿用 main 行情。
    - 驗證：與 data/prices.csv 重疊日期的日報酬一致（容許差 1e-5）才採用；用延伸行情算的 CAR[−1,+1] 須與 main 的 CAR 相差 < 0.01 個百分點。不通過的代號沿用 main 行情，並逐一列出。
    - 長窗口的 main 事件改用延伸行情；CAR[−1,+1] 仍用 main 原值。

## 執行紀錄

（每項完成後在此追加。）

- 2026-12-12 計畫調整（執行前）：為避免依結果決定是否繼續收集資料，把檢查點移到分析之前（Phase 5），主要分析（Phase 6）在資料收集停止後才執行一次；T3.1 只抓價格、驗證抓法，不計算新事件的 CAR。
- 2026-12-12 T0.1：新匯出檔 SHA-256 ee9fa325…；12,688 筆，包含舊聯集 3,001 筆；重疊紀錄只有 1 筆 country 寫法不同（Taiwan (Province of China) → Taiwan）。來源寫在 analysis/v4/inputs/SOURCE.md。
- 2026-12-12 T0.2：profile_v4.py → output/profile.md。2025 年以前的 reported_date 全部空白（UMD 處理流程強制設定，11,044 筆 change_log 有記載）；magnitude/duration/scope 在 2024 年以前幾乎是空的；美國紀錄的營運影響占比 2020 年 0.50 → 2025 年 0.27，跨期分類可比性列為風險。
- 2026-12-12 T0.3–T0.4：date_rule.md（joseph 規則的固定程序）；analysis_plan_v4.md 在任何新 CAR 之前寫定，揭露 v3 結果，並註明 RQ2b 的確認性證據只看新期間。
- 2026-12-12 T1.1：matching/match_v4.py → frame_2024.csv。2024 年（依 event_date）營運影響 518 筆全部，加上 Exploitive 721 筆中以種子 20261212+2024 抽出 518 筆，共 1,036 筆；與 main 的上市比對表沒有重疊。
- 2026-12-12 T1.2：偏離：SEC 拒絕不含聯絡資訊的連線（HTTP 403），代號清單改用 Nasdaq Trader Symbol Directory（現行 Nasdaq／NYSE／NYSE American 非 ETF 證券，5,791 個正規化名稱）；另加入 Wikidata 子公司／品牌別名（42,908 個名稱，母公司在三家交易所有代號）與 main 已納入事件的組織名稱別名。結果：177 筆紀錄有候選（214 列）。
- 2026-12-12 T1.3：以 main 已納入事件測試（不用 main 別名，避免循環）：代號仍在現行清單的 183 筆中，只用上市名稱召回率 0.81，加上 Wikidata 別名 0.88；另有 9 筆代號已不在現行清單（存續偏差的量級參考）。未命中多為深層子公司或品牌（Red Hat、Blizzard 等），列於 matching/recall_main.md。
- 2026-12-12 T2.1：review/review_2024.py → listing_2024.csv。納入 73 筆：營運影響 23、Exploitive 50；排除：撞名 100、Nidec（2016 年已自 NYSE 下市）、VARTA AG、Beeline、Life360（事件時尚未在美國上市）、Coinbase 使用者釣魚。2 筆比對器誤配，人工更正代號（Delta → DAL、QuoteWizard → TREE）。EA 事件當時在 Nasdaq 上市、現已下市，只靠 Wikidata 別名找到。
- 2026-12-12 T2.2：review/dates_2024.py → dates_2024.csv，73 筆全部有日期。
  - 首次來源類型：sec 19、claim 18、media 17、company 13、regulator 6。
  - 與 UMD event_date 比較：相同 35、較晚 30、較早 8。較晚多半是因為 UMD 記的是偵測日或入侵日。
  - date_status：day_only 65、exact 4、umd_source_only 4（Club Penguin、Dell 第三波、GM、Paysign）。
  - 5 筆 Exploitive 的首次公開日落在 2025：CHKP、IHRT、AVGO、HCSG、BTM。這些事件依 UMD event_date 屬於 2024 抽樣框，與 main 的比對表沒有重疊，所以不會重複計算；分期檢查時依 announce_year 歸期。
  - 待覆核：DAL 的首次出現日與證實日（Nam3L3ss 資料自 11-08 起分批釋出）；DBX 的 17:15 是依 EDGAR 推定，會影響 t0 是否順延。
  - LKQ 的 8-K 稱事業單位營運中斷，但仍沿用 UMD 類型 Exploitive，不做改判（與 main 一致）。
- 2026-12-12 T2.3：review/freeze_2024.py（T5.3 後改為 `review/lib.py --year 2024`）→ analysis/v4/events_v4_2024.csv。73 筆（Disruptive 15、Mixed 8、Exploitive 50），SHA-256 cd188fc7ab2bc525ab3737c6a3efbe84e875f5567bc3677ee45775641d1e4483，重跑結果相同。檔內不含任何報酬資料；t0 留到 T3.1 計算。
- 2026-12-12 T3.1：prices/fetch_prices.py → prices_v4.csv、t0_v4_2024.csv、validation.md。
  - 來源：Yahoo chart v8 adjclose，期間 2022-09-01 至 2025-12-31，與 main 同一個端點、同一個欄位。
  - 驗證：重算 main 8 筆已納入事件（t0 介於 2024-08 至 2025-11，兩邊估計窗都完整）的 CAR，與 main 價格算出的結果差 0.0000 個百分點，8/8 通過。
  - 偏離：Yahoo 已把 EA、BTM 代號重新分配給新證券（firstTradeDate 2026-07）。EA 比照 main 改用 Stock Analysis，與 main 重疊的 254 個交易日報酬差 0。BTM 的 Stock Analysis 也無資料（main 用 ChartExchange，且 main 的價格自 2025-04-08 起，不夠估計窗），列為行情缺漏，比照 main 的「已比對發行人，行情缺漏」。
  - IGT 於 2025 年更名 Brightstar Lottery，改用 BRSL 代號抓取；與 main 的 BRSL 價格重疊 388 日，報酬差小於 5e-7。
  - t0：同日 61、非交易日順延 10、盤後順延 2（DBX 推定 17:15、RGEN 23:05）。ACN 06-19 是 Juneteenth 休市，順延到 06-20。行情涵蓋：ok 72、缺漏 1（BTM）。
  - 新事件的 CAR 沒有計算。
- 2026-12-12 順序調整：T3.2、T3.3 需要 SEC 連線，必須先由使用者提供 User-Agent 聯絡字串（隱私原則：不得自行使用使用者的 email），因此先做不依賴 SEC 的 T4.1、T5.1。T4.1、T5.1 都不使用 8-K 或財務資料，順序調整不影響結果。
- 2026-12-12 T4.1：coding/make_severity_sheet_2024.py（T5.3 後改為 `make_severity_sheet.py --year 2024`）→ severity_sheet_blind_2024.csv（23 筆，只有 UMD 文字欄位）；coding/code_severity_2024.py → severity_coded_2024.csv，SHA-256 77ce17ebcd4b6604ef27bdbc8c5d69a94c0632d45756974b7f643a78498d5b5f（重跑結果相同）。
  - 結果：downtime unknown 22、le1d 1；core_halt Y 4、U 11、N 8；ransomware Y 11；entity_level issuer 18、subsidiary 5；issuer 且 core_halt=Y 共 3 筆（MCHP、LDI、IGT）。
  - 限制：2024 年 UMD 的 magnitude/duration/scope 全為 NA，只能依一句話的 description 編碼，所以 U 偏多。main 期間 issuer 且 core_halt=Y 為 13/26，這個差距主要反映資料欄位的完整度，不一定代表事件嚴重度不同。已列入 T5.1 的待決事項。
- 2026-12-12 T5.1：analysis/v4/checkpoint_2024.md。營運影響累計 49 筆（main 26 + 2024 年 23），依停止規則應繼續做 2023 年。待使用者決定：是否繼續、SEC 聯絡字串、是否預先登記 2025 年以前的補充嚴重度編碼（依首次來源原文，只作敏感度分析）、與 joseph 確認 main 只用近兩年資料的原因。未計算任何新事件的 CAR。
- 2026-12-12 T5.2：使用者確認一律做到 2020 年，並採用補充編碼。analysis_plan_v4.md 新增第 7 節 A1–A3；coding/severity_rules_supplement.md。A3（Exploitive 1:1）是我依人工量提出的：2020–2023 年有候選的紀錄共 1,098 筆，是 2024 年的 6 倍。只依筆數決定，未看任何報酬資料。
- 2026-12-12 T5.3：新增 review/lib.py（write_listing、selected 含 A3、write_dates、freeze）；review_2024.py、dates_2024.py 改為呼叫 lib；freeze_2024.py 由 `lib.py --year Y` 取代；make_severity_sheet.py 改為依年份。重跑後 listing_2024、dates_2024、events_v4_2024、severity_sheet_blind_2024、severity_coded_2024 的 SHA-256 都不變。
- 2026-12-12 T5.4：coding/code_severity_src_2024.py（共用 src_lib.py）→ severity_src_2024.csv，SHA-256 feb6ef2c776b3f2ba38f0711967f25047a9966e7282b8ffed4be2c9f576e8fdf。
  - core_halt_src：Y 4、U 6、N 13。主編碼的 11 筆 U 中，5 筆因原文寫明營運照常改為 N，6 筆仍為 U。
  - 另有兩筆和主編碼方向相反：BSET 由 N 改為 Y（8-K 寫明製造廠停工），IGT 由 Y 改為 N（6-K 寫明面向客戶的系統未受影響）。
  - 發行人本身且 core_halt_src=Y 仍為 3 筆（MCHP、LDI、BSET）。2024 年嚴重停擺事件少，不全是欄位不完整造成的。
- 2026-12-12 比對器修正（Phase 7 開始前，適用所有年份）：matcher 只用現行上市清單，會系統性漏掉事件後才下市或被併購的公司。新增 Wikidata 歷史上市名單（.cache/wikidata_listed_hist.csv：4,489 筆 NYSE／Nasdaq／NYSE American 陳述，其中 479 筆有下市日期；涵蓋不完整，例如沒有 DISH），只取代號不在現行清單者，作為 `wikidata_hist` 別名。召回率測試（recall_main.md）不變。
  - 重跑 2024–2020 年的比對：2024 年有候選的紀錄由 177 增為 187 筆。
  - 2024 年新納入 5 筆：營運影響 2 筆（SBSW／Stillwater、NPKI／Newpark），Exploitive 3 筆（ROKU ×2、KLG）。另排除 MoneyGram、Panera、Rite Aid，事件當時都沒有在交易所上市。
  - 2024 年重新凍結：events_v4_2024.csv 共 78 筆（Disruptive 15、Mixed 10、Exploitive 53），SHA-256 08847a824cb59333f5a1e22bd812da7e691a55f725114004258dad25dfd3498c；severity_coded_2024 SHA-256 12c0c7c6…；severity_src_2024 SHA-256 31653aa9…。舊雜湊作廢。
  - 這次修正只為提高召回率，依據是名單涵蓋範圍，未看任何報酬資料。
- 2026-12-12 Phase 7／2023：
  - b. review/review_2023.py → listing_2023.csv：有候選的 416 筆紀錄中納入 171 筆（營運影響 65、Exploitive 106）；排除 23 筆（事件前已下市 10、非受害角色 6、事件時未在交易所上市 4、非美國交易所 3），其餘為同名誤配或無直接比對。
  - c. A3 抽樣（種子 20261212+2023+1）：Exploitive 106 → 65；selected 共 130 筆。
  - d. review/dates_2023.py → dates_2023.csv：claim 34、regulator 34、media 31、company 19、sec 12；date_status umd_source_only 66、day_only 61、registry_proxy 3。首次公開日晚於 UMD event_date 23 筆、早於 10 筆。
    - umd_source_only 偏多：主要是 JD Supra 轉述的州 AG 通報與 MOVEit 名單類小事件，通報日依 UMD；SEC 申報日待 T7.6 用 EDGAR 補核（ATEN、LUMN、MMS）。
    - UMD 日期錯誤：WDC（01-31 → 2023-04-02）、Zscaler（UMD 2023-10-01，實為 2024-05-08，announce_year 2024；仍歸 2023 年 frame，未與 2024 年重複）。
  - e. events_v4_2023.csv：130 筆（Mixed 49、Disruptive 16、Exploitive 65），SHA-256 f131cf74da764e7b8c60efebf3707620601b8cbd7ef898fe99c1b55a968ab6d3。
  - f. severity_sheet_blind_2023.csv（65 筆）；主編碼 code_severity_2023.py（共用 code_lib.py）→ severity_coded_2023.csv，SHA-256 3d6fa227a5eff99de7dc5878995240e8cd957ecfa19c9657720db0e47e8f910f：core_halt Y 6、U 33、N 26；ransomware Y 36；issuer 54、subsidiary 11；issuer 且 Y 4 筆。
    - 判例補充：MOVEit／GoAnywhere 竊資、只有官網 DDoS 編 N；ransomware 依字面（只寫 Cl0p gang 者編 N）。
  - f. A2 補充編碼 code_severity_src_2023.py → severity_src_2023.csv，SHA-256 3aa5f1bf1e73a0826a7bdf228c1d6f82662673d2d3730fee8b16d2a3dd0cb787：core_halt_src Y 12、U 15、N 38；主編碼 U 33 筆中 7 筆改 Y、12 筆改 N；Spotify 由 Y 改 U（中斷範圍未證實）；issuer 且 Y_src 9 筆。
  - 全程未計算任何新事件的 CAR，未開啟行情檔。
- 2026-12-12 Phase 7／2022：
  - b. review/review_2022.py → listing_2022.csv：有候選的 324 筆紀錄中納入 104 筆（營運影響 34、Exploitive 70）；排除 22 筆（非受害角色 8：加盟／授權經營、未控股合資、已出售子公司、第三方機構；事件時未上市 5；同一事件重複列 4；事件前已下市 3；Nasdaq 暫停交易的俄羅斯 ADR 1；Starlink 1 筆併入未上市）。比對器誤配而人工更正：Apria→OMI、Old Point→OPOF、United HealthCare Services→UNH、Rogers Communications→RCI、BRP→DOOO。
  - c. A3 抽樣（種子 20261212+2022+1）：Exploitive 70 → 34；selected 共 68 筆。
  - d. review/dates_2022.csv：company 22、claim 16、media 15、regulator 12、sec 3；date_status day_only 36、umd_source_only 30、registry_proxy 2。晚於 UMD event_date 16 筆、早於 5 筆。
    - UMD event_date 常為入侵或偵測日：HBI 改用 8-K 05-31（UMD 08-16 為後來的資料外洩通報）、AMD 改用 RansomHouse 06-27 列名（UMD 03-09）、Dropbox 11-01、GitHub 2023-01-30、Gen Digital 2023-01-09、PayPal 2023-01-18。
    - ZEN：首次公開為 2023-01-13 客戶通知，當時 Zendesk 已私有化下市；保留在名單（事件時上市），T7.5 會因無行情而缺漏，Phase 6 依「已比對發行人，行情缺漏」處理。
  - e. events_v4_2022.csv：68 筆（Mixed 17、Disruptive 17、Exploitive 34），SHA-256 0de539a277a6c3b07aefa2888f86bf649af1aafda03a64cb953d3103feeea0e4；announce_year 2022 有 64 筆、2023 有 4 筆。
  - f. 主編碼 severity_coded_2022.csv，SHA-256 699c99db6da0bb63234dede1c394b422322d75abf7ec5aa4ab1a30572ccfe52f：core_halt Y 6、U 19、N 9；ransomware Y 18；issuer 26、subsidiary 8；issuer 且 Y 5 筆。
  - f. A2 補充編碼 severity_src_2022.csv，SHA-256 58fa62eea2a279ead76cde914e84b9f7e600e4c74f54b85cfd011426c73ed303：core_halt_src Y 6、U 15、N 13（主編碼 U 中 4 筆因原文寫明營運照常改 N：THC、ESI、PH、Eni）；issuer 且 Y_src 5 筆。
  - 全程未計算任何新事件的 CAR，未開啟行情檔。
- 2026-12-12 Phase 7／2021：
  - b. review/review_2021.py → listing_2021.csv：有候選的 194 筆紀錄中納入 54 筆（營運影響 21、Exploitive 33）；排除 19 筆（非受害角色 8：Colonial Pipeline 非 Shell 控股、SonicWall 已由 Dell 出售、加盟或非控股等；事件時未上市 4：Zegna×2、Frontier 在 OTC、Mint Mobile；事件前已下市 3；非美國交易所上市 4）。改代號用現行代號（Copel→ELPC、Royal Dutch Shell→SHEL），已下市者用當時代號（RRD、SWIR、SAVE、WRK、ACOR、MIME、VGR）。
  - c. A3 抽樣（種子 20261212+2021+1）：Exploitive 33 → 21；selected 共 42 筆。
  - d. review/dates_2021.csv：regulator 13、company 12、media 9、claim 5、sec 3；date_status day_only 24、umd_source_only 17、registry_proxy 1。晚於 UMD event_date 11 筆、早於 1 筆（Shell 聲明 03-16 早於 UMD 03-23）。
    - UMD event_date 為入侵或偵測日而改用公開日：RRD 8-K 12-27（UMD 12-01）、SUPN 11-24（UMD 11-14 為 Hive 宣稱入侵日）、GDDY 8-K 11-22（UMD 09-06）、Geico（BRK.B）加州 AG 通報約 04-15（registry_proxy）、HPE 11-15。
    - HOOD：11-08 收盤後公告，時間未逐字核對，暫依日期；T7.6 核對時間後若確認 16:00 後，t0 依 date_rule 移到下一交易日。
  - e. events_v4_2021.csv：42 筆（Exploitive 21、Mixed 13、Disruptive 8），SHA-256 844f8073b640197ab7ca9386aa712b371045e49434089123b9175b55550f8ecc；announce_year 全為 2021。
  - f. 主編碼 severity_coded_2021.csv，SHA-256 89ea0c5fcc09bd910313586c4cd3f859125505197cb2798aedef4488f4040457：core_halt Y 2、U 14、N 5；ransomware Y 16；issuer 19、subsidiary 2；issuer 且 Y 2 筆（SWIR、SBGI）。
  - f. A2 補充編碼 severity_src_2021.csv，SHA-256 de182e2c9fd8ef3ecf058fc35737f14061646c8ec30102e4648d571f8d34cb01：core_halt_src Y 2、U 13、N 6（ACN、SUPN 原文寫明營運不受影響，U→N；GES 原文為勒索後外洩通報，N→U）；downtime_src 全為 unknown（未逐字核對天數者一律從保守）；issuer 且 Y_src 2 筆。
  - 全程未計算任何新事件的 CAR，未開啟行情檔。
- 2026-12-12 Phase 7／2020：
  - b. review/review_2020.py → listing_2020.csv：有候選的 239 筆紀錄中納入 95 筆（營運影響 54、Exploitive 41）；排除 35 筆（事件時未上市 9：Coinbase、Roblox、Reddit、Petco、Swvl、Coincheck、SK hynix、Sangoma、River City Bank；非美國交易所上市 9；非受害角色 7：UPS Store 加盟店、Wind River 已出售、Absa 非控股、冒充銀行的釣魚活動 4；同一事件重複列 4：Sapiens×2、PayPal／Venmo／Braintree 同一 DDoS、SolarWinds SUPERNOVA；事件前已下市 3：B&N、Staples、Sears/Kmart）。
    - 新增排除類別 `disclosed_before_period` 3 筆：Micron（UMC 認罪，2018 年起訴已公開）、Microsoft 前員工竊盜（2019 年逮捕已公開）、SEA 公開 Microsoft 發票（2014 年事件，UMD 年份誤植）。依 date_rule 第 1 節「同一事件取最早公開日」，公開日在研究期之前。
    - 比對器誤配而人工更正：The National→GCI（Newsquest 屬 Gannett）、GEO Group→GEO、Sapiens→SPNS（原配母公司 Formula Systems）。
    - 查證後保留：Canon ADS 2023-03 才自 NYSE 下市、Orange ADS 2024-10 才下市，事件時都在 NYSE；River City Bank 2026-08 才在 Nasdaq 上市，排除。
  - c. A3：Exploitive 41 筆少於營運影響 54 筆，不抽樣；selected 共 95 筆。
  - d. review/dates_2020.csv：media 50、company 23、claim 12、regulator 6、sec 4；date_status umd_source_only 72、day_only 23。晚於 UMD event_date 9 筆、早於 2 筆。
    - 改用公開日：Magellan 05-12（UMD 04-11 為攻擊日）、Orange 07-15（UMD 07-04 為攻擊日）、Blackbaud 07-16、Carnival 8-K 08-17、AJG 8-K 09-28、MTX 8-K 10-26、GoDaddy SSH 事件客戶信 05-04、AstraZeneca Reuters 11-27、Cisco 12-18；早於 UMD：Canon 08-05、Cisco WebEx DOJ 08-26。
    - FireEye 12-08 盤後公告，時間待 T7.6 核對；umd_source_only 占 76%，比其他年份高，T7.6 優先補查營運影響事件。
  - e. events_v4_2020.csv：95 筆（Exploitive 41、Mixed 30、Disruptive 24），SHA-256 15e8a6ed4c41558d90d79baaba0daf295bbd83e10b230f6c080529c3fbed6961；announce_year 全為 2020。
  - f. 主編碼 severity_coded_2020.csv，SHA-256 d1a669126af7c90c82cbe7ecf7a9c920cdaf65171db8989bd276995b3b74476b：core_halt Y 1、U 42、N 11；ransomware Y 38；issuer 49、subsidiary 5；issuer 且 Y 1 筆（UHS）。GEO、CSCO 的 description 為亂碼，編 U。
  - f. A2 補充編碼 severity_src_2020.csv，SHA-256 f6e864b8d30b7f71856e21fee72981b73b0e894b622e0d36f5dda6bf9bc32833：core_halt_src Y 2、U 38、N 14（Honda 原文寫明數座工廠停產、Garmin 全球服務與生產中斷，U→Y；UHS 原文寫明以備援流程持續照護，比照 2022 THC，Y→N；Equinix、Tyler、Blackbaud、Manchester United 原文寫明營運不受影響，U→N）；downtime_src 只有 Garmin 為 2to7d，其餘 unknown；issuer 且 Y_src 2 筆。
  - 全程未計算任何新事件的 CAR，未開啟行情檔。
- 2026-12-12 Phase 5c（A4）：
  - 使用者看過 2020 年資料品質與 COVID 估計窗問題後，決定排除受崩盤影響的事件，採寬定義（2020-02-20～04-30），新期間從 t0 = 2021-04-16 起算。
  - T5.5：analysis_plan_v4.md 新增第 8 節 A4。估算新期間 291 筆（營運影響 131），RQ2b 處理組 13 筆、RQ2b-S 18 筆；2020 年凍結檔保留但不使用。
  - T5.6：SEC 聯絡字串存於 `analysis/v4/.env`，`git check-ignore` 確認被 .gitignore 第 7 行 `.env` 排除，不會進版本控制。
  - T5.7：T7.5 行情起點改為 2020-04-01；T7.6、T6.1 限新期間。
  - 全程未計算任何新事件的 CAR。
- 2026-12-12 T7.6（SEC 與日期重查）：
  - T7.6a：`sec/sec_lib.py`、`sec/cik_v4.py` → `sec/cik_v4.csv`（236 個代號，27 筆手動）。初版有 3 個代號被現行的新實體沿用而對錯 CIK（SBGI→Sinclair, Inc.、SUPN→Supernus, Inc.、SKYD→Skydance），改為事件當時的 CIK（912752、1356576、813828），並在 cik_v4.py 加入「申報期間須涵蓋事件日」的檢查；剩下 OZK（向 FDIC 申報）與 ZEN（2022 年已下市）兩個預期內的警告。
  - T7.6b：EDGAR 全文檢索（EFTS）漏掉 RRD 的 8-K（用詞為 systems intrusion），改為逐 CIK 讀 submissions，再以資安關鍵字比對 8-K／6-K（含 EX-99）與定期報告全文。修正 CIK 後重跑：291 筆中 128 筆有命中，共 186 列。人工判讀後多數是風險因素的制式文字；採用 47 筆修正（`review/recheck_t76.py` 的 P）：6 筆改為更早的 SEC 揭露日（ATEN 02-07、FRME 07-05、SFBC 07-14、SSD 實際送件 10-11、HCSG 2024-10-16、PHR 2024-05-30），41 筆補上美東送件時間，其中 24 筆在 16:00 以後，T6.1 依 date_rule 把 t0 移到下一個交易日。
  - T7.6c：106 筆逐筆搜尋（`review/recheck_t76.py` 的 D）。69 筆維持原日，附註寫明查證結果；34 筆改日（sec 9、regulator 8、claim 8、company 5、media 4）。常見原因是 UMD event_date 其實是入侵日、偵測日或供應商通知日（例如 LMB、KKR、HLMN、SRCE、LDOS），或與更早公開的同一事件重複（TCBK、KOF、CYH、AZO、UNH 依 date_rule 第 1 節取最早日，T6.1 去重）。IBEX 改為 2020-10-22（20-F），依 A4 移出新期間。KR 183b 公司稱為內部錯誤、非資安事件，T6.1 再檢查是否納入。
  - 搜尋限制：bleepingcomputer、databreaches.net 拒絕自動抓取，這兩個網站只用搜尋摘要；SUPN 新聞稿的時間取自 StockTitan 轉載的 GlobeNewswire 時間戳（18:58 EST），8-K 20:59 送件，兩者都在盤後。
  - T7.6d：2021 年新期間 6 筆營運影響事件依原文重編（IBEX 已移出）。SBGI 新聞稿只寫「disruption to parts of the Company's business」，Y→U（原 Y 依據未能逐字核對的媒體摘要）；SUPN（N）、RRD（U）、RLGT（U，原依據誤為 2022 年資料外洩通報）、TTEC（U，Krebs 原文）、ACN（N）改為逐字引用。另查對話紀錄：2022–2024 年的補充編碼寫入前沒有用網頁讀取工具打開原文，依據是搜尋結果摘要（2022 年約 20 次搜尋、2023 年約 67 次、2024 年約 105 次），屬於未逐字核對；是否重編待使用者決定。2022–2024 年 src 腳本未重跑：它的 src_url 會改指 T7.6 後的新首次來源，與當初實際的編碼依據不一致。
  - T7.6e：dates_2021～2024.py 的 main() 都改為先套用 `review/recheck_t76.py`，原 DATES 條目不改，供稽核。合計套用 150 筆（2021 年 11、2022 年 33、2023 年 80、2024 年 26）。新舊 SHA-256：
    - events_v4_2021.csv 844f8073…8ecc → eb068752696042be6465389cd969511c162e715d23b45be1baae1331d2f8fe3b
    - events_v4_2022.csv 0de539a2…a0e4 → 2dd13f4587199ba58016202e7ff3de24de1fd16490fd4ef4b2fef632e3731feb
    - events_v4_2023.csv f131cf74…d6b3 → 70709976430115dd8813aab48c7c3829881696fff804671356125e3014c210de
    - events_v4_2024.csv 08847a82…498c → 0901571781d7838633e0223cb92e7308cd03ee3406b8a500cea7bc235a701310
    - severity_src_2021.csv de182e2c…cb01 → bafb8705399482effe7e22a7ba47cb126d1016ea95735683dc61baf909cd002b（core_halt_src Y 1、U 14、N 6）
    - 主編碼 severity_coded_2021～2024、盲化工作表、severity_src_2022～2024 的 SHA-256 都沒有變。
  - 新期間（公開日 ≥ 2021-04-16）現有 290 筆（2021 年 14、2022 年 68、2023 年 130、2024 年 78），營運影響 130 筆，尚未去重；date_status 為 day_only 150、umd_source_only 70、exact 58、registry_proxy 12。
  - 全程未計算任何新事件的 CAR，未開啟行情檔。
- 2026-12-12 T7.5（行情）：
  - T7.5a：fetch_prices.py 的 START 改為 2020-04-01；事件改讀 events_v4_2021～2024，依 SPY 交易日曆算出 t0 後只保留 t0 ≥ 2021-04-16，只對這些事件的代號抓行情（BRK.B 的 t0 為 2021-04-15，不在新期間，不抓）。輸出 t0_v4.csv；t0_v4_2024.csv 為試點紀錄，保留在 git 中不再產生。
  - T7.5b：235 個代號抓到 218 個。第一次執行時，Yahoo 對已改名公司的舊代號回應「Data doesn't exist」，改用新代號：GCI→TDAY、HLX→HOS、COMM→VISN、DOOO→DOO，另將 ABB→ABBNY（ADS 自 NYSE 下市後在 OTC 交易）。這 5 個代號都經 Yahoo 搜尋確認，firstTradeDate 與原上市日相符，交易日數與 SPY 相同（1,446）。其餘 17 個代號已下市，或代號被新證券沿用：ACOR、ARC、ATVI、BBBY、BTM、COOP、HBI、INFA、KLG、LEG、NXGN、OPOF、ROKU、RRD、TWTR、VRE、ZEN。也試過其他來源：Stock Analysis 免費 API 最多約 5 年，下市股票只剩最後 1 年；Stooq 要求 JavaScript 驗證；Nasdaq API 回 403。這些事件依規則標記為 no_prices。
  - 結果：t0_v4.csv 共 290 筆。t0_rule：same_day 232、non_trading_next 30、after_close_next 28。price_coverage：ok 270、no_prices 18（其中營運影響 7 筆：RRD、HBI、NXGN、LEG、INFA、ATVI、COOP）、EA 2021-06-10 的事件窗缺行情（Stock Analysis 只有約 2021-12 以後）、HOOD 估計窗只有 42 天（2021-07 才 IPO，屬實際限制）。
  - T7.5c：重算 main 8 筆事件的 CAR，差 0.0000 個百分點，8/8 通過。
  - T7.5d：prices_v4.csv SHA-256 34989a4dafff516f962dbe99dcb54b38350e30e3a37800ebd0e296ce9365cba4；t0_v4.csv SHA-256 b9ebbed7d0e5561ccf1cbf6104cc7902bc353a4d2d8cfd5fc60e4e986adc4078。
  - 只計算估計窗天數與事件窗是否完整，未計算任何新事件的報酬或 CAR，也沒有開啟價格內容檢視。
- 2026-12-12 T7.7（同期 8-K 與財務控制）：
  - controls/controls_v4.py → controls/controls_v4.csv，共 290 筆，SHA-256 5695059baaf306b81c25e12547b5d3c03cf22e7d2762fb6802a784119f07b094。直接呼叫 main `prepare_controls.finance`、`filing_check`，main 程式未修改；快取放在 .cache/sec/controls/。
  - finance_status：estimated_proxy 186、missing_or_nonpositive_disclosed_inputs 89、source_unavailable_HTTPError 15。missing 的細分記在 finance_status_detail：股數缺 33、權益無美元 XBRL 32、權益非正 24。股數缺多半是雙重股權公司（XBRL 只按股類揭露）或外國申報者；權益無美元 XBRL 多為 20-F／IFRS 申報者（SONY、UBS、VOD 等），T、VZ、PG 也在其中；HTTPError 為下市代號（Yahoo 無收盤價）、EA（Yahoo 代號已被沿用）與 OZK（不向 SEC 申報）。缺漏率 31%，高於 main 的 16%（28/180），原因是新樣本含較多外國與雙重股權發行人。
  - 為對應 main events.csv 的細分類別，新增 finance_status_detail 欄。main 的這些細分類別不是由 prepare_controls.py 產生，本欄只依股數、權益欄位推得，核心計算與 main 相同。
  - confound_status：recorded_8k 32、no_tagged_8k_found 258。
  - 抽查：HAL 2023-06-30 市值 298 億美元、MCHP 2024-08-19 440 億、AWK 2024-10-04 278 億、GCI 2023-12-08 3 億，數量級都合理。8-K 命中網址抽查 SUPN（11-24 Item 2.01 併購 Adamas）、PRU、BDN，都是事件窗內的申報。
  - 未計算任何報酬或 CAR；finance_close 為 main 邏輯中的事件前收盤價水準，不是報酬。
- 2026-12-12 T7.8：controls/controls_supp_v4.py → controls_supp_v4.csv（290 列，SHA-256 419ebb05a8111811877067c5caaf21607a6ba3e1db48afec178116a2c37affcf）；controls_v4.csv 不動（5695059b…）。
  - finance_final_source：main 157、supp_D 29、supp_C 24、supp_A 21、supp_F 20、main_split_adjusted 9、supp_B 8、missing 22。ln_market_cap_final 有值 268 列；pb_final 有值 235 列（A 類與權益非正者 P/B 留空）。
  - 補值狀態：D 估計 26、cap_only 3、unresolved 1（KOF）；C 估計 16、cap_only 8、無收盤價 4（INFA、ROKU×2、BTM）；B 估計 7、cap_only 1（SABR）；A cap_only 21、無收盤價 2（RRD、BBBY）；F 估計 20；E 未處理 15。
  - 偏離（需在報告揭露）：main 邏輯本身有兩個缺陷，main 的 192 筆可能也受影響。一是 Yahoo close 已回溯調整分割：本期 15 筆 final 值乘回分割因子，例如 NVDA 10:1、WMT 3:1、SONY 5:1、JOB 1:30、FUBO 1:12。二是股數或權益停在多年前的標籤。main 欄位保留原值，修正只用於 final 欄。
  - ADS 比率逐家查 20-F／40-F 原文並寫在程式內；F 類追加 CHKP 1（20-F 2022-04-14）、TM 10（20-F 2023-06-30）。VEON 2023-03-01 起 1:25。
  - 抽查（數量級與公開市值相符）：A：MCD 2022-02 1,822 億、BA 2022-07 924 億；B：VZ 2022-05 2,152 億、PG 2023-03 3,397 億；C：DELL 2024-05 939 億、HOOD 2021-11 318 億；D：SONY 2023-09 1,114 億、SLF 2023-07 298 億（排除優先股前誤為 324 億）；F：UNH 2023-07 4,311 億、BRK-B 2024-01 7,876 億；分割還原：NVDA 2022-02 5,937 億、VEON 2022-12 11 億（還原前誤為 264 億）。
  - 已知限制：SGI 2023-07 的 P/B 228，是因為帳面權益極小（大量買回庫藏股），屬真實極端值；分析時將 P/B 取對數或縮尾。
  - 未計算任何報酬或 CAR。
- 2026-12-12 T7.9：controls/controls_main_v4.py → controls_main_v4.csv（193 列，即 main events.csv 每列一筆；SHA-256 b4f34850033874b010ade6d5a2869142198244f920812ac844c673997394d4ac）。data/events.csv 未變（da1ce0b1…）；T7.8 重跑後輸出 hash 相同（419ebb05…）。
  - finance_final_source：main 138、supp_F 18、supp_A 14、supp_D 10、main_split_unverified 9、supp_C 1、main_already_unadjusted 1（UONE）、missing_main_* 2（SKYD 合併中、HPE 研究期外，保留 main 判定）。市值有值：main 原本 183 列，修正後 191 列；P/B 有值：原本 163 列，修正後 174 列。
  - ADS 比率依 20-F／40-F 封面逐家查證：EC 20、KT 1/2、SKM 5/9；TU、TRI、PHG、ALC、NYAX、NVO、ERIC、RELX、STLA、BRSL、BRAG、MUFG 為 1；SHEL、PSO、SLF、SONY 沿用 T7.8。
  - main 原值的錯誤：
    - ADS 比率未處理：EC 市值誤為 6,616 億美元，應為 325 億；KT 少算一半，49 億應為 98 億。
    - 股數過舊：NKE 560 億應為 969 億（2015 年股數）；CMCSA 568 億應為 1,086 億（2009 年股數，另乘回分割因子 1.067）；LEVI 9 億應為 94 億；CHTR 393 億應為 179 億（2016 年股數）；TTAN 30 億應為 80 億；WDAY、ACN、ADT、RNG、GSHD 的變動較小。
    - 權益過舊：UNH 的 P/B 10.9 應為 3.7（2015 年權益）；SYK 11.7 應為 6.1；DK 2.2 應為 23.3；HAS 4.4 應為 24.5（帳面權益大幅減少）。
  - 外國申報者新補：TU×2、PHG、NVO、MUFG、SKM、BRAG、EC、KT、PSO 的 P/B；DKNG（C 類）市值 313 億。
  - 抽查（數量級與公開市值相符）：F：NKE 969 億、CMCSA 1,086 億；D：NVO 1,911 億、MUFG 1,424 億；A：MCD 2,086 億、DELL 896 億（未變）；C：DKNG 313 億；分割：UONE 維持 main 人工值。
  - main_split_unverified 9 列：WBD、KO、BTM、EA、SRDX、MASI 查 Yahoo 確認公開日後無分割；FARM、SEM、WOW 已下市，無法查。
  - 結論：main 的 analyze.py 用的是原始欄位，修正值只在 v4 合併分析時使用；main 報告的 RQ 結果不變。v4 報告需揭露 main 控制變數的上述錯誤。未計算任何報酬或 CAR。
- 2026-12-12 T6.1：merge_v4.py → merged_v4.csv（477 列，SHA-256 16b539c33643d359a46f5b7ffa15f7f0938e6bccd8a25c0f85ab4cbcf4438af1，重跑結果相同）、merged_v4_dropped.csv（5 列，013897e1…）、merged_v4_checks.md（b9168322…）。不含任何報酬或 CAR 欄位。
  - main 192 筆：Exploitive 166、Disruptive 13、Mixed 13。新期間 285 筆（t0 ≥ 2021-04-16 的 290 筆，去重 5 筆）：Exploitive 157、Mixed 80、Disruptive 48。
  - 去重移除（保留原始紀錄）：AGCO b2a7（Mixed，保留 Disruptive b27f）、CYH 7871、TCBK 16cb（Mixed，保留 Exploitive 238f，依使用者決定）、AZO e2a7、UNH 50d1。KR 183b 納入，merge_note 寫明公司的說法。
  - 新期間可估計（price_coverage = ok）265 筆：營運影響 121、Exploitive 144。不可估計 20 筆：no_prices 18、EA car_window_missing、HOOD 估計窗 42 天。
  - 財報重疊自動判定：v3 人工查證 7 筆全部一致（Item 2.02：LEE、MASI、UNFI、BLDR、UFPT 為 1，NUE、CCLD 為 0）；any_tagged_8k_auto 與 main／T7.7 的 confound_status 無不一致。Item 2.02：main 16 筆、新期間 16 筆。只申報 6-K 的外國申報者沒有 items（main 22 筆、新期間 40 筆），記為 foreign_6k_no_items，earnings_202_auto = 0，與 main 只看 8-K 的做法相同；報告列為限制。
  - 可估計樣本的筆數：
    - RQ2a 營運影響排除 2.02 後：main 21、新期間 115。
    - RQ2b 處理組（發行人層級、core_halt = Y、排除 2.02）：main 9、新期間 11。
    - RQ2b-S（core_halt_src = Y）：新期間 14。
    - 證實日 t0 有值：main 106（v3 audit_t0）、新期間 144。
  - 尚未計算任何新事件的 CAR。
- 2026-12-13 T6.2（analyze_v4.py）：
  - T6.2a 驗證：`--main-only` 模式不計算新事件 CAR，只用 main 期間重現 v3，全部一致到 1e-9：營運影響 − Exploitive −1.968 [−4.954, +1.018]；發行人核心停擺 − Exploitive −5.047 [−8.648, −1.447]；H1 −0.729（n = 192）。新寫的 HC1 OLS 與 v3 `ols_hc1` 係數、標準誤相同；CR1 在每筆一群時等於 HC1。
  - T6.2b 只執行一次（這是新事件 CAR 第一次計算）：output/events_car_v4.csv（SHA-256 979a2f22fc4be4f37eb599f30938a1c0a102588811e87c2d67d80d2e769d81b5）、output/summary_v4.json（6cbbc8a71721f95694c2f0741115fd1c4682daffe298b97ef8f0fd039f1a8b31）。
  - 樣本：可估計 457 筆，main 192、新期間 265。新期間不可估計 20 筆，與 T6.1 相同：no_prices 18、EA、HOOD。新期間證實日與 t0 不同、需重算的 60 筆全部算得出來。
  - 平均 CAR（H1）：新期間 −0.85 [−1.33, −0.37]；main −0.73 [−1.40, −0.06]；合併 −0.80 [−1.20, −0.41]。
  - 主要結果（差距，百分點，Welch 95% CI）：
    - RQ2a 新期間 +0.30 [−0.62, +1.22]（115 對 135）；main −0.32 [−3.44, +2.81]；合併 +0.09 [−0.78, +0.96]。合併估計（年份固定效果）+0.14 [−0.83, +1.10]，p = 0.78。
    - RQ2b 新期間 +0.48 [−2.29, +3.25]（11 對 135），p = 0.71；main −2.72 [−6.45, +1.00]（9 對 155）。
    - Holm 校正後 p：RQ2a 1.00、RQ2b 1.00。
  - **判定：RQ2a 不支持**（合併 CI 含 0；新期間方向與合併同為正，但 Holm p = 1.00）。**RQ2b 不支持**（新期間 CI 含 0）。
  - 次要與敏感度：
    - RQ2c 新期間 +0.55 [−0.42, +1.52]、main −1.97、合併 −0.13 [−1.03, +0.78]。
    - RQ2b-S 新期間 −0.38 [−2.82, +2.06]（14 對 135）。
    - 群聚 CI、控制變數加年份固定效果的 OLS、秩和檢定，結論都相同；新期間 RQ2a 的群聚 CI 為 [−0.79, +1.38]（G = 71）。
  - 穩健性（新期間與合併，RQ2a、RQ2b）：拿掉 1–3 筆極端值、t0 順延、證實日、排除任何指定 8-K、A3 加權，CI 全部含 0。新期間 Disruptive 對 Exploitive +1.21 [−0.35, +2.77]，Mixed 對 Exploitive −0.29 [−1.24, +0.67]。
  - 探索性：新期間營運影響組內，核心停擺 Y 對 N/U 為 +1.20 [−1.46, +3.86]（16 對 105）。UMD 停擺天數在新期間幾乎全為 unknown（120／121），無法分析。
  - 解讀：v3 在 main 期間的探索性結果（發行人核心停擺 −5.05）沒有在獨立的新期間重現；新期間方向甚至為正。所有事件平均約 −0.8 個百分點的負向反應在兩期都存在，但營運影響事件並沒有比 Exploitive 更負。
- 2026-12-13 T6.3：
  - T6.3a–b：`analysis/v4/test_v4.py` 共 19 個測試，全部通過。
    - OLS 6 個：HC1 與 v3 相同、CR1 在每筆一群時等於 HC1、權重檢查、還原斜率、群聚。
    - 設計矩陣與 A3 權重 3 個；組別、極端值、雜湊、CAR 缺日 4 個；merge 的窗口邊界、Item 判定、6-K、申報歷史不足 3 個。
    - 真實資料 3 個：main 平均 CAR −0.7291（n = 192）；筆數與 summary 一致；重跑 merge_v4、analyze_v4 後 merged_v4.csv、events_car_v4.csv、summary_v4.json 的 SHA-256 不變。
    - v3 原有的 16 個測試仍全部通過。
  - T6.3c：prices/validate_v4.py → prices/validation_v4.md。
    1. SPY 重疊 623 個交易日，最大日報酬差 4.8e-7，通過。
    2. 用獨立實作重算新期間 265 筆 CAR：最大差 1.4e-14 個百分點，估計天數全同，0 筆不一致。
    3. 單日報酬絕對值 > 50% 的有 5 筆：TLS、GL、VEON、VKTX×2。查證後都是真實行情，不是分割或代號錯配，且都在估計窗；不處理。
    4. 改用新代號的 5 個代號都涵蓋事件窗，估計天數 220。
  - 沒有發現需要修正的錯誤，T6.2 結果不變。
- 2026-12-13 T6.4：
  - T6.4a–d：make_summary_v4.py → output/summary_v4.md；plot_v4.py → output/car_by_group_v4.png（RQ2a、RQ2b 三個樣本的差距與 Welch 95% CI；dataviz 參考調色盤前三色，all-pairs 驗證通過，對比不足的部分以直接標示補足）；report_v4.md；README.md。報告數字全部引自 summary_v4.md 與本檔。
  - T6.4e：commit 需要使用者同意，因此改為等效檢查。commit 前記錄新檔的 SHA-256，依 README 從控制變數起全部重跑（controls_v4、controls_supp_v4、controls_main_v4、merge_v4、analyze_v4 --main-only、analyze_v4、make_summary_v4、plot_v4、validate_v4）。結果：
    - 已追蹤的檔案 `git diff` 為空（本檔除外）；新檔的 SHA-256 全部相同，包括 PNG。
    - v4 的 19 個測試、v3 的 16 個測試都通過。
    - 凍結的嚴重度檔與 .sha256 一致。
    - 因此 commit 後 `git diff HEAD` 為空。
    - SEC 聯絡 email 只存在 .env。
- 2026-12-13 T8.1（事後探索）：
  - 輸出：exploratory/posthoc_v4.py → output/posthoc_v4.json（dde1974c…，重跑結果相同）、output/posthoc_v4.md（416488e6…）。prices/fetch_main_ext.py → prices/prices_main_ext.csv（a4a7ab85…）、prices/main_ext_check.md。T6.2 的凍結輸出未變。
  - 驗證：
    - 自寫窗口函式在 CAR[−1,+1] 與正式 CAR 的差為 0。
    - TOST 的 95% CI 與 v3 Welch 相同；等價判定與「90% CI 落在界限內」一致。
    - 延伸行情 168 個代號與 main 重疊日報酬全部一致（< 1e-5；第一版驗證誤把 main 不相連兩段之間的報酬拿來比，修正為只比對相鄰交易日）。
    - main 180 筆改用延伸行情；其餘 12 筆沿用 main 行情：9 個非 Yahoo 代號，加上 KVHI、SLF、VFC。後 3 筆因 main 行情有缺日，延伸行情算的 CAR[−1,+1] 與 main 相差 0.01–0.04 pp，依規則沿用 main。
  - 等價性檢定（界限是看過結果後才選，屬事後）：
    - RQ2a 合併在 ±1 pp 等價（90% CI [−0.64, +0.82]，p = 0.021），最小等價界限 ±0.82。
    - RQ2a 新期間 ±1.07；RQ2c 合併在 ±1 等價（p = 0.030）。
    - RQ2b 在任何界限都不等價（新期間最小界限 ±2.74）。
  - 更長事件窗：
    - H1 的負向反應集中在 [−1,+1]。新期間 [0,+5] −0.31 [−1.07, +0.46]、[0,+20] −0.28；main [0,+5] −1.04 [−2.01, −0.07]。
    - RQ2a 在任何窗口都沒有差距，合併 [0,+5] −0.27、[0,+10] −0.14、[0,+20] +1.31，CI 都含 0。
    - RQ2b 新期間隨窗口變長而變負：[0,+5] −1.36、[0,+10] −2.43、[0,+20] −3.59 [−10.72, +3.55]，處理組 11 筆，CI 都很寬。main 在 [0,+20] 反而是 +3.62。
    - RQ2c main [0,+5] −4.21 [−8.13, −0.28]（p = 0.037，含財報重疊，只有 main 期間）；新期間與合併都不顯著。
  - 解讀：營運影響與 Exploitive 的反應差距在合併樣本可視為小於 1 個百分點（事後等價）。新期間核心停擺組的長窗口負向趨勢只是探索線索，不能作為結論。
