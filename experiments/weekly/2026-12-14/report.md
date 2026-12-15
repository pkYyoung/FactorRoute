# Alpha 55 周报 · 2026-12-14 持仓周

信号和行情截至 2026-12-11 美股收盘，计划调仓日为 2026-12-14，名单于 2026-12-15 补录。下表为策略目标，实际成交另行记录。

与[上周目标](../2026-12-07/selected.csv)相比，保留 6 家，新进 BIIB、HAS、CBOE、ABNB，移出 BBY、CPAY、RVTY、TGT。

| 全池排名 | 代码 | 公司 | 目标权重 | 相对上周 |
|---:|---|---|---:|---|
| 1 | SN | SharkNinja, Inc. | 10% | 保留 |
| 2 | BIIB | Biogen | 10% | 新进 |
| 3 | OKTA | Okta | 10% | 保留 |
| 4 | PANW | Palo Alto Networks | 10% | 保留 |
| 5 | CRL | Charles River Laboratories | 10% | 保留 |
| 6 | MRNA | Moderna | 10% | 保留 |
| 9 | HAS | Hasbro | 10% | 新进 |
| 11 | CRWD | CrowdStrike | 10% | 保留 |
| 12 | CBOE | Cboe Global Markets | 10% | 新进 |
| 15 | ABNB | Airbnb | 10% | 新进 |

[完整名单](selected.csv)含行业和原始评分。按冻结的 Alpha 55 权重打分，前 15 名内的老仓优先保留，再按排名补齐 10 家。同一行业最多 3 家。

## 数据和复现

沿用 12 月 7 日归档的股票池。标普季度调整于 12 月 21 日开盘前生效，晚于本次信号日。[标普公告](https://press.spglobal.com/2026-12-04-Cheniere-Energy-and-Roivant-Sciences-Set-to-Join-S-P-500-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600)

按 XNYS 交易日核对 Yahoo Finance 日线，对最近 274 个交易日的调整收盘价、20 日平均成交额及信号日成交量执行筛选。500 / 503 个证券通过资格门槛，按 CIK 去重后有 497 家公司参与排名。[行情及输入文件哈希](research/alpha55/manifest.json)

在仓库根目录执行以下命令，有本地行情快照时可追加 `--offline` 离线复算。

```sh
rtk proxy .venv-weekly/bin/python scripts/select_alpha55_week.py --config experiments/weekly/2026-12-14/research/alpha55/config.json
```
