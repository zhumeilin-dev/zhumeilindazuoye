# -*- coding: utf-8 -*-
# 学号：202364080  姓名：朱美霖  |  《人工智能工具应用实践》期末大作业·题目A
"""生成单文件离线数据资产目录HTML：按主题域/表/字段检索，含血缘与v2差异"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'output')
D = json.load(open(os.path.join(OUT, 'result.json'), encoding='utf-8'))

fields = [
    # products
    ('products','product_id','商品编号','文本','是','P0001形式，商品主键','商品中心','P0001'),
    ('products','product_name','商品名称','文本','是','—','商品中心','静音落地扇'),
    ('products','category','品类','文本','是','品类枚举未标准化','商品中心','家用电器'),
    ('products','unit_price','标准售价','数值','是','元','商品中心','299.00'),
    ('products','cost_price','标准成本价','数值','是','元','商品中心','168.50'),
    ('products','status','商品状态','文本','是','在售/停售/缺货','商品中心','在售'),
    ('products','created_at','创建日期','日期','是','YYYY-MM-DD','商品中心','2023-05-12'),
    ('products','updated_at','更新日期','日期','是','YYYY-MM-DD','商品中心','2024-03-08'),
    # customers
    ('customers','customer_id','客户编号','文本','是','C00001形式，客户主键','CRM','C00001'),
    ('customers','customer_name','客户姓名','文本','是','虚构','CRM','王伟'),
    ('customers','gender','性别','文本','否','男/女/未知','CRM','男'),
    ('customers','phone','手机号','文本','否','可空/长度异常','CRM','13800138000'),
    ('customers','email','邮箱','文本','否','可空/格式异常','CRM','user1@example.com'),
    ('customers','city','城市','文本','否','可空','CRM','杭州'),
    ('customers','register_date','注册日期','文本','是','多格式','CRM','2024/3/5'),
    ('customers','member_level','会员等级','文本','否','普通/银卡/金卡/铂金','CRM','金卡'),
    ('customers','birthday','生日','文本','否','多格式/可空','CRM','1990年5月1日'),
    # orders
    ('orders','order_id','订单号','文本','是','O+年份+序号，同一订单可多行','交易系统','O202500001'),
    ('orders','line_no','订单行号','整数','是','1,2,3…','交易系统','1'),
    ('orders','order_date','下单日期','文本','是','多格式','交易系统','2025-06-18'),
    ('orders','customer_id','客户编号','文本','否','可空，关联customers','交易系统','C00001'),
    ('orders','product_id','商品编号','文本','是','关联products','交易系统','P0001'),
    ('orders','quantity','数量','整数','是','件','交易系统','2'),
    ('orders','unit_price','成交单价','数值','是','元','交易系统','299.00'),
    ('orders','discount_rate','折扣率','数值','是','小数，0.10=10%','交易系统','0.10'),
    ('orders','pay_amount','实付金额','数值','是','元','交易系统','538.20'),
    ('orders','cost_amount','成本金额','数值','否','元，可空','交易系统','337.00'),
    ('orders','channel','销售渠道','文本','是','6类（归一化后）','交易系统','线上'),
    ('orders','store_id','门店编号','文本','否','线上订单可空','交易系统','S01'),
    ('orders','order_status','订单状态','文本','是','已完成/已退款/已取消/待支付','交易系统','已完成'),
    ('orders','created_at','记录创建时间','日期时间','是','YYYY-MM-DD HH:MM:SS','交易系统','2025-06-18 14:22:31'),
    # v2 new
    ('customers_v2','is_blacklist','是否黑名单','文本','是','是/否（v2新增）','CRM','否'),
    ('customers_v2','prefer_channel','偏好渠道','文本','否','渠道枚举（v2新增）','CRM','线下'),
    # refunds
    ('refunds','refund_id','退款流水号','文本','是','RF00001形式','交易系统','RF00001'),
    ('refunds','order_id','原订单号','文本','是','关联orders.order_id','交易系统','O202504055'),
    ('refunds','line_no','原订单行号','整数','是','关联orders.line_no','交易系统','1'),
    ('refunds','refund_date','退款日期','日期','是','YYYY-MM-DD','交易系统','2026-02-23'),
    ('refunds','refund_amount','退款金额','数值','是','元','交易系统','1240.61'),
    ('refunds','refund_reason','退款原因','文本','是','七天无理由/质量问题/发错货/其他','交易系统','质量问题'),
]

# 主题域映射
domain = {'products':'商品域','customers':'客户域','customers_v2':'客户域','orders':'交易域','refunds':'售后域'}
theme_desc = {
 '商品域':'商品中心提供的SKU主数据，一行一个SKU，400行。',
 '客户域':'CRM提供的客户主数据，一行一个客户，2,500行；v2新增黑名单与偏好渠道字段。',
 '交易域':'交易系统提供的订单行明细，一行一个订单行，25,997行；同一订单可多行。',
 '售后域':'第三步新增退款表，一行一笔退款流水，200行。',
}

rows_html = []
for tbl, fld, cn, typ, req, cons, src, eg in fields:
    rows_html.append(f'<tr data-tbl="{tbl}" data-domain="{domain[tbl]}" data-field="{fld} {cn}">'
                     f'<td>{domain[tbl]}</td><td>{tbl}</td><td class="mono">{fld}</td><td>{cn}</td>'
                     f'<td>{typ}</td><td>{req}</td><td>{cons}</td><td>{src}</td><td class="mono">{eg}</td></tr>')
rows = '\n'.join(rows_html)

themes_html = '\n'.join(f'<div class="card"><h3>{k} <span class="cnt">{sum(1 for f in fields if domain[f[0]]==k)} 字段</span></h3><p>{v}</p></div>' for k,v in theme_desc.items())

lineage = [
 ('orders.customer_id → customers.customer_id','多对一','277 行孤儿 + 1,020 行空值'),
 ('orders.product_id → products.product_id','多对一','515 行孤儿'),
 ('orders.order_id+line_no','行级主键','存在 500 行重复（含多行订单差异）'),
 ('refunds.(order_id,line_no) → orders.(order_id,line_no)','多对一','15 行无法关联'),
]

html = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>云栖生活用品有限公司 · 数据资产目录与质量巡检 v2</title>
<style>
*{{box-sizing:border-box}}body{{font-family:"Microsoft YaHei",sans-serif;margin:0;background:#f4f6f8;color:#263238}}
header{{background:linear-gradient(120deg,#1a5276,#2874a6);color:#fff;padding:28px 40px}}
header h1{{margin:0 0 6px;font-size:26px}}header p{{margin:4px 0;opacity:.9;font-size:14px}}
.wrap{{max-width:1400px;margin:0 auto;padding:24px 40px}}
.stats{{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:24px}}
.stat{{background:#fff;border-radius:8px;padding:16px 22px;box-shadow:0 1px 4px rgba(0,0,0,.08);min-width:150px}}
.stat b{{display:block;font-size:26px;color:#1a5276}}.stat span{{font-size:13px;color:#607d8b}}
h2{{font-size:19px;border-left:4px solid #2874a6;padding-left:10px;margin:28px 0 14px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}}
.card{{background:#fff;border-radius:8px;padding:16px 20px;box-shadow:0 1px 4px rgba(0,0,0,.08)}}
.card h3{{margin:0 0 8px;font-size:16px;color:#1a5276}}.card p{{margin:0;font-size:13px;color:#546e7a;line-height:1.7}}
.cnt{{font-size:12px;color:#fff;background:#2874a6;border-radius:10px;padding:2px 8px}}
.toolbar{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px}}
input,select{{padding:9px 12px;border:1px solid #cfd8dc;border-radius:6px;font-size:14px}}
input{{flex:1;min-width:260px}}button{{padding:9px 18px;background:#2874a6;color:#fff;border:0;border-radius:6px;cursor:pointer}}
table{{width:100%;border-collapse:collapse;background:#fff;font-size:13px;box-shadow:0 1px 4px rgba(0,0,0,.08)}}
th,td{{border:1px solid #eceff1;padding:8px 10px;text-align:left}}th{{background:#eaf2f8;color:#1a5276;position:sticky;top:0}}
tr:hover td{{background:#f5fafd}}.mono{{font-family:Consolas,monospace;color:#c0392b}}
table.scroll{{display:block;max-height:560px;overflow:auto}}
.lineage li{{margin:8px 0;font-size:14px;background:#fff;padding:10px 16px;border-radius:6px;box-shadow:0 1px 3px rgba(0,0,0,.06)}}
.badge{{display:inline-block;padding:2px 8px;border-radius:10px;font-size:12px;background:#fdebd0;color:#a04000}}
footer{{text-align:center;color:#90a4ae;font-size:12px;padding:30px}}
</style></head><body>
<header><h1>云栖生活用品有限公司 · 数据资产目录与质量巡检工具</h1>
<p>版本 v2（含第三步变更）　|　基准日 2026-12-01　|　离线单机运行　|　数据已脱敏，仅用于课程分析</p></header>
<div class="wrap">
<div class="stats">
<div class="stat"><b>4</b><span>数据表</span></div>
<div class="stat"><b>34</b><span>字段（v1）</span></div>
<div class="stat"><b>38</b><span>字段（v2）</span></div>
<div class="stat"><b>{D['rows']['orders']:,}</b><span>订单行</span></div>
<div class="stat"><b>{D['total_score']}</b><span>v1质量总分</span></div>
<div class="stat"><b>10</b><span>质量规则</span></div>
</div>

<h2>一、主题域总览</h2><div class="cards">{themes_html}</div>

<h2>二、表间血缘关系</h2><ul class="lineage">
{''.join(f'<li><b>{a}</b> <span class="badge">{b}</span> — {c}</li>' for a,b,c in lineage)}
</ul>

<h2>三、字段检索（主题域 / 表 / 字段）</h2>
<div class="toolbar">
<input id="q" placeholder="输入表名、字段名或中文含义检索，例如 channel 或 渠道">
<select id="dom"><option value="">全部主题域</option><option>商品域</option><option>客户域</option><option>交易域</option><option>售后域</option></select>
<button onclick="clearF()">重置</button>
</div>
<table class="scroll" id="tb"><thead><tr><th>主题域</th><th>表名</th><th>字段名</th><th>业务含义</th><th>类型</th><th>必填</th><th>取值范围/约束</th><th>来源系统</th><th>示例值</th></tr></thead>
<tbody id="tbody">{rows}</tbody></table>

<h2>四、v2 变更说明</h2><div class="cards">
<div class="card"><h3>退款表纳入血缘</h3><p>refunds 通过 (order_id,line_no) 关联订单行，基数多对一；{D['v2']['refund_orphan']} 行无法关联须单独处理；新增规则 R11（退款金额≤实付）、R12（退款关联完整性）。</p></div>
<div class="card"><h3>客户表新增字段</h3><p>is_blacklist（是/否，无空值）、prefer_channel（{D['v2']['blank_prefer']} 行空值，须按有效性规则纳入巡检）。</p></div>
<div class="card"><h3>渠道枚举改名</h3><p>线上商城→线上、OFFLINE→线下、小程序 (尾空格)→小程序。映射后旧值残留 {len(D['v2']['old_residual'])}；「渠道取值不规范」命中由 {D['chan_bad']} 降至 0，属口径统一而非质量消失。</p></div>
</div>
</div>
<footer>数据治理专员制作 · 数据来源：CRM/商品中心/交易系统脱敏导出 · 报告中的每个数字均可由巡检脚本复现</footer>
<script>
function filter(){{var q=document.getElementById('q').value.toLowerCase(),d=document.getElementById('dom').value;
var rows=document.querySelectorAll('#tbody tr');rows.forEach(function(r){{var ok=(!q||r.dataset.field.toLowerCase().indexOf(q)>=0||r.dataset.tbl.toLowerCase().indexOf(q)>=0)&&(!d||r.dataset.domain===d);r.style.display=ok?'':'none';}});}}
document.getElementById('q').addEventListener('input',filter);document.getElementById('dom').addEventListener('change',filter);
function clearF(){{document.getElementById('q').value='';document.getElementById('dom').value='';filter();}}
</script></body></html>'''

os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, '数据资产目录.html')
open(path,'w',encoding='utf-8').write(html)
print('catalog done', os.path.getsize(path))
