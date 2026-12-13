# v3 任務清單：營運影響事件的股價反應

> 依 `docs/research_plan_v3.md` 第 4 節的建議順序執行：
> 1. 合併組別 C，並併入首次營運狀態。
> 2. 嚴重度與產業。
> 3. 抽樣估計待確認發行人 B。
> 4. 依結果再決定是否延長研究期間 A；延長期間不在本清單內。
>
> 每項完成後在「執行紀錄」寫下日期、結果、偏離與原因。

## 約束

- **資料：** 以 main `be6d29f` 的資料為準，包括 `data/events.csv`、`listing_review.csv`、`prices.csv`。
- **不修改的檔案：** `data/`、`output/`、`analyze.py`、`plot_car.py`、`prepare_*.py`、`report_template.md`、根目錄的 `README.md`。
- **新檔案位置：** 只放在 `analysis/v3/` 與 `docs/`。
- **CAR 來源：** 呼叫 `analyze.load_analyzed_events()` 取得 CAR。這個函式不寫檔，所以不會重新產生 `output/report.md`。
- **日期：** 主分析採 main 的事件日。尚未和 joseph 對齊規則 A、B，因此以查核包日期另做敏感度分析。
- **盲化：** 嚴重度的編碼與抽樣查核，都在不含 CAR 的工作表上進行。
- **Git：** 不 commit、不 push。
- **Python：** 使用 `C:\Users\alanchang\AppData\Local\Python\pythoncore-3.14-64\python.exe -X utf8`。

## Phase 0 準備

- [x] **T0.1 記錄基準。**
  - 記錄 HEAD 與 `data/` 三個檔案的 SHA-256。
  - 呼叫 `load_analyzed_events()`，確認 192 筆的平均 CAR 為 −0.7291，與 main 的 `output/report.md` 一致。
- [x] **T0.2 帶回查核包。**
  - 從封存複製 `audited_events.csv` 到 `analysis/v3/inputs/`，記錄來源與 SHA-256。
  - 這是查核包原件，不修改。
- [x] **T0.3 建立目錄。** 建立 `analysis/v3/{inputs,coding,sampling,output}`。

## Phase 1 營運影響：合併組別與首次營運狀態

- [x] **T1.1 先寫分析計畫，再看任何新結果。**
  - 寫 `analysis/v3/analysis_plan.md`，內容包括：假說、分組定義、檢定方法、穩健性檢查清單、多重比較的處理方式。
  - 計畫中要揭露哪些數字事先已經看過：main 報告的三組平均，以及前一輪 Y/N 的結果。
- [x] **T1.2 建立資料集。**
  - 以 `source_slug` 一對一合併三個來源：
    - 192 筆事件與 CAR。
    - UMD 欄位：event_subtype、motive、actor_type、industry、magnitude、duration、scope。
    - 查核包的 `operations_first` 與查核日期。
  - **驗證：** 筆數與 slug 集合一致；合併到營運狀態的事件為 151 筆。
- [x] **T1.3 主要分析。**
  - **H1：** 平均 CAR，重現 main 的結果。
  - **RQ2a：** 營運影響組（Disruptive + Mixed）對 Exploitive。
    - 計算 Welch 差、秩和檢定。
    - 計算 OLS（CAR ~ 營運影響 + ln 市值 + P/B，HC1 標準誤）。
  - **RQ2b：** 首次營運狀態 Y 對 N（151 筆子樣本）。
  - **兩種衡量方式的關係：** 交叉表；Disruptive、Mixed 分別看方向是否一致。
  - **Holm 校正：** RQ2a 與 RQ2b 的主要檢定。
- [x] **T1.4 穩健性檢查。**
  1. 排除同期有指定 8-K 的事件（`confound_status = recorded_8k`）。
  2. 依序暫不計入絕對 CAR 最大的事件。
  3. 改用順延一個交易日的 CAR（main 已有 `car_next_session_pp`）。
  4. 只用原篩選條件的樣本（`included_car_sample`）。
  5. 日期規則敏感度：查核包日期為 exact 或 session-supported、且與 main 不同的事件，改用查核日期重算 CAR。
