# FactorRoute 周报 · 2026-11-30 计划持仓周

信号日和行情截止日均为 2026-11-27（美股收盘），计划执行日为 2026-11-30，整理日期为 2026-12-02。本次为按冻结规则补录的周度目标，不代表 11 月 30 日已实际调仓；实际成交和账户净值另行记录。

## 策略与本周名单

沿用 Alpha 55：55% Alpha、20% 原动量 RSTR、15% 低残差波动、5% 低市场 Beta、5% 同行业 21 日相对动量。指标按合格公司截面 MAD 缩尾后标准化。合格且全池排名不低于第 15 名的老仓在行业名额内优先保留，再按评分补足 10 家；同一行业最多 3 家，各占 10%。本周不重新搜索权重。

[完整 CSV](selected.csv)保留原列顺序及 `status`，按全池评分排名升序排列：

| 排名 | 代码 | 公司 | 目标权重 | 相对上周 |
|---|---|---|---|---|
| 1 | CRL | Charles River Laboratories | 10% | 保留 |
| 2 | OKTA | Okta | 10% | 保留 |
| 3 | MRNA | Moderna | 10% | 保留 |
| 7 | TGT | Target Corporation | 10% | 保留 |
| 8 | SWK | Stanley Black & Decker | 10% | 保留 |
| 9 | BBY | Best Buy | 10% | 保留 |
| 11 | CDW | CDW Corporation | 10% | 新进 |
| 13 | AIZ | Assurant | 10% | 新进 |
| 14 | ROP | Roper Technologies | 10% | 新进 |
| 15 | RVTY | Revvity | 10% | 保留 |

与[上周目标](../2026-11-23/selected.csv)相比，保留 7 家，新进 CDW、AIZ、ROP，移出 AMD、CRWD、HAS。换股数只比较目标名单，不代表实际成交。医疗、信息技术各占 30%，可选消费、必需消费、金融、工业各占 10%，合计 100%。

## 行情与股票池核验

从 Yahoo Finance（yfinance 1.7.0）下载 2025-07-01 至 2026-11-27 的日线，下载结束参数为不包含当天的 2026-11-28；因子使用调整收盘价，20 日成交额使用原收盘价乘成交量。核对完整 XNYS 交易日序列，未向前填充缺失报价。NYSE [交易日历](https://www.nyse.com/trade/hours-calendars)确认 11 月 26 日休市、27 日提前收盘，27 日仍作为有效信号日。

本周[冻结股票池](research/alpha55/universe.csv)来自本地 11 月 6 日成员池，共 503 个证券、500 家公司。已包含 [11 月 4 日生效的 OKTA 替换 KVUE](https://press.spglobal.com/2026-10-30-Okta-Set-to-Join-S-P-500-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600)。核对 S&P [公告索引](https://press.spglobal.com/index.php?category=784&keywords=2026&l=100&s=2429)及 [11 月 23 日公告](https://press.spglobal.com/2026-11-23-SharkNinja-Set-to-Join-S-P-500-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600)：SN 替换 AES 于 12 月 2 日开盘前生效，晚于本周信号和计划执行日，因此本周不提前应用。

资格要求为连续 274 个交易日有效正价格、20 日平均成交额至少 1,000 万美元、信号日成交量大于零。500/503 个证券通过门槛；FDXF、HONA、VYLR 因报价历史不足被排除。按当周成交额优先、代码次序打破并列，以 CIK 去重后有 497 家合格公司参与评分。已核对目标公司唯一、行业上限、权重和 `status`。

本次核验覆盖行情、成员生效日期和组合规则，没有逐公司审查财报事件或成交可行性。本周未新增收益回测或实盘业绩结论。

## 复现与验证

[配置](research/alpha55/config.json)是独立 Alpha 55 入口配置，不传给主周度 `scripts/run_weekly.py`。[数据清单](research/alpha55/manifest.json)记录行情及配置、股票池、前周名单和代码的 SHA-256。完整报价、资格池和全池排名保留在本地 `outputs/weekly/2026-11-30/alpha55/`。

```sh
# 已有本次本地快照：严格离线复算
rtk proxy .venv-weekly/bin/python scripts/select_alpha55_week.py --config experiments/weekly/2026-11-30/research/alpha55/config.json --offline

# 没有本地数据：指定新目录下载并复算
rtk proxy .venv-weekly/bin/python scripts/select_alpha55_week.py --config experiments/weekly/2026-11-30/research/alpha55/config.json --out outputs/weekly/2026-11-30/reproduce-alpha55
```

同目录存在 `quotes.csv` 时复用报价；`--offline` 禁止补价联网。缺少交易日、信号日、基准历史或覆盖率不足会终止。入口只输出本地产物，不覆盖归档名单，不提交或推送 Git。供应商后续修订历史数据可能影响重新下载的评分。

验证包括：用 11 月 20 日冻结行情复算并逐项对照上周名单；用本周快照离线复算核对本周 CSV；原有 `scripts/verify_weekly.py` 的 13 项检查通过。
