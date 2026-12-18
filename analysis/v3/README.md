# analysis/v3：營運影響事件的股價反應

在 main（`be6d29f`）已完成的事件研究上延伸：營運影響事件（UMD Disruptive + Mixed，或首次公告即說營運中斷）的 CAR 是否比資料竊取類事件更負？另外也看嚴重度與產業依賴度，並評估擴充樣本的路線。

- 報告：[`report_v3.md`](report_v3.md)
- 分析計畫：[`analysis_plan.md`](analysis_plan.md)
- 任務清單與執行紀錄：[`../../docs/tasks_v3.md`](../../docs/tasks_v3.md)

不修改 main 的任何檔案。CAR 由 main 的 `analyze.load_analyzed_events()` 計算；這個函式不寫檔。

## 重跑

在 repo 根目錄執行。需要 numpy、scipy、matplotlib。main 的 `analyze.py` 本身需要 numpy。

```bash
PY="C:/Users/alanchang/AppData/Local/Python/pythoncore-3.14-64/python.exe"
"$PY" -X utf8 analysis/v3/analyze_v3.py                 # → output/events_v3.csv, summary_v3.json
"$PY" -X utf8 analysis/v3/make_summary_v3.py            # → output/summary.md（報告數字唯一來源）
"$PY" -X utf8 analysis/v3/plot_v3.py                    # → output/car_by_group.png, opimpact_events.png
"$PY" -X utf8 -m unittest discover -s analysis/v3 -p "test_*.py"
# 下列兩支已執行過，結果是凍結或人工判斷的輸入；重跑會覆寫工作表，但內容應相同
"$PY" -X utf8 analysis/v3/coding/make_severity_sheet.py # → coding/severity_sheet_blind.csv（不含 CAR）
"$PY" -X utf8 analysis/v3/sampling/make_sample.py       # → sampling/sample_worksheet.csv（種子 20261212）
"$PY" -X utf8 analysis/v3/sampling/make_checked.py      # → sampling/sample_checked.csv, yield_v3.json
```

## 輸入與雜湊

| 檔案 | 說明 | SHA-256 |
|---|---|---|
| `data/raw/events.csv`（main） | 192 筆事件 | `da1ce0b1e97c802d1d8aabee047933e3c708b438ea6a6d524ed5faa54a50d2e3` |
| `data/prices.csv`（main） | 行情 | `9f5a300d03fa8967c3cae45033092efd9583e1532104710de56f3c93a8bad41e` |
| `inputs/audited_events.csv` | 前一輪查核包原件：`operations_first`、查核日期。來源見 [`inputs/SOURCE.md`](inputs/SOURCE.md) | `439354b4047ae578c85a9e8aaef17a5d8172f93e2882d5c91dff8d8c60c4f38b` |
| `coding/severity_coded.csv` | 嚴重度編碼，已凍結，程式會檢查雜湊 | `2e8fd1468f0f39269dbdf7173ac13a37c6db150cd292aa7405c9fb2ebfe0e997` |
| `inputs/opimpact_8k_items.csv` | 營運影響組 7 筆同期 8-K 項目，人工查 SEC 原文 | — |
| `sampling/sample_checked.csv` | 100 筆抽樣的上市查核結果（由 `make_checked.py` 的人工判斷表產生） | — |

## 目錄

| 路徑 | 內容 |
|---|---|
| `analyze_v3.py` | 合併資料、主要比較、穩健性、嚴重度、同期財報檢查 |
| `make_summary_v3.py`、`plot_v3.py` | 摘要表與圖 |
| `test_analyze_v3.py` | 16 個測試，包含重現 main 的平均 CAR −0.7291 |
| `coding/` | 嚴重度編碼規則、盲化工作表、凍結的編碼結果 |
| `sampling/` | 待確認發行人的抽樣、查核與比例估計（[`yield_memo.md`](sampling/yield_memo.md)） |
| `output/` | 程式產物 |
