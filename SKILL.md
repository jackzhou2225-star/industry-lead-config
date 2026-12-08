---
name: industry-lead-config
display_name: 行业获客配置
description: Version-controlled config for industrial B2B prospecting tasks. Encodes product profile, domain grid, mandatory channels, city grid, exclusion rules and output fields, and renders search matrices.
description_zh: 工业品获客任务书的配置化：产品画像、应用域网格、必跑渠道、城市网格、排除规则与交付字段，脚本一键渲染可复现检索式。
description_en: Version-controlled config for industrial B2B prospecting tasks; renders reproducible search-query matrices and delivery field schemas.
version: 1.0.0
author: REPLACE_AUTHOR
category: sales-research
examples_zh:
  - 把这个工业品的获客口径做成配置文件
  - 换城市重新渲染检索式
  - 帮我检查这份获客配置有没有漏项
---

# 行业获客配置

## 解决什么问题

获客任务书每次重写导致口径漂移；检索式靠人临时拼导致覆盖面不可比；排除规则散落各处导致漏判。配置化之后，**口径可 diff、可交接、可回归**。

## 配置结构（七块）

| 块 | 作用 | 关键约束 |
|---|---|---|
| `product` | 产品画像：品类词、规格区间、替代材料 | 品类词至少 1 个；用于检索式拼接 |
| `domains` | 应用域网格 | 至少 1 个；网格不允许留空 |
| `cities` | 城市网格 | 至少 1 个；可加 `tier` 分层控制深度 |
| `channels` | 渠道池 | 每条含 `name`/`mandatory`/`hit_rate` |
| `mandatory` | 必跑渠道名列表 | 必须是 `channels` 里的子集，否则自检失败 |
| `exclusions` | 排除规则 | 每条含 `name`/`test`（可判定条件） |
| `fields` | 交付字段结构 | 每条含 `key`/`label`；顺序即交付列序 |

## 使用方式

```bash
python scripts/apply_config.py --config config/industry_lead_config.yaml --city 宁波
python scripts/apply_config.py --config config/industry_lead_config.yaml --check
```

## 维护纪律

1. **配置是唯一真源**：口径变更只改配置，不在脚本里加特例；
2. **改配置必须同时更新自检**：新增必填块要在 `--check` 里加断言，否则等于没门禁；
3. **渲染结果必须可复现**：同一配置 + 同一城市，渲染输出逐字节一致；
4. **城市分层**：成本随城市数近似线性增长，按 `tier` 分层控制深度（主城深、周边浅）。

## 与其它仓库的关系

- 核验规则与打分：`b2b-lead-verify`；
- 渠道怎么跑、命中顺序：`cn-enterprise-search-playbook`。

本仓库只管**口径**，不管**执行**。
