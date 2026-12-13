# inputs 來源

| 檔案 | 來源 | SHA-256 |
|---|---|---|
| `audited_events.csv` | 交接查核包原件（ZIP SHA-256 開頭 `c47a432d`，前一輪解壓於 `analysis/date_sensitivity/handoff/data/`，現封存於 `C:\Users\alanchang\Desktop\cybersecurity_stock_impact_archive_v2\`）。不得修改。 | `439354b4047ae578c85a9e8aaef17a5d8172f93e2882d5c91dff8d8c60c4f38b` |

使用的欄位：`source_slug`、`symbol`、`original_symbol`、`eligibility`、`date_status`、`t0`、`operations_first`、`disclosure_timestamp`。

`operations_first` 的定義（查核包）：
- **Y**：首次公開揭露直接說明核心流程實際中斷。
- **N**：首次揭露明說核心作業照常。
- **U**：沒說、調查中，或只說「可能」受影響。

不以後來才知道的資訊回填。
