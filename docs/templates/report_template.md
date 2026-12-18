# 美國上市公司資安事件與短期股價反應

## 摘要

本研究以事件研究法估計資安事件公開前後的短期股價反應，並探索不同事件類型的反應差異。以 University of Maryland Cyber Events Database（UMD）匯出檔為事件來源，經上市發行人比對、日期核對及行情篩選後，分析樣本包含 **$event_count 筆事件、$symbol_count 個美股代號**。以 SPY 為市場基準，估計事件日前一日至後一日的累積異常報酬（CAR）。$abstract_results

## 1. 研究動機與目的

企業依賴資訊系統維持交易、交付及客戶服務。資安事件一旦公開，投資人可能重新估計服務中斷造成的收入損失、修復與賠償費用，以及客戶信任受損對未來現金流的影響。事件的經濟含意也會隨受影響資產與公開資訊而變。例如，機密資料遭存取與服務中斷可能經由不同管道影響估值，因此只計算整體平均值，容易掩蓋各類事件的差異。

既有研究已用同一資料庫比較三類事件的股價反應。Huygen 與 Beulen（2025）涵蓋 2014 至 2023 年，本研究將觀察延伸至較近期的美股事件樣本，檢視平均反應與事件類型差距，並比較事件時點、極端值及同期公司申報對結果的影響。2023 年 SEC 採行資安揭露規則，提供近期樣本的制度背景。研究樣本同時包含公司申報與公開報導，研究設計估計的是事件公開附近的股價反應。 [Huygen 與 Beulen（2025）](https://doi.org/10.1016/j.ssaho.2025.101770) · [SEC 資安揭露規則公告](https://www.sec.gov/newsroom/press-releases/2023-139)

本研究的價值在於提供可與既有三分類研究比較的近期估計，並量化結果對事件時點和同期消息篩選的敏感度。對企業管理者與投資人而言，這些結果有助於判斷公開資訊能支持多精確的市場反應估計，以及哪些情況需要回查個別事件。

- **RQ1**　資安事件公開前後三個交易日，受影響上市發行人的平均 CAR 是否為負？
- **RQ2**　控制事件公開前的企業規模與 P/B 後，UMD 三種事件類型的平均三日 CAR 相差多少？

## 2. 文獻回顧與研究假說

### 2.1 資安揭露與市場估值

Campbell 等人（2003）以報紙報導的美國上市公司資訊安全事件進行事件研究。整體負向反應的證據有限，但涉及機密資訊遭未授權存取的事件出現明顯下跌。Kamiya 等人（2021）進一步從風險管理和聲譽解釋異質性，以公開揭露且涉及資料外洩的攻擊為樣本，發現個人財務資訊外洩事件的三日 CAR 約為 −1.09%。這兩篇研究把市場反應與被影響資料的性質連起來，支持同時估計整體平均與分組差異。 [Campbell 等人（2003）](https://doi.org/10.3233/JCS-2003-11308) · [Kamiya 等人（2021）](https://doi.org/10.1016/j.jfineco.2019.05.019)

公開資訊反映於股價的觀點解釋了為何以短期事件窗觀察。負號來自對現金流的推論。若新資訊使投資人調高對修復、停工或法律費用的預期，或下修對未來銷售的預期，在其他條件相同時，估值會下降。事件研究以估計的正常報酬扣除市場整體變動，將這項預期轉成可檢定的結果。 [Fama（1970）](https://doi.org/10.1111/j.1540-6261.1970.tb00518.x) · [MacKinlay（1997）](https://www.bu.edu/econ/files/2011/01/MacKinlay-1996-Event-Studies-in-Economics-and-Finance.pdf)

**H1　資安事件公開前後三個交易日的平均 CAR 小於零。**

### 2.2 事件類型與揭露方式

Huygen 與 Beulen（2025）用 CISSM Cyber Events Database 的 405 筆事件、295 個上市實體，比較 Exploitive、Disruptive 和 Mixed 三類，並報告 Exploitive 與 Mixed 在其短期及長期分析中均有負向價格反應。本文沿用 UMD 分類做近期樣本的探索性比較。營運受阻可能帶來收入延後與恢復成本，未授權存取可能帶來通知、賠償與信任損失。由於事件嚴重程度、揭露的資訊量與公司對受影響系統的依賴程度會變動，RQ2 以估計組間差值及其不確定性為主。 [Huygen 與 Beulen（2025）](https://doi.org/10.1016/j.ssaho.2025.101770)

Gordon 等人（2024）比較 670 筆公開公司資安事件，發現經 8-K 揭露與經其他管道曝光的事件，股價反應幅度和持續時間有差異。Foerderer 與 Schuetz（2022）發現新聞環境與資料外洩的公告時機、投資人反應有關。這些證據支持記錄公開來源與交易時點，並查核視窗內可能同時影響價格的申報。 [Gordon 等人（2024）](https://doi.org/10.1016/j.jaccpubpol.2024.107226) · [Foerderer 與 Schuetz（2022）](https://doi.org/10.1287/mnsc.2021.4264)

## 3. 資料來源、樣本與變項

### 3.1 來源與篩選

以 UMD 的 [11 月 13 日匯出檔](../$previous_source_file)和 [12 月 2 日匯出檔](../$source_file)依事件識別碼取聯集，共 **$original_count 筆**原始紀錄。兩版重複的識別碼採用 12 月 2 日版及其查核結果。聯集的資料庫報導日期涵蓋 **$reported_dates**。分析單位是可對應美國交易所上市發行人的公開事件紀錄，涵蓋可驗證的受控子公司及美國交易所上市 ADR。透過交易所名錄、發行人申報、公司公告和有署名的公開報導比對股票代號。主分析納入部分事件或發行人受影響情形尚待證實的報導，並另以原篩選條件進行敏感度檢查。同一股票在同一分析交易日保留一筆。篩選與來源證據保存在[上市比對表](../data/listing_review.csv)與[分析事件清單](../data/raw/events.csv)。 [UMD 資料庫與蒐集方法](https://gotech.umd.edu/cyber-events-database)

$sample_flow

分析交易日涵蓋 **$event_dates**，按年為 $events_by_year。原始匯出與分析事件日依不同欄位統計。未能直接比對名稱的紀錄仍可能透過受控子公司關係找到發行人。

依同一套規則覆核原先 CAR 為正及為負的事件日期。逐筆比對有日期的公開公司公告、政府申報與第三方報導，採可核對的同一事件最早公開來源。內部發現、重大性判定及私下寄送通知日期另行辨識。監管機關公開清冊只列通報日的個案，以該日為公開日期代理。第三方報導先於公司證實時，保留報導當時的證據強度。缺少發布時分的個案在上市比對表保留判定依據，並依交易日曆暫定分析交易日。日期、交易日與修正理由見上市比對表。 [SEC 公布規則](https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/determine-status-my-filing)

Hewlett Packard Enterprise 有一筆 2025 年 2 月的後續通知，對應首次於 2024 年 1 月 24 日申報的事件。該筆首次公開日早於本研究涵蓋期間，查核紀錄保留在資料表，並自 CAR 分析樣本排除。 [HPE 首次申報](https://www.sec.gov/Archives/edgar/data/1645590/000164559024000009/0001645590-24-000009-index.htm)

### 3.2 變項操作化

| 變項 | 定義與用途 |
| --- | --- |
| 公開日與事件交易日 | `announcement_date` 為整理後可核對的公開公告或報導日。休市或已核對為美東盤後公布時，將 `t0` 順延至下一個 SPY 交易日。 |
| 三日累積異常報酬（CAR） | 事件日前一日至後一日的異常報酬總和，數值以百分點表示。 |
| UMD 事件類型 | Exploitive 指未授權存取或取走敏感資訊，Disruptive 指妨礙目標正常運作，Mixed 同時具有兩類特徵。沿用元資料的主要後果分類，勒索軟體可出現在相應組別內。 |
| 公司控制變項 | 對數市值與 P/B。市值用事件交易日前一交易日未調整收盤價乘以事件公開前已知的普通股股數估算。P/B 再除以當時已知的正股東權益。 |
| 同期指定申報 | 核對同公司在三日視窗內是否有含 1.01、2.01、2.02、2.05 或 5.02 項的 8-K 或 8-K/A，作為同期可能有其他消息的指標。 |

美股與 SPY 日報酬來自美元還原收盤價。個股行情主要採 Yahoo Finance，部分已下市股票採 Stock Analysis 或 ChartExchange。財務變項取自事件公開前可取得的 SEC 申報及公司財報，保留股數、權益與公開日期。非美元權益依事件公開日前的官方匯率換算，股東權益為零或負值時 P/B 留空。組別取自 UMD 原始編碼，因此按類型估計的是公開事件樣本的差異。 [UMD 分類手冊](https://gotech.umd.edu/sites/default/files/2026-03/Cyber%20Events%20Database%20Codebook_March%202026.pdf#page=4) · [保存行情](../data/prices.csv)

## 4. 研究方法

### 4.1 估計正常報酬與異常報酬

以 SPY 為市場基準，對每筆事件使用事件日前第 250 至第 31 個交易日的配對日報酬估計市場模型。標準估計窗至少需 120 筆有效配對，完整估計窗有 220 日。Figure 的上市歷史較短，採至少 60 筆配對的個案規則，並在標準估計窗的敏感度分析中排除。日報酬為當日還原收盤價除以上一交易日還原收盤價再減 1。將事件窗內個股的實際報酬減去模型估計的正常報酬，再加總 `[-1,+1]` 三日。 [MacKinlay（1997）](https://www.bu.edu/econ/files/2011/01/MacKinlay-1996-Event-Studies-in-Economics-and-Finance.pdf)

```text
正常報酬 = 估計截距 + 估計市場係數 × SPY 當日報酬
異常報酬 = 個股實際報酬 − 正常報酬
三日 CAR（百分點）= 100 ×（事件日前一日、當日及後一日的異常報酬總和）
```

### 4.2 整體反應與事件類型比較

RQ1 以單樣本 t 檢定比較平均 CAR 與零，列出對應 H1 的左尾 p 值，以及雙尾 p 值與 95% 信賴區間。時間接近的異常報酬可能相關，補充推論將直接或經其他事件連續重疊的三日視窗合為同一群，使用群聚標準誤。敏感度分析分別限制估計窗至少有 120 筆有效配對、沿用原事件篩選條件、將事件日往後移一個交易日、排除絕對 CAR 最大的事件，以及限制在已查核且未找到指定同期申報的事件。 [Kolari 與 Pynnönen（2010）](https://doi.org/10.1093/rfs/hhq072)

RQ2 採 OLS，以三日 CAR 為應變數並以 Exploitive 為參考組。模型一只放入 Disruptive 與 Mixed 的指示變數。模型二加入事件公開前的對數市值與 P/B 作為財務共變數。兩個模型使用同一批財務資料完整的事件及 HC1 穩健標準誤，讓類型係數的調整前後差距可在相同樣本下比較。另使用全樣本呈現 Welch 組間差值、95% 信賴區間、Holm 校正的雙尾 p 值，以及各組平均 CAR 相對零的檢定。RQ2 屬探索性分析，推論採事件相互獨立的近似。

## 5. 實證結果

$descriptives

$average_results

$type_results

$control_results

## 6. 討論與限制

**整體市場反應。** $discussion_average

**事件異質性。** $discussion_types 樣本集中在 Exploitive，另外兩組筆數較少，平均值容易受個別事件影響。同期申報分組也受事件組成與個案差異影響。

**公開時點與同期公司消息。** 有些公開報導缺乏精確發布時間，資料也可能漏掉先前曝光或只向部分對象發布的資訊。以 ServiceTitan（TTAN）為例，較早的技術報導已具名指出其軟體套件受影響。本研究據此將事件日從 9 月 8 日的財報日更正為 8 月 4 日。指定 8-K 項目只能覆蓋部分公司消息，6-K、其他申報及新聞稿也可能與股價反應重疊。 [8 月 4 日公開報導](https://semgrep.dev/blog/2026/its-not-npm-ver-yet-npm-worm-chaindrop-hits-400-packages-including-jaredwray-servicetitan-ornikar-qlik-and-nebulajs/) · [ServiceTitan 9 月 8 日財報申報](https://www.sec.gov/Archives/edgar/data/1638826/000163882626000093/ttan-20260908.htm)

**樣本代表性與財務缺漏。** 事件必須進入公開來源，並可核對美股發行人、時間與價格才會納入，因此結果適用於本研究的可比對樣本。$financial_missing 筆有類型的事件缺少至少一項財務變項，完整資料迴歸的推論範圍限於該子樣本。視窗重疊群聚也僅用於整體平均反應。若同一公司重複出現，或同一事件波及多家公司，分組比較的實際不確定性可能更大。

## 7. 結論

$summary

## 參考文獻

- Campbell, K., Gordon, L. A., Loeb, M. P., & Zhou, L. (2003). The economic cost of publicly announced information security breaches: Empirical evidence from the stock market. *Journal of Computer Security, 11*(3), 431–448. [DOI](https://doi.org/10.3233/JCS-2003-11308)
- Fama, E. F. (1970). Efficient capital markets: A review of theory and empirical work. *The Journal of Finance, 25*(2), 383–417. [DOI](https://doi.org/10.1111/j.1540-6261.1970.tb00518.x)
- Foerderer, J., & Schuetz, S. W. (2022). Data breach announcements and stock market reactions: A matter of timing? *Management Science, 68*(10), 7298–7322. [DOI](https://doi.org/10.1287/mnsc.2021.4264)
- Gordon, L. A., Loeb, M. P., Zhou, L., & Wilford, A. L. (2024). Empirical evidence on disclosing cyber breaches in an 8-K report: Initial exploratory evidence. *Journal of Accounting and Public Policy, 46*, 107226. [DOI](https://doi.org/10.1016/j.jaccpubpol.2024.107226)
- Huygen, L., & Beulen, E. (2025). Cyber shocks: The financial impact of cyber events. *Social Sciences & Humanities Open, 12*, 101770. [DOI](https://doi.org/10.1016/j.ssaho.2025.101770)
- Kamiya, S., Kang, J.-K., Kim, J., Milidonis, A., & Stulz, R. M. (2021). Risk management, firm reputation, and the impact of successful cyberattacks on target firms. *Journal of Financial Economics, 139*(3), 719–749. [DOI](https://doi.org/10.1016/j.jfineco.2019.05.019)
- Kolari, J. W., & Pynnönen, S. (2010). Event study testing with cross-sectional correlation of abnormal returns. *The Review of Financial Studies, 23*(11), 3996–4025. [DOI](https://doi.org/10.1093/rfs/hhq072)
- MacKinlay, A. C. (1997). Event studies in economics and finance. *Journal of Economic Literature, 35*(1), 13–39. [全文](https://www.bu.edu/econ/files/2011/01/MacKinlay-1996-Event-Studies-in-Economics-and-Finance.pdf)
- U.S. Securities and Exchange Commission. (2023). *Cybersecurity risk management, strategy, governance, and incident disclosure by public companies*. [規則公告](https://www.sec.gov/newsroom/press-releases/2023-139)
- University of Maryland, Center for Governance of Technology and Systems. (2026). *Cyber Events Database codebook*. [分類手冊](https://gotech.umd.edu/sites/default/files/2026-03/Cyber%20Events%20Database%20Codebook_March%202026.pdf)