- [x] **T1.5 單元測試。** 涵蓋一對一合併、分組定義、統計函式、重現 main 的平均 CAR。
- [x] **T1.6 產出。**
  - `output/summary.md` 由程式產生。
  - 圖：各組 CAR 分布，以及營運影響組的逐筆圖。
  - 目視檢查圖面。

## Phase 2 嚴重度與產業（探索性）

- [x] **T2.1 寫編碼規則。**
  - 寫 `coding/severity_rules.md`，只依 UMD 的 magnitude、duration、scope、description 文字編碼：
    - 停擺天數分級：1 天以內、2 至 7 天、超過 7 天、無法判斷。
    - 核心營運是否停擺：Y、N、U。
  - 產業依賴度依 UMD 的 industry 欄位分組，規則事先寫定：製造、醫療、運輸倉儲、零售，對比其他產業。
- [x] **T2.2 編碼。**
  - 在不含 CAR 的工作表上編碼，範圍是營運影響事件，約 26 筆。
  - 只有單一編碼者，報告中要註明。
- [x] **T2.3 分析。**
  - 在營運影響事件中，比較嚴重度、產業與 CAR 的關係：分組描述與秩相關。
  - 樣本很小，只報估計值與區間，不做顯著性宣稱。

## Phase 3 抽樣估計待確認發行人的比例

- [x] **T3.1 抽樣。**
  - 以固定種子，從 1,779 筆 `issuer_mapping_unresolved` 隨機抽 100 筆。
  - 工作表只含組織名稱、UMD 欄位與來源，不含任何報酬或股價資訊。
- [x] **T3.2 逐筆查核。**
  - 判斷事件當時，該組織或其控股母公司是否在美國交易所上市。
  - 分類沿用 main `listing_review.csv` 的狀態，並記錄證據連結。
  - 每筆設查核時間上限，查不出來的記為無法判定。
- [x] **T3.3 估計與建議。**
  - 估計可以對到上市公司的比例（Wilson 95% CI）。
  - 推估全面處理 1,779 筆後，可能新增的事件數與營運影響事件數。
  - 寫成延長期間（選項 A）與全面比對（選項 B）的決策建議。

## Phase 4 報告與交付

- [x] **T4.1 撰寫報告。**
  - 寫 `analysis/v3/report_v3.md`，數字只引用 `output/summary.md`。
  - 寫明以下限制：非預先登記、檢定力、單一編碼者、日期規則尚未和 joseph 對齊。
- [x] **T4.2 撰寫 README。** 寫 `analysis/v3/README.md`：重跑指令、輸入來源與雜湊值。
- [x] **T4.3 最終驗證。**
  - 從頭重跑全部程式與測試。
  - 確認 `git diff HEAD` 為空（追蹤中的檔案沒有任何變動），並記錄 git status。
  - 寫交付說明。

## 執行紀錄

（每項完成後在此追加。）

