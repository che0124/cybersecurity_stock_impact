# 補充嚴重度編碼規則（A2；新期間營運影響事件）

寫定：2026-12-12，在計算任何新事件的 CAR 之前。主編碼（`severity_coded_<year>.csv`，依 v3 規則）不變。

## 為什麼需要

2025 年以前 UMD 的 magnitude、duration、scope 全空，description 通常只有一句話，所以主編碼的 `core_halt` 多為 U（2024 年 23 筆中有 11 筆）。這反映的是欄位不完整，不是事件不嚴重。

## 依據

依序使用以下來源，記下實際用到的網址：

1. 公司自己的揭露：8-K／6-K、新聞稿、狀態頁或官方聲明。
2. 主管機關公告。
3. T2.2 記錄的首次來源或證實來源（媒體報導）。

**限制：**
- 只看事件公開後約兩週內的描述，不用事後的財報損失數字，以免混入事後資訊。
- 不看股價、報酬或 CAR。行情檔雖已下載，編碼時不開啟。

## 變數

定義與 v3 `severity_rules.md` 完全相同，只是依據改為上述來源：

- `core_halt_src`：Y／N／U。
- `downtime_src`：le1d／2to7d／gt7d／unknown。

`ransomware` 與 `entity_level` 沿用主編碼，不重編。

## 處理原則

- 有疑義時選比較保守的代碼：U 或 unknown。
- 每筆在 `src_note` 寫下判斷用的關鍵字，在 `src_url` 寫下網址。
- 單一編碼者（Claude），請組員抽查。
- 每年編完後凍結 SHA-256，寫入 `docs/tasks_v4.md`。
