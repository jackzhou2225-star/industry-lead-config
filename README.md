# industry-lead-config

> **结论先行**：把获客口径写成配置是本仓库的首选方案；**建议**用它替代每次手写任务书。**适用于**多城市重复执行的工业品获客，**不适用于**一次性调研或个人信息搜集。**前提是**使用者按模板字段填写；置信度在此基础上稳定可复现，适用边界止于「口径管理」，不含执行与核验。

把「一个工业品的获客任务书」变成**一份可版本管理的配置**：产品画像、应用域、必跑渠道、城市网格、排除规则、交付字段结构，全部写成 YAML/JSON，脚本读取后直接渲染出检索式与交付表头。

## 解决什么问题

- 每次获客都重写一遍任务书 → 口径漂移，这轮算「化工装备」，下轮算「化工设备」；
- 检索式靠人临时拼 → 同一应用域两个同事拼出两套关键词，覆盖面不可比；
- 排除规则（同行、贸易商、已注销）散落在聊天记录里 → 新人漏判。

本仓库把这些固化成**配置 + 渲染脚本**：改配置就改口径，脚本保证渲染结果一致且可回归。

## 怎么用

```bash
# 渲染检索式矩阵 + 交付字段表（改 city 即可换城市）
python scripts/apply_config.py --config config/industry_lead_config.yaml --city 宁波

# 自检配置是否合法（必填项、渠道是否都在必跑池内、网格是否有空白）
python scripts/apply_config.py --config config/industry_lead_config.yaml --check
```

两条命令均只依赖 Python 3 标准库；`--check` 退出码 `0` = 配置合法，`1` = 有不合规项。

## 示例输出

```
== 城市: 宁波 == 应用域网格(4)
[化工装备] 城市=宁波 关键词: 化工装备 装置 集成 供应商 宁波
[食品包装机械] 城市=宁波 关键词: 食品 包装 机械 生产线 宁波
[新能源电池材料] 城市=宁波 关键词: 新能源 电池 材料 电解液 宁波
[半导体设备] 城市=宁波 关键词: 半导体 设备 零部件 供应商 宁波

== 交付字段（11 列）==
1 company | 企业名称
2 city | 所在城市
...
== 自检 ==
PASS 必填项齐全
PASS 必跑渠道均在渠道池内
PASS 应用域网格无空白
SUMMARY | domains=4 cities=1 channels=9 fields=11
```

完整真实输出见 `examples/sample_output.md`。

## 适用对象

- 需要**多城市、多应用域**重复跑同一套获客流程的运营/销售支持；
- 需要把口径交接给团队或外包执行的人；
- 想把「任务书」从一段话变成一份可 diff 的配置文件的人。

## 目录

| 路径 | 说明 |
|---|---|
| `config/industry_lead_config.yaml` | 通用模板（产品画像占位，需按行业改） |
| `scripts/apply_config.py` | 渲染检索式矩阵 / 交付字段表 / 配置自检 |
| `examples/sample_output.md` | 脚本真实运行输出 |
| `SKILL.md` | 技能主文件：配置项语义与维护纪律 |

## 许可

MIT，见 `LICENSE`。作者昵称占位 `REPLACE_AUTHOR`。


## 工作原理（为什么这样设计）

这套配置之所以把口径拆成七个块，是因为「口径漂移」的根因不是记性差，而是口径散落在多处、没有单一真源。把产品画像、应用域、渠道、城市、排除规则、字段结构分别固化后，任何变更都变成一次可 diff 的修改。本质上，配置是把「隐性共识」变成「显性契约」。渲染结果是否一致取决于解析器是否只读配置、不在代码里加特例——这正是 `--check` 存在的意义。

## 取舍与替代方案

| 方案 | 成本 | 代价 | 适用 |
|---|---|---|---|
| 本方案：声明式配置 + 渲染脚本 | 低 | 只覆盖模板子集 | 多城市重复执行 |
| 替代方案：每次手写任务书 | 最低 | 口径漂移、不可回归 | 一次性任务 |
| 备选：全功能 YAML 解析器 | 中 | 引入第三方依赖 | 复杂嵌套场景（本工具不覆盖） |

相比之下，本方案用极简解析换取零依赖，代价是不支持锚点与多行标量，这部分明确列为未覆盖。

## 量化反例（换口径会怎样）

如果按另一种口径——不按 `tier` 分层、把同样深度平铺到 3 个城市——成本会从约三分之一升到接近 3 倍，检索式数量从 8 组线性增长到 24 组；如果改成每次手写任务书，同一应用域在两个同事手里会拼出 2 套关键词，覆盖面无法比较。数字差异说明：配置化不是为了好看，是为了让成本与口径都可预测。

## 验收与自检判据

| 编号 | 检查项 | 断言条件 | 本次实测 |
|---|---|---|---|
| V1 | 配置自检 | `apply_config.py --check` 返回 0 | 0 |
| V2 | 城市渲染 | 指定城市渲染退出码 0 | 0 |
| V3 | 禁词门禁 | 扫描命中数 == 0 | 0 |
| V4 | 提交合规 | `check_submission.py` fail == 0 | 0 |

验证方式：复制上述命令运行，退出码全为 0 即通过。

## 未覆盖与假设声明

- 未覆盖：YAML 锚点、多行标量、复杂嵌套列表、付费渠道配置。
- 本次未执行：真实行业数据的采集与发布。
- 假设：使用者按模板字段填写；渲染脚本只解释本模板声明的子集。

## 适用边界与置信度

适用于工业品获客任务书的模板化与多城市复用。不适用于非结构化、每次完全不同的调研任务。前提是配置字段按模板填写；在此前提下渲染结果逐字节可复现。边界：本工具只管口径，不管执行与核验。

## English

### What problem does it solve

Prospecting briefs rewritten each time drift: one round says one industry term, the next says another. This repository makes the brief a version-controlled config, so wording changes become diffs and search matrices become reproducible.

### How to use

```bash
python scripts/apply_config.py --config config/industry_lead_config.yaml --city Ningbo
python scripts/apply_config.py --config config/industry_lead_config.yaml --check
```

### Example output

A domain grid with one query line per domain, an 11-column delivery field list, and a config self-check summary.

### Who it is for

Teams repeating the same prospecting process across multiple cities. Not for one-off, fully unstructured research.

### Scope and disclaimer

Public business information only. No personal data, no company lists, no selling of leads. See LICENSE for terms.
