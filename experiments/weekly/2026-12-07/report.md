# FactorRoute 周报 · 2026-12-07 计划持仓周

信号日和行情截止日均为 2026-12-04（美股收盘），计划执行日为 2026-12-07，整理日期为 2026-12-08。本次为按冻结规则补录的周度目标，不代表 12 月 7 日已实际调仓；实际成交和账户净值另行记录。

## 策略与本周名单

沿用 Alpha 55：55% Alpha、20% 原动量 RSTR、15% 低残差波动、5% 低市场 Beta、5% 同行业 21 日相对动量。指标按合格公司截面 MAD 缩尾后标准化。合格且全池排名不低于第 15 名的老仓在行业名额内优先保留，再按评分补足 10 家；同一行业最多 3 家，各占 10%。本周不重新搜索权重。

[完整 CSV](selected.csv)保留原列顺序及 `status`，按全池评分排名升序排列：

| 排名 | 代码 | 公司 | 目标权重 | 相对上周 |
|---|---|---|---|---|
| 1 | SN | SharkNinja, Inc. | 10% | 新进 |
| 2 | CRL | Charles River Laboratories | 10% | 保留 |
| 4 | OKTA | Okta | 10% | 保留 |
| 5 | CRWD | CrowdStrike | 10% | 新进 |
| 6 | MRNA | Moderna | 10% | 保留 |
| 7 | PANW | Palo Alto Networks | 10% | 新进 |
| 10 | TGT | Target Corporation | 10% | 保留 |
| 11 | BBY | Best Buy | 10% | 保留 |
| 13 | RVTY | Revvity | 10% | 保留 |
| 15 | CPAY | Corpay | 10% | 新进 |

与[上周目标](../2026-11-30/selected.csv)相比，保留 6 家，新进 SN、CRWD、PANW、CPAY，移出 AIZ、CDW、ROP、SWK。退出股票本周全池排名分别为 38、18、26、23，均已跌出前 15 名缓冲区。换股数只比较目标名单，不代表实际成交。

医疗、信息技术各占 30%，可选消费占 20%，必需消费、金融各占 10%，合计 100%。全池评分第 3 名等个股可能因行业名额和老仓优先规则不进入组合，最终名单并非简单取评分前十。

## 行情与股票池核验

从 Yahoo Finance（yfinance 1.7.0）下载 2025-07-01 至 2026-12-04 的日线，下载结束参数为不包含当天的 2026-12-05；因子使用调整收盘价，20 日成交额使用原收盘价乘成交量。核对完整 XNYS 交易日序列，12 月 4 日为该周最后交易日，未向前填充缺失报价，未使用 12 月 7 日行情。

本周[冻结股票池](research/alpha55/universe.csv)沿用上周归档的 503 个证券、500 家公司，并按 S&P 官方生效日期应用以下变更：

- [11 月 23 日公告](https://press.spglobal.com/2026-11-23-SharkNinja-Set-to-Join-S-P-500-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600)：SN 替换 AES，12 月 2 日开盘前生效，纳入本周股票池。
- [12 月 1 日公告](https://press.spglobal.com/2026-12-01-Rocket-Companies-Set-to-Join-S-P-500)：RKT 替换 TECH，12 月 4 日开盘前生效，纳入本周股票池。
- [12 月 4 日季度调整公告](https://press.spglobal.com/2026-12-04-Cheniere-Energy-and-Roivant-Sciences-Set-to-Join-S-P-500-Others-to-Join-S-P-MidCap-400-and-S-P-SmallCap-600)：12 月 21 日开盘前生效，本周不提前应用。核对范围为 S&P [2026 年公告索引](https://press.spglobal.com/index.php?category=784&keywords=2026&l=100&s=2429)。

新增公司 CIK 为 SN 的 0001957132、RKT 的 0001805284，用于公司去重；行业分别为可选消费、金融，采用上述 S&P 公告分类。

资格要求为连续 274 个交易日有效正价格、20 日平均成交额至少 1,000 万美元、信号日成交量大于零。500/503 个证券通过门槛；FDXF、HONA、VYLR 因报价历史不足被排除。按当周成交额优先、代码次序打破并列，以 CIK 去重后有 497 家合格公司参与评分。已核对目标公司唯一、行业上限、权重和 `status`。

本次核验覆盖行情、成员生效日期和组合规则，没有逐公司审查财报事件或成交可行性。本周未新增收益回测或实盘业绩结论。

## 复现与验证

[配置](research/alpha55/config.json)是独立 Alpha 55 入口配置，不传给主周度 `scripts/run_weekly.py`。[数据清单](research/alpha55/manifest.json)记录行情及配置、股票池、前周名单和代码的 SHA-256。完整报价、资格池和全池排名保留在本地 `outputs/weekly/2026-12-07/alpha55-verified/`。

```sh
# 已有本次本地快照：严格离线复算
rtk proxy .venv-weekly/bin/python scripts/select_alpha55_week.py --config experiments/weekly/2026-12-07/research/alpha55/config.json --offline

# 没有本地数据：指定新目录下载并复算
rtk proxy .venv-weekly/bin/python scripts/select_alpha55_week.py --config experiments/weekly/2026-12-07/research/alpha55/config.json --out outputs/weekly/2026-12-07/reproduce-alpha55
```

同目录存在 `quotes.csv` 时复用报价；`--offline` 禁止补价联网。缺少交易日、信号日、基准历史或覆盖率不足会终止。入口只输出本地产物，不覆盖归档名单，不提交或推送 Git。供应商后续修订历史数据可能影响重新下载的评分。

验证包括：用本周快照严格离线复算并逐字节核对归档 CSV；核对清单内全部输入文件哈希、503 个证券及 500 家公司的冻结股票池、公司去重、行业上限、等权和换仓状态；原有 `scripts/verify_weekly.py` 的 13 项检查通过。
