# 美國上市公司資安事件與短期股價反應

[主報告與統計表](output/report.md#5-實證結果) · [逐筆事件與納入狀態](data/events.csv)

|目錄|用途|
|---|---|
|[output](output/)|合併主報告、[四張圖](output/charts/)及既有簡報|
|[data](data/)|合併事件表、行情與上市查核表，UMD 匯出檔放在 [raw](data/raw/)|
|[analysis](analysis/)|v3 與 v4 研究紀錄、延伸樣本、合併分析程式及測試|
|[docs](docs/)|研究規劃、查核紀錄與[報告範本](docs/templates/report_template.md)。本機提案存放於 `docs/Project Proposal.pdf`，未納入版本控制。|

## 統一研究設計

研究沿用原始問題，使用 v4 擴充事件及修訂財務資料。分析單位為美國上市發行人的單次公開事件，同一代號與事件交易日只保留一筆。原始來源 192 筆，加上延伸來源 285 筆，其中 20 筆無法估計 CAR。兩批資料的實際事件日期有重疊，來源標記不等同年份。

- **RQ1** 使用 457 筆等權事件，以 SPY 市場模型計算三日 CAR，檢定平均值是否小於零。估計窗為 [−250,−31]，至少 120 筆有效配對，沿用原始 Figure 的短窗例外並另報排除結果。
- **RQ2** 保留 Exploitive、Disruptive、Mixed 三組。457 筆用於各組相對零與 Welch 組間檢定，兩組檢定分開進行 Holm 校正。兩個主要 OLS 模型使用相同的 405 筆完整資料，採 HC1 標準誤，比較控制對數市值與 P/B 前後的差異。
- **補充分析** 包括固定類型占比、同發行人及重疊事件窗群聚、年份固定效果與排除財報重疊。延伸資料依類型抽樣，固定占比僅檢查樣本組成的影響。歷史 [v4 報告](analysis/v4/report_v4.md) 另有營運影響及核心停擺假說。

## 重建主報告

使用 Python 3.10 以上與微軟正黑體、Noto Sans CJK TC 或 PingFang TC。安裝套件後可離線重算。

```powershell
python -m pip install -r requirements.txt
python analyze.py
```

[統一流程](analysis/v4/pooled_rq.py) 讀取 [合併清單](analysis/v4/merged_v4.csv)、兩批行情及原始查核資料，重新計算 CAR 並逐筆對照 v4 保存值。每次執行會重建報告、四張圖與 [477 筆事件表](data/events.csv)。事件表是輸出，請在原始來源維護資料。表中 period 為來源，year 取自 t0，in_rq1 和 in_rq2_ols 表示是否納入。car_pp 的單位為百分點。

## 原始來源與歷史版本


- `cyber_events_2026-11-13.csv` 與 `cyber_events_2026-12-02.csv` 是 UMD 的兩份原始匯出，分別含 2,951 與 667 筆。兩版有 617 筆識別碼重合，採 12 月 2 日版的事件內容和查核結果。
- `data/listing_review.csv` 涵蓋兩版聯集的 3,001 筆紀錄，保存上市比對、母子公司佐證、證據強度及樣本納入狀態。`source_exports` 記錄各事件出現在哪份匯出檔。
- `data/raw/events.csv` 保存 193 筆事件紀錄，其中 192 筆納入主分析。`analysis_status` 標明原篩選條件、待佐證的公開報導、短估計窗及首次公開超出研究期間等情況。各筆查核原因可依 `source_slug` 對照 `data/listing_review.csv`。
- `data/prices.csv` 保存計算 CAR 所需的個股與 SPY 美元還原收盤價。新增行情主要來自 Yahoo Finance。EA、FARM、MASI、SEM、SRDX、WBD 與 WOW 的歷史還原價來自 Stock Analysis。SKYD 沿用同一 Class B 普通股改名前的行情。BTM 採 ChartExchange 的分割調整收盤價，研究視窗內普通股無現金股息，事件日收盤價另與 SEC 公開文件交叉核對。

單獨重建原始版本可執行 `python analyze.py --original --event-results` 與 `python plot_car.py`，成果存至 `output/original/`。原始財務資料完整者為 163 筆，採 v4 修訂值後為 174 筆。

## 主報告圖表

- [整體 CAR 分布](output/charts/car-distribution.png)
- [依事件類型比較 CAR](output/charts/car-by-event-type.png)
- [依同期指定 8-K 查核結果比較 CAR](output/charts/car-by-8k.png)
- [CAR 隨事件日的分布](output/charts/car-timeline.png)

新增主樣本事件時，更新事件清單和股票比對表，將該事件標為 `included_car_sample`，並在行情表補齊估計期與事件視窗所需交易日。股票對應依據交易所名錄、公司申報與可追溯的母子公司關係。供應商或調查方須有自身受影響的證據。

`python prepare_features.py` 依事件 ID 從本機 UMD 原始匯出同步 `event_type`。`python prepare_controls.py` 可連網補查事件前財務資訊及同期 SEC 8-K／8-K/A 索引，並以 `SEC_USER_AGENT` 設定聯絡資訊。同期查核限事件窗內含 1.01、2.01、2.02、2.05 或 5.02 項的申報。財務估算保留資料日期與來源，Coupang 使用兩類普通股合計，Shell 每份 ADS 代表兩股普通股。

市值代理值以公開日前一交易日收盤價和當時已公開的股數估算。各類股數合計、等值換算及非美元權益的匯率來源可查 `finance_basis` 和來源欄位。股東權益為零或負值時，P/B 保留空白。若已知併購改變公司規模且缺乏當時可核實的同口徑資料，市值及 P/B 也保留空白。
