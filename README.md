# 题目A｜企业数据资产目录与质量巡检助手

> 《人工智能工具应用实践》期末大作业 · 23级大数据（数据管理方向）班
> 学号：202364080　姓名：朱美霖　独立完成

一个可**离线运行**的数据质量巡检工具：读取三张脱敏业务表，按随机种子 20261015 抽取 40 行做人工基准，设计 10 条覆盖六维度的质量规则，机器巡检与人工台账逐条对账，建立 0—100 质量分模型并做权重敏感性分析，最后响应变更单输出 v1/v2 差异，并生成可检索的数据资产目录 HTML。

## 目录结构

```
.
├── src/
│   ├── engine.py         # 巡检引擎：产出全部统计数字到 output/result.json
│   ├── make_charts.py    # 按13条规范生成4张图
│   └── make_catalog.py   # 生成单文件离线数据资产目录 HTML
├── data/                 # 只读原始数据（6个CSV，已脱敏）
│   ├── products.csv  customers.csv  orders.csv
│   └── refunds.csv  customers_v2.csv  channel_map.csv
└── output/               # 运行结果（脚本生成）
    ├── result.json       数据字典/图表/报告引用的唯一数字来源
    ├── 图1~图4.png        质量维度得分、按表对比、命中数、敏感性
    └── 数据资产目录.html 双击即可离线打开
```

## 运行环境

- Python 3.10+
- 依赖：`pip install -r requirements.txt`（pandas、numpy、matplotlib）

## 一键运行

在项目根目录执行：

```bash
python src/engine.py        # 1. 巡检计算 → output/result.json
python src/make_charts.py   # 2. 生成图表 → output/*.png
python src/make_catalog.py  # 3. 生成资产目录 → output/数据资产目录.html
```

然后双击 `output/数据资产目录.html` 查看资产目录（按主题域/表/字段检索，含血缘与 v2 变更）。

## 可复现性

所有数字由 `src/engine.py` 单一脚本产出到 `output/result.json`，图表与目录均读取该文件，保证"手算、工具、报告"三方数字一致。脚本使用相对路径，仓库克隆到任意位置均可运行。

## 关键结论（v1）

- 订单表行级主键为 `order_id+line_no`，25,997 行仅 18,000 个唯一订单号
- 客户外键孤儿 277 行、商品外键孤儿 515 行
- `cost_amount` 空值 1,327 行（5.1%），推翻"成本不会空"的说法
- 渠道实际 7 种写法（非沟通记录所称 3 种），金额勾稽不一致 395 行
- v1 质量总分 60.73；40 行台账检出率 90%、误报 0 条

## 数据合规

本仓库数据均为模拟脱敏数据，仅用于课程教学，不含真实个人信息，不构成真实经营结论或投资建议。不得将数据用于课程以外的商业用途或公开发布。
