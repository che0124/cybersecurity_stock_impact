# analysis/v4：延伸研究期間（2021-04-16～2024）

目前的[合併主報告](../../output/report.md)沿用原始 RQ1 與三類 RQ2。在專案根目錄執行 `python analyze.py` 可透過 [pooled_rq.py](pooled_rq.py) 重建。以下保留當時 v4 的獨立研究設計與資料建置紀錄。文中「新期間」指延伸抽樣來源，實際事件日可能跨年。

延伸 main 與 [`../v3`](../v3/README.md)：加入 2021-04-16～2024 年的新事件，作為 v3 探索結果的獨立檢驗。檢驗的問題是：營運影響事件，以及發行人本身核心停擺的事件，CAR 是否比 Exploitive 更負？

- 報告：[`report_v4.md`](report_v4.md)；數字來源：[`output/summary_v4.md`](output/summary_v4.md)
- 分析計畫：[`analysis_plan_v4.md`](analysis_plan_v4.md)；日期規則：[`date_rule.md`](date_rule.md)
- 任務清單與執行紀錄：[`../../docs/tasks_v4.md`](../../docs/tasks_v4.md)

**main 與 v3 的檔案一律只讀，不修改：** `data/`、`output/`、`analyze.py`、`analysis/v3/`。新期間的 CAR 也呼叫 main 的 `analyze.market_car` 計算。

## 環境

- Python 3.14，需要 numpy、scipy、matplotlib。
- SEC 與 Yahoo 的原始回應快取在 `analysis/v4/.cache/`（gitignored）。重跑時會讀快取；沒有快取時才連線。
- 連線 SEC 需要在 `analysis/v4/.env` 設定 `SEC_USER_AGENT=名稱 聯絡email`。這個檔案已被 gitignore 排除，不要 commit。

## 重跑

在 repo 根目錄執行：

```bash
PY="C:/Users/alanchang/AppData/Local/Python/pythoncore-3.14-64/python.exe -X utf8"
# 控制變數（T7.7–T7.9）
$PY analysis/v4/controls/controls_v4.py          # → controls/controls_v4.csv（main 邏輯）
$PY analysis/v4/controls/controls_supp_v4.py     # → controls/controls_supp_v4.csv（新期間補值與修正）
$PY analysis/v4/controls/controls_main_v4.py     # → controls/controls_main_v4.csv（main 192 筆修正）
# 合併與分析（T6.1–T6.2）
$PY analysis/v4/merge_v4.py                      # → merged_v4.csv、merged_v4_dropped.csv、merged_v4_checks.md
$PY analysis/v4/analyze_v4.py --main-only        # 只用 main 期間重現 v3（驗證程式）
$PY analysis/v4/analyze_v4.py                    # → output/events_car_v4.csv、output/summary_v4.json
$PY analysis/v4/make_summary_v4.py               # → output/summary_v4.md
$PY analysis/v4/plot_v4.py                       # → output/car_by_group_v4.png
# 測試與驗證（T6.3）
$PY analysis/v4/prices/validate_v4.py            # → prices/validation_v4.md
$PY -m unittest discover -s analysis/v4 -p "test_v4.py"
# 事後探索（T8.1，不改變確認性結論）
$PY analysis/v4/prices/fetch_main_ext.py         # → prices/prices_main_ext.csv、main_ext_check.md（main 代號延伸行情）
$PY analysis/v4/exploratory/posthoc_v4.py        # → output/posthoc_v4.json、output/posthoc_v4.md
```

前段流程已經執行過，產出都已凍結；重跑會覆寫檔案，但內容應相同。各年份依序是：

1. `matching/match_v4.py --year Y`：抽樣框與候選。
2. `review/review_Y.py`：上市查核。
3. `review/dates_Y.py`：日期查核，含 `review/recheck_t76.py` 的重查。
4. `review/lib.py --year Y`：凍結 `events_v4_Y.csv`。
5. `coding/code_severity*_Y.py`：嚴重度編碼。
6. `prices/fetch_prices.py`：行情與 t0。

## 輸入與雜湊

| 檔案 | 說明 | SHA-256 |
|---|---|---|
| `new data/cyber_events_2026-12-12.csv` | UMD 匯出，12,688 筆，不進版本控制；來源見 [`inputs/SOURCE.md`](inputs/SOURCE.md) | `ee9fa325…aa4b` |
| `events_v4_2021.csv` | 凍結事件（T7.6 後） | `eb068752696042be6465389cd969511c162e715d23b45be1baae1331d2f8fe3b` |
| `events_v4_2022.csv` | 同上 | `2dd13f4587199ba58016202e7ff3de24de1fd16490fd4ef4b2fef632e3731feb` |
| `events_v4_2023.csv` | 同上 | `70709976430115dd8813aab48c7c3829881696fff804671356125e3014c210de` |
| `events_v4_2024.csv` | 同上 | `0901571781d7838633e0223cb92e7308cd03ee3406b8a500cea7bc235a701310` |
| `coding/severity_coded_Y.csv`、`severity_src_Y.csv` | 嚴重度主編碼、補充編碼；雜湊見同名 `.sha256` | — |
| `prices/prices_v4.csv` | 新期間行情（Yahoo chart v8 adjclose） | `34989a4dafff516f962dbe99dcb54b38350e30e3a37800ebd0e296ce9365cba4` |
| `prices/t0_v4.csv` | 新期間 t0 與行情涵蓋狀態 | `b9ebbed7d0e5561ccf1cbf6104cc7902bc353a4d2d8cfd5fc60e4e986adc4078` |
| `controls/controls_supp_v4.csv` | 新期間控制變數（final 欄） | `419ebb05a8111811877067c5caaf21607a6ba3e1db48afec178116a2c37affcf` |
| `controls/controls_main_v4.csv` | main 192 筆控制變數（final 欄） | `b4f34850033874b010ade6d5a2869142198244f920812ac844c673997394d4ac` |
| `merged_v4.csv` | 合併後 477 筆，不含 CAR；analyze_v4.py 會檢查雜湊 | `16b539c33643d359a46f5b7ffa15f7f0938e6bccd8a25c0f85ab4cbcf4438af1` |
| `output/events_car_v4.csv` | 每筆事件的 CAR | `979a2f22fc4be4f37eb599f30938a1c0a102588811e87c2d67d80d2e769d81b5` |
| `output/summary_v4.json` | 所有檢定結果 | `6cbbc8a71721f95694c2f0741115fd1c4682daffe298b97ef8f0fd039f1a8b31` |

2020 年的凍結檔（`events_v4_2020.csv` 等）依 A4 保留，但不進任何分析。

## 目錄

| 路徑 | 內容 |
|---|---|
| `matching/` | 抽樣框、上市比對、召回率測試 |
| `review/` | 上市查核、日期查核與 T7.6 重查 |
| `sec/` | SEC EDGAR 工具、CIK 對照、EDGAR 命中 |
| `coding/` | 嚴重度編碼規則、盲化工作表、凍結編碼 |
| `prices/` | 行情抓取、t0、行情驗證 |
| `controls/` | 控制變數（main 邏輯、補值與修正） |
| `merge_v4.py`、`analyze_v4.py` | 合併、主要分析 |
| `make_summary_v4.py`、`plot_v4.py` | 摘要與圖 |
| `test_v4.py` | 19 個測試，包含重現 main 平均 CAR −0.7291 與重跑雜湊不變 |
| `output/` | 程式產物；`profile.md` 為匯出檔概況（T0.2） |
| `exploratory/` | 事後探索：等價性檢定（TOST）與更長事件窗（T8.1） |
