# T3.1 行情抓法驗證

用 `fetch_prices.py` 的抓法（Yahoo chart v8 adjclose，2020-04-01–2026-01-01）重算 main 前 8 筆（依 source_slug 排序、排除 main 非 Yahoo 來源的代號）已納入事件的 CAR[-1,+1]，與 main `data/prices.csv` 算出的結果比較；容許差 0.01 個百分點。

| slug | 代號 | t0 | main 估計天數 | main CAR | 本抓法估計天數 | 本抓法 CAR | 差 |
|---|---|---|---|---|---|---|---|
| 314f4ae46czgma7j | CNDT | 2025-01-22 | 220 | -3.1301 | 220 | -3.1301 | -0.0000 |
| 45ee2651230d2809 | IBM | 2025-10-02 | 220 | 1.7901 | 220 | 1.7901 | -0.0000 |
| 4d7a9b2c6f3e018d | NB | 2025-02-20 | 220 | -3.7769 | 220 | -3.7769 | -0.0000 |
| 4dd2dafc30be53b1 | DKNG | 2025-10-02 | 220 | -6.0400 | 220 | -6.0400 | -0.0000 |
| 54b6c7a1ed820f39 | LOVE | 2025-09-04 | 220 | 10.4807 | 220 | 10.4807 | +0.0000 |
| 5gd2a7b3c6e8g1h4 | FLUT | 2025-07-09 | 220 | 1.2590 | 220 | 1.2590 | -0.0000 |
| 8c1e7d4b2f9a6c03 | ALK | 2025-06-26 | 220 | -2.6250 | 220 | -2.6250 | +0.0000 |
| 8c4d2e7a1b3f9d06 | FFIV | 2025-10-15 | 220 | -13.5611 | 220 | -13.5611 | +0.0000 |

通過 8/8。

## 抓取失敗

- ACOR：HTTPError: HTTP Error 400: Bad Request
- ARC：HTTPError: HTTP Error 404: Not Found
- ATVI：HTTPError: HTTP Error 404: Not Found
- BBBY：HTTPError: HTTP Error 400: Bad Request
- BTM：HTTPError: HTTP Error 400: Bad Request
- COOP：HTTPError: HTTP Error 404: Not Found
- HBI：ValueError: HBI: currency None
- INFA：HTTPError: HTTP Error 404: Not Found
- KLG：HTTPError: HTTP Error 404: Not Found
- LEG：HTTPError: HTTP Error 400: Bad Request
- NXGN：HTTPError: HTTP Error 404: Not Found
- OPOF：HTTPError: HTTP Error 404: Not Found
- ROKU：HTTPError: HTTP Error 400: Bad Request
- RRD：HTTPError: HTTP Error 404: Not Found
- TWTR：HTTPError: HTTP Error 404: Not Found
- VRE：HTTPError: HTTP Error 404: Not Found
- ZEN：HTTPError: HTTP Error 404: Not Found
