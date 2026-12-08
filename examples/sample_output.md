# 示例输出（脚本真实运行结果）

```
$ python scripts/apply_config.py --config config/industry_lead_config.yaml --city 宁波
== 城市: 宁波 == 应用域网格(4)
[化工装备] 城市=宁波 关键词: 化工装备 成套设备 生产线 供应商 集成 宁波
[食品包装机械] 城市=宁波 关键词: 食品包装机械 成套设备 生产线 供应商 集成 宁波
[新能源电池材料] 城市=宁波 关键词: 新能源电池材料 成套设备 生产线 供应商 集成 宁波
[半导体设备] 城市=宁波 关键词: 半导体设备 成套设备 生产线 供应商 集成 宁波

== 交付字段(11 列)==
1 company | 企业名称
2 city | 所在城市
3 domain | 应用域
4 grade | 级别
5 product | 对口产品
6 evidence | 需求证据
7 contact | 联系人
8 role | 联系人角色
9 phone | 电话
10 source | 具体出处
11 status | 核验状态

== 必跑渠道(9)==
- 环评与环保验收公示
- 上市公司公开信息
- 招投标与中标公告
- 协会会员与展会名录
- 官网部门分机表
- 招聘与人力渠道
- 专利与发明人
- 行业平台企业联系人
- 政府主管部门窗口

== 自检 ==
PASS 必填块齐全: product
PASS 必填块齐全: domains
PASS 必填块齐全: cities
PASS 必填块齐全: channels
PASS 必填块齐全: mandatory
PASS 必填块齐全: exclusions
PASS 必填块齐全: fields
PASS 必跑渠道均在渠道池内（9/14）
PASS 应用域网格无空白（4 个应用域）
PASS 应用域与产品品类词自洽
PASS 交付字段齐全（11 列）
PASS 排除规则均带可判定条件（4 条）
PASS 城市网格 3 个（分层控制深度）
SUMMARY | domains=4 cities=3 channels=14 fields=11 problems=0
```

退出码: 0
