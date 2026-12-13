# 比對器召回率（main 已納入事件；不使用 main 的別名）

- 代號清單：現行 Nasdaq／NYSE／NYSE American 非 ETF 證券，正規化名稱 5791 個。
- 子公司／品牌別名：Wikidata 42908 個名稱。

## 只用上市名稱

- main 已納入 192 筆；代號不在現行清單 9 筆（已下市、改名或 OTC）。
- 可評估 183 筆：命中 148，未命中 35，召回率 0.81。
- 命中依據：exact 127、alias_exact 0、prefix 11、org 9、alias_org 0、desc 1
- 每筆平均候選數 1.0。

## 上市名稱 + Wikidata 別名

- main 已納入 192 筆；代號不在現行清單 9 筆（已下市、改名或 OTC）。
- 可評估 183 筆：命中 161，未命中 22，召回率 0.88。
- 命中依據：exact 127、alias_exact 14、prefix 11、org 8、alias_org 0、desc 1
- 每筆平均候選數 1.2。

## 未命中（上市名稱 + Wikidata 別名；代號、UMD 組織名稱）

- UPBD：Acima
- META：Meta
- IBM：Confluent
- ROP：Frontline Education
- UNH：LHC Group
- UBER：Uber Freight
- AMZN：One Medical Seniors via an undisclosed third-party file stor
- SLF：DentaQuest, LLC
- TDG：Extant Aerospace
- TTWO：Rockstar Games
- SONY：Crunchyroll
- RELX：LexisNexis Legal & Professional
- BLDR：Alpine Lumber
- HPQ：Poly
- THC：Conifer Value-Based Care, LLC
- CHE：Vitas Hospice
- HSIC：TriMed
- GOOGL：Google corporate Salesforce instance
- ALK：Hawaiian Airlines
- UNH：Episource
- ERIE：Erie Insurance
- MSFT：Blizzard Entertainment
