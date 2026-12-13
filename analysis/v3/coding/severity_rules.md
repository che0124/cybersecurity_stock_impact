# 嚴重度編碼規則（營運影響事件）

## 範圍與方式

- **範圍：** `event_type` 為 Disruptive 或 Mixed 的事件，共 26 筆。
- **依據：** 只使用 UMD 匯出的 magnitude、duration、scope、description 文字。不查外部資料，不看任何報酬或 CAR。
- **工作表：** `severity_sheet_blind.csv`，由 `make_severity_sheet.py` 產生。

## 變數

### 1. `downtime`（停擺時間）

依 duration 欄位判斷；duration 為 NA 或 Undetermined 時，改看 description 中明確寫出的時間。

| 代碼 | 定義 |
|---|---|
| `le1d` | 明確寫出 1 天以內恢復 |
| `2to7d` | 2 至 7 天，包含「several days」「一週」 |
| `gt7d` | 超過 7 天，包含「at least 10 days」「weeks」「ongoing」且已超過 7 天 |
| `unknown` | 沒有足以判斷的時間資訊 |

### 2. `core_halt`（核心營運是否停擺）

| 代碼 | 定義 |
|---|---|
| `Y` | 文字明確寫出生產、出貨、銷售、服務提供等核心營運停止或大範圍中斷，例如「manufacturing halted」「e-commerce offline」「shipping disrupted」 |
| `N` | 只影響內部 IT、部分系統，或明說核心營運照常 |
| `U` | 無法判斷 |

### 3. `ransomware`（勒索軟體）

| 代碼 | 定義 |
|---|---|
| `Y` | 文字提到 ransomware、encrypted 或勒索 |
| `N` | 沒有提到 |

### 4. `dependent_industry`（營運依賴度高的產業）

由程式依 UMD 的 industry 欄位判定，不人工編碼。

- **1：** 製造（manufacturing）、醫療（health care）、運輸倉儲（transportation and warehousing）、零售（retail trade）、批發（wholesale trade）。
- **0：** 其他產業。

### 5. `entity_level`（受影響的是發行人本身，還是子公司或品牌）

2026-12-12 在編碼前、未看 CAR 時追加。依 organization 欄位與 `data/events.csv` 的上市代號判斷。

| 代碼 | 定義 |
|---|---|
| `issuer` | 受影響的是上市公司本身，或帶有母公司名稱的主要營運子公司（例如 MUFG Bank 之於 MUFG），或是發行人的核心產品（例如 Truth Social 之於 DJT） |
| `subsidiary` | 受影響的是多角化母公司旗下另有名稱的子公司、單一產品或品牌（例如 Fairlife 之於 KO、Red Hat 之於 IBM） |

## 處理原則

- 有疑義時，選比較保守的代碼：`unknown` 或 `U`。
- 每筆都要在 `note` 欄寫下判斷依據的關鍵字。
- 只有單一編碼者（Claude）。報告中要註明，並請組員抽查。