- 2026-12-12 T0.1：HEAD be6d29f；events da1ce0b1…、listing_review ef319018…、prices 9f5a300d…。load_analyzed_events() 得 192 筆、平均 −0.7291，與 main report 一致；git status 只有未追蹤的 docs/。
- 2026-12-12 T0.2–T0.3：audited_events.csv 自封存複製到 analysis/v3/inputs/，SHA-256 439354b4… 與原件相同；來源寫在 inputs/SOURCE.md。
- 2026-12-12 T1.1：analysis_plan.md 先於任何新結果寫定，並揭露事前已知的 main 三組平均與前一輪 Y/N 結果。
- 2026-12-12 T1.2：192 筆一對一合併。偏離：任務寫「151 筆有營運狀態」，依分析計畫只用 eligibility = confirmed，實際 111 筆（Y 15、N 29、U 67）；原 151 含 pending／exclude 列。
- 2026-12-12 T1.3–T1.4：RQ2a 營運影響 − Exploitive −1.97（CI 含 0），RQ2b Y − N −3.08（CI 含 0），Holm 後皆 0.188。排除同期指定 8-K 後兩者都約為 0。
- 2026-12-12 T1.5：16 個測試通過（含 T2 的凍結與覆蓋檢查）。
- 偏離（順序）：為維持嚴重度編碼的盲化，先做 T2.1–T2.2（在不含 CAR 的工作表上編碼），才產生 T1.6 的逐筆表與圖。編碼前只看過彙總統計，沒看過營運影響組的逐筆 CAR。
- 2026-12-12 T2.1–T2.2：severity_rules.md；26 筆編碼，凍結 SHA-256 2e8fd146…。編碼前（未看 CAR）追加 entity_level 變數（發行人本身 vs 子公司／品牌），因為工作表顯示多筆事件發生在大集團子公司（KO/Fairlife、IBM/Red Hat、BRK/See's、MSFT/Blizzard）。
- 新增查證（計畫外）：營運影響組 7 筆同期 8-K 的申報項目，以網頁讀取 SEC 原文確認：5 筆含 Item 2.02 財報（LEE、MASI、UNFI、BLDR、UFPT），2 筆為 5.02 治理事項（NUE、CCLD）。存為 inputs/opimpact_8k_items.csv，並新增 earnings_overlap_check。原因：排除同期 8-K 後效果消失，必須分辨是財報干擾還是資安影響本身。
- 2026-12-12 T1.6／T2.3：summary.md 由程式產生；兩張圖已目視檢查並修正圖例位置。主要結果：營運影響組排除 5 筆財報重疊後 −0.87，Exploitive −0.51，差 −0.36（CI [−3.49, +2.76]）；探索性的「發行人本身且核心停擺」13 筆 −5.51，排除同期 8-K 後 9 筆 −3.27，與 Exploitive 差 −2.77（CI 含 0）。
- 2026-12-12 T3.1：make_sample.py，種子 20261212，自 1,779 筆抽 100 筆（Disruptive 29、Exploitive 60、Mixed 9、Undetermined 2）；工作表不含報酬或股價。
- 2026-12-12 T3.2：make_checked.py → sample_checked.csv。6 筆網頁查證（GLBE、PBR、ZCAR、DIS、EVTC、Piskarevsky），94 筆依常識分類（basis = judgement）。結果：未上市 76、身分未揭露 17、確認上市 2、控股子公司 2、供應商或產品 2、事件前已停牌 1。偏離：狀態另加 undetermined_victim 表示「無法判定」；另加 match_tier（strict／lenient）區分自身受害與未證實宣稱。
- 2026-12-12 T3.3：yield_v3.json 與 sampling/yield_memo.md。嚴格 2/100（Wilson 0.6%–7.0%，推估約 36 筆），寬鬆 4/100（1.6%–9.8%，約 71 筆），營運影響 0/38（上限 9.2%，約 72 筆以內）。新發現：1,779 筆中美國紀錄只有 10 筆，main 已處理完美國紀錄，母體幾乎都是非美國。建議選項 A 優先，B 不全面做；另提出 B′（抽查 996 筆美國 no_direct_match）供決定。
- 2026-12-12 T4.1：analysis/v3/report_v3.md。報告中 90 個小數全部可在 output/summary.md 或 sampling/yield_memo.md 找到（程式比對）。限制寫明：非預先登記、檢定力、單一編碼者、日期規則未對齊、同期財報的歸因。
- 2026-12-12 T4.2：analysis/v3/README.md，含重跑指令、輸入雜湊、依賴（numpy、scipy、matplotlib）。
- 2026-12-12 T4.3：從頭重跑 7 支程式與測試（16 個通過）；重跑前後 analysis/v3 所有檔案的 SHA-256 完全相同（含 PNG）；git diff HEAD 為空；git status 只有未追蹤的 analysis/、docs/；HEAD be6d29f。已刪除測試產生的 analysis/v3/__pycache__。
