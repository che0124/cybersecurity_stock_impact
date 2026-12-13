# inputs 來源

| 檔案 | 說明 | SHA-256 |
|---|---|---|
| `new data/cyber_events_2026-12-12.csv`（repo 根目錄，使用者下載，不移動、不修改） | UMD / GoTech Cyber Events Database 2.0（cybereventsdatabase.org）匯出，event_date 涵蓋 2020-01 至 2026-12，共 12,688 筆 | `ee9fa3250fc87b635f4bb53b8be6a7a35f9d12868d3a63737f9daf7a70d7aa4b` |
| `cyber_events_2026-11-13.csv`（main） | 舊匯出 | `c09a0587f4ae14c1dee187d01c59318598a687e0f50ddcce690c9b89e842ceec` |
| `cyber_events_2026-12-02.csv`（main） | 舊匯出 | `37de3b338ff2159c9e385abd5a3d6f77f1ae37dd6b90c10e0797400e27dfc5a9` |

- 新檔包含舊聯集 3,001 筆；重疊紀錄的 event_type、reported_date、event_date、organization、source_url 完全相同，只有 1 筆 country 不同（見 `output/profile.md`）。
- 2025 年以前的 `reported_date` 被 UMD 處理流程設為空值（change_log："enforced reported_date rule (NA pre-2025)"），因此 v4 的日期以 `event_date` 與 `source_url` 為起點，依 `date_rule.md` 查證。
- 引用：Harry, C., & Gallagher, N. (2018). Classifying cyber events. *Journal of Information Warfare*, 17(3), 17–31.
