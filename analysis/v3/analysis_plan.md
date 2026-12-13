# v3 分析計畫（在計算任何新結果前寫定）

> 2026-12-12 寫定。之後若要修改，只能追加，並在 `docs/tasks_v3.md` 記錄原因。

## 寫定前已知的數字（必須揭露）

- main 報告（192 筆）的三組平均 CAR：
  - Exploitive −0.46（n = 166）
  - Disruptive −4.43（n = 13）
  - Mixed −0.43（n = 13）
- Disruptive − Exploitive 的 Welch p = 0.027，Holm 校正後 0.080。
- 前一輪的 74 筆子樣本中，首次營運狀態 Y 組 −4.49、N 組 −1.49（使用不同的日期版本）。

因此以下檢定**都不是驗證性的**。尤其已知 Mixed 組的平均接近 Exploitive，所以合併組別（RQ2a）預期會稀釋 Disruptive 的差距。合併是依研究計畫 v3 的建議而做，不是看結果後的選擇。

## 樣本與資料

- **事件：** main `load_analyzed_events()` 的 192 筆。CAR 為 CAR[-1,+1]，使用 SPY 市場模型，估計期 [-250,-31]，最少配對數依 main 的規則。
- **事件類型：** `data/events.csv` 的 `event_type`，來自 UMD。
- **首次營運狀態：** 查核包 `operations_first`，依 `source_slug` 合併，只用 `eligibility = confirmed` 的列。
- **控制變數：** `ln_market_cap_proxy`、`pb_proxy`，與 main 相同。

## 假說與主要檢定

| 編號 | 比較 | 主要檢定 | 輔助 |
|---|---|---|---|
| H1 | 全部 192 筆的平均 CAR < 0 | 單樣本 t 檢定，另報群聚 CI（同一發行人或窗口重疊視為同一群） | — |
| RQ2a | 營運影響組（Disruptive + Mixed）對 Exploitive | Welch 平均差與 95% CI | 秩和檢定；OLS：CAR ~ 營運影響 + ln 市值 + P/B（HC1 標準誤） |
| RQ2b | 首次營運狀態 Y 對 N | Welch 平均差與 95% CI | 秩和檢定；OLS：CAR ~ Y + ln 市值 + P/B（HC1 標準誤） |

- **多重比較：** RQ2a 與 RQ2b 兩個 Welch p 值做 Holm 校正。
- **描述性比較（不做顯著性宣稱）：**
  - Disruptive、Mixed 分別對 Exploitive。
  - 營運影響組 × Y/N/U 的交叉表。

## 穩健性檢查（RQ2a、RQ2b 都要做）

1. 排除同期有指定 8-K 的事件（`confound_status = recorded_8k`）。
2. 依序暫不計入絕對 CAR 最大的 1 到 3 筆。
3. 改用順延一個交易日的 CAR（`car_next_session_pp`）。
4. 只用 `included_car_sample`，也就是排除公開報導樣本與短估計窗樣本。
5. **日期規則：** 查核包日期為 exact 或 session-supported、代號相同、且與 main 不同的事件，改用查核日期重算 CAR。重算時用同一個市場模型，最少配對數為 120。

## 報告原則

- 以估計值與 95% CI 為主，p 值為輔。
- 營運影響組的 n 很小。只要 CI 包含 0，就寫「方向一致但證據不足」。
