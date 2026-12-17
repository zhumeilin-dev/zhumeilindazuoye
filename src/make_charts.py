# -*- coding: utf-8 -*-
# 学号：202364080  姓名：朱美霖  |  《人工智能工具应用实践》期末大作业·题目A
"""按13条绘图规范生成图表; 数据来自 result.json (SSOT)"""
import json, os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'output')
os.makedirs(OUT, exist_ok=True)
CHARTS = OUT
DATA = json.load(open(os.path.join(OUT, 'result.json'), encoding='utf-8'))

# 配置中文字体与负号
FONT_CANDIDATES = [
    r'C:\Windows\Fonts\SourceHanSansCN-Normal.ttf',
    r'C:\Windows\Fonts\msyh.ttc',
    '/System/Library/Fonts/PingFang.ttc',
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
]
for fp in FONT_CANDIDATES:
    if os.path.exists(fp):
        fm.fontManager.addfont(fp)
        plt.rcParams['font.family'] = fm.FontProperties(fname=fp).get_name()
        break
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 150
plt.rcParams['font.size'] = 11

DIMS = ['完整性','唯一性','有效性','一致性','参照完整性','及时性']
w = DATA['weights']
score = DATA['dim_score']
hit = DATA['dim_hit']

# 图1 按质量维度的得分对比
fig, ax = plt.subplots(figsize=(12, 6.5))
vals = [score[d] for d in DIMS]
colors = ['#C0392B' if v<60 else '#E67E22' if v<70 else '#27AE60' for v in vals]
bars = ax.bar(DIMS, vals, color=colors, edgecolor='#2C3E50', linewidth=0.8, width=0.62)
for b, v in zip(bars, vals):
    ax.text(b.get_x()+b.get_width()/2, v+1.2, f'{v:.1f}', ha='center', va='bottom', fontsize=11, fontweight='bold')
ax.axhline(60, color='#7F8C8D', ls='--', lw=1.2, label='参考线 60分')
ax.set_ylim(0, 100)
ax.set_ylabel('质量得分（0—100分）')
ax.set_xlabel('质量维度')
ax.set_title('图1 按质量维度的得分对比（基准日2026-12-01，全表25,997行）', fontsize=13, fontweight='bold', pad=12)
ax.legend(loc='upper right')
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS, '图1_按质量维度的得分对比.png'), bbox_inches='tight')
plt.close()

# 图2 按表的记录数与问题数对比
fig, ax = plt.subplots(figsize=(12, 6.5))
tables = ['products','customers','orders']
recs = [DATA['rows'][t] for t in tables]
# 各表问题数: 依据命中规则归属
prod_issues = 0  # 商品表主键唯一、无缺失，本轮六类规则主要命中orders; 商品表单独维度另计
cust_issues = DATA['missing_customers']['phone'] + DATA['missing_customers']['email'] + DATA['missing_customers']['city']
ord_issues = sum(hit.values())
issues = [prod_issues, cust_issues, ord_issues]
x = range(len(tables))
b1 = ax.bar([i-0.18 for i in x], recs, width=0.36, color='#2980B9', edgecolor='#1A5276', label='记录数（行）')
b2 = ax.bar([i+0.18 for i in x], issues, width=0.36, color='#C0392B', edgecolor='#78281F', label='命中问题数（条）')
ax.set_yscale('log')
for b, v in zip(b1, recs): ax.text(b.get_x()+b.get_width()/2, v*1.15, f'{v:,}', ha='center', fontsize=10)
for b, v in zip(b2, issues):
    if v>0: ax.text(b.get_x()+b.get_width()/2, v*1.15, f'{v:,}', ha='center', fontsize=10)
ax.set_xticks(list(x)); ax.set_xticklabels(tables)
ax.set_ylabel('数量（对数刻度，行/条）')
ax.set_xlabel('数据表')
ax.set_title('图2 按表的记录数与问题数对比（问题数为本轮规则命中口径）', fontsize=13, fontweight='bold', pad=12)
ax.legend(); ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS, '图2_按表的记录数与问题数对比.png'), bbox_inches='tight')
plt.close()

# 图3 六维度命中记录数
fig, ax = plt.subplots(figsize=(12, 6.5))
vals = [hit[d] for d in DIMS]
bars = ax.barh(DIMS[::-1], vals[::-1], color='#16A085', edgecolor='#117864', height=0.62)
for b, v in zip(bars, vals[::-1]):
    ax.text(v+15, b.get_y()+b.get_height()/2, f'{v:,}', va='center', fontsize=10)
ax.set_xlabel('命中记录数（条）')
ax.set_title('图3 六维度质量规则命中记录数（全表，规则间不重复计数口径见对账表）', fontsize=13, fontweight='bold', pad=12)
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS, '图3_六维度命中记录数.png'), bbox_inches='tight')
plt.close()

# 图4 权重敏感性: 一致性维度±10个百分点
fig, ax = plt.subplots(figsize=(12, 6.5))
sens = [s for s in DATA['sensitivity'] if s['维度']=='一致性']
labels = ['基准'] + [s['调整'] for s in sens]
totals = [DATA['total_score']] + [s['新总分'] for s in sens]
bars = ax.bar(labels, totals, color=['#2C3E50','#E67E22','#2980B9'], edgecolor='#1A252F', width=0.5)
for b, v in zip(bars, totals):
    ax.text(b.get_x()+b.get_width()/2, v+0.6, f'{v:.2f}', ha='center', fontsize=11, fontweight='bold')
ax.set_ylim(min(totals)-8, max(totals)+8)
ax.set_ylabel('质量总分（分）')
ax.set_xlabel('一致性维度权重调整')
ax.set_title('图4 权重敏感性分析（一致性权重±10个百分点，总分变化可复算）', fontsize=13, fontweight='bold', pad=12)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS, '图4_权重敏感性分析.png'), bbox_inches='tight')
plt.close()

print('charts done:', os.listdir(CHARTS))
