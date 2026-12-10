# 美國上市公司資安事件與短期股價反應

以 UMD 事件資料及美股保存行情進行短期事件研究。分析單位是可對應美國交易所上市發行人的單次公開事件紀錄，涵蓋受控子公司與交易所上市 ADR。同一股票在同一分析交易日只納入一筆。主分析包含部分受影響情形尚待佐證的公開報導，另依原篩選條件做敏感度檢查。

## 研究問題

1. **主問題（RQ1）**　資安事件公開前後，三日累積異常報酬（CAR）平均是否為負？以 SPY 為基準，用事件日前第 250 至第 31 個交易日估計市場模型，再計算 `[-1,+1]` 三日 CAR。主分析有 192 筆事件，涵蓋 176 個美股代號。其中 191 筆至少有 120 筆有效配對。Figure 採至少 60 筆有效配對的短估計窗規則，實際有 77 筆。敏感度檢查包含限原篩選條件的 180 筆，以及限標準估計窗門檻的 191 筆。
2. **事件類型（RQ2）**　控制事件公開前的對數市值與股價淨值比（P/B）後，UMD 三種事件類型的平均三日 CAR 相差多少？以同一批財務資料完整的 163 筆事件，比較只含事件類型和加入兩項財務共變數的 OLS 模型，並使用 HC1 穩健標準誤。另以全部 192 筆有類型的事件呈現未調整的 Welch 組間差值、信賴區間和 Holm 校正的 p 值，以及各組平均 CAR 相對零的檢定。

`announcement_date` 採目前可查證的同一事件最早公開報導、公司公告或監管公示日期。休市日或經核對為美東盤後發布的事件對應到下一個 SPY 交易日（`t0`）。監管機關公開清冊僅列通報日的個案，以該日為公開日期代理。發布時分缺漏的個案依現有資料暫定 `t0`，主分析資格由 `analysis_status` 判定。結果適用於目前納入的樣本，解讀時需考量上市比對尚未完成的紀錄及同期公司消息。

## 必要資料與成果

- `cyber_events_2026-11-13.csv` 與 `cyber_events_2026-12-02.csv` 是 UMD 的兩份原始匯出，分別含 2,951 與 667 筆。兩版有 617 筆識別碼重合，採 12 月 2 日版的事件內容和查核結果。
- `data/listing_review.csv` 涵蓋兩版聯集的 3,001 筆紀錄，保存上市比對、母子公司佐證、證據強度及樣本納入狀態。`source_exports` 記錄各事件出現在哪份匯出檔。
- `data/events.csv` 保存 193 筆事件紀錄，其中 192 筆納入主分析。`analysis_status` 標明原篩選條件、待佐證的公開報導、短估計窗及首次公開超出研究期間等情況。各筆查核原因可依 `source_slug` 對照 `data/listing_review.csv`。
- `data/prices.csv` 保存計算 CAR 所需的個股與 SPY 美元還原收盤價。新增行情主要來自 Yahoo Finance。EA、FARM、MASI、SEM、SRDX、WBD 與 WOW 的歷史還原價來自 Stock Analysis。SKYD 沿用同一 Class B 普通股改名前的行情。BTM 採 ChartExchange 的分割調整收盤價，研究視窗內普通股無現金股息，事件日收盤價另與 SEC 公開文件交叉核對。
- `output/report.md` 是研究報告。執行 `analyze.py` 會依 `report_template.md` 與現有資料重新產生報告。需要保留的正文修改可寫入範本。

## 重現分析

使用 Python 3.10 以上。安裝依賴後，可使用保存資料離線重算。

```powershell
python -m pip install -r requirements.txt
python analyze.py
```

需要抽查逐筆 CAR 時，執行 `python analyze.py --event-results`。匯出的 `output/event_results.csv` 只含比對鍵、日期、估計配對數與兩個 CAR 計算值，可依 `source_slug` 連回事件清單。

需要重建探索性圖表時，安裝 Matplotlib 3.7 以上及繁體中文字型（例如微軟正黑體或 Noto Sans CJK TC），再執行 `python plot_car.py`。圖表會用同一套市場模型重算三日 CAR，並寫入 `output/`。

- [整體 CAR 分布](output/car-distribution.png)
- [依事件類型比較 CAR](output/car-by-event-type.png)
- [依同期指定 8-K 查核結果比較 CAR](output/car-by-8k.png)
- [CAR 隨事件日的分布](output/car-timeline.png)

新增主樣本事件時，更新事件清單和股票比對表，將該事件標為 `included_car_sample`，並在行情表補齊估計期與事件視窗所需交易日。股票對應依據交易所名錄、公司申報與可追溯的母子公司關係。供應商或調查方須有自身受影響的證據。

`python prepare_features.py` 依事件 ID 從本機 UMD 原始匯出同步 `event_type`。`python prepare_controls.py` 可連網補查事件前財務資訊及同期 SEC 8-K／8-K/A 索引，並以 `SEC_USER_AGENT` 設定聯絡資訊。同期查核限事件窗內含 1.01、2.01、2.02、2.05 或 5.02 項的申報。財務估算保留資料日期與來源，Coupang 使用兩類普通股合計，Shell 每份 ADS 代表兩股普通股。

市值代理值以公開日前一交易日收盤價和當時已公開的股數估算。各類股數合計、等值換算及非美元權益的匯率來源可查 `finance_basis` 和來源欄位。股東權益為零或負值時，P/B 保留空白。若已知併購改變公司規模且缺乏當時可核實的同口徑資料，市值及 P/B 也保留空白。
