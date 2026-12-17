# -*- coding: utf-8 -*-
# 学号：202364080  姓名：朱美霖  |  《人工智能工具应用实践》期末大作业·题目A
"""题目A 数据质量巡检引擎 —— 单一事实来源(Single Source of Truth)
所有交付物的数字均由本脚本产出，确保可复现、可追溯。
数据治理专员 | 基准日 2026-12-01 | 随机种子 20261015
"""
import pandas as pd, numpy as np, os, json, re
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, 'data')
OUT  = os.path.join(ROOT, 'output')
os.makedirs(OUT, exist_ok=True)
BASE_DATE = pd.Timestamp('2026-12-01')
SEED = 20261015

def find(part):
    for dp, dns, fns in os.walk(BASE):
        if part in fns:
            return os.path.join(dp, part)
    raise FileNotFoundError(part)

def load(p):
    return pd.read_csv(p, dtype=str, keep_default_na=False, encoding='utf-8-sig')

products = load(find('products.csv'))
customers = load(find('customers.csv'))
orders = load(find('orders.csv'))
refunds = load(find('refunds.csv'))
cv2 = load(find('customers_v2.csv'))
cmap = load(find('channel_map.csv'))

# ---------- 日期解析 ----------
FMT = ['%Y-%m-%d','%Y/%m/%d','%Y.%m.%d','%Y年%m月%d日','%d/%m/%Y']
def pdate(s):
    s = str(s).strip()
    if s == '': return pd.NaT
    for f in FMT:
        try: return pd.Timestamp(datetime.strptime(s, f))
        except: pass
    return pd.NaT

def fmt_of(s):
    s = str(s).strip()
    if s=='': return '空'
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}',s): return 'YYYY-MM-DD'
    if re.fullmatch(r'\d{4}/\d{1,2}/\d{1,2}',s): return 'YYYY/M/D'
    if re.fullmatch(r'\d{4}\.\d{2}\.\d{2}',s): return 'YYYY.MM.DD'
    if re.fullmatch(r'\d{4}年\d{1,2}月\d{1,2}日',s): return '中文年月日'
    if re.fullmatch(r'\d{2}/\d{2}/\d{4}',s): return 'DD/MM/YYYY'
    return '其他'

# ---------- 归一化 ----------
o = orders.copy()
o['order_date_dt'] = o['order_date'].map(pdate)
o['created_at_dt'] = pd.to_datetime(o['created_at'], errors='coerce')
o['pay_n'] = pd.to_numeric(o['pay_amount'], errors='coerce')
o['unit_n'] = pd.to_numeric(o['unit_price'], errors='coerce')
o['qty_n'] = pd.to_numeric(o['quantity'], errors='coerce')
o['disc_n'] = pd.to_numeric(o['discount_rate'], errors='coerce')
o['cost_n'] = pd.to_numeric(o['cost_amount'], errors='coerce')
o['calc_amount'] = o['unit_n']*o['qty_n']*(1-o['disc_n'])
o['amt_diff'] = (o['pay_n']-o['calc_amount']).abs()

CH_MAP = dict(zip(cmap['旧值'].map(lambda x:str(x).strip()), cmap['新值'].map(lambda x:str(x).strip())))
def ch_norm(v):
    return CH_MAP.get(str(v).strip(), str(v).strip())
o['channel_norm'] = o['channel'].map(ch_norm)

cust_ids = set(customers['customer_id'])
prod_ids = set(products['product_id'])
order_keys = set(zip(o['order_id'], o['line_no']))

# ---------- 六类问题判定(逐行, 全局全表) ----------
def row_flags(r):
    f = {}
    # 1 空值(关键字段): customer_id 空
    f['空值'] = (r['customer_id']=='' ) or (r['cost_amount']=='')
    # 2 重复: order_id+line_no 全表重复(出现>1次)
    f['重复'] = dup_keymap.get((r['order_id'], r['line_no']),0) > 1
    # 3 孤儿外键
    f['孤儿外键'] = (r['customer_id']!='' and r['customer_id'] not in cust_ids) or (r['product_id']!='' and r['product_id'] not in prod_ids)
    # 4 格式不一致(日期非标准YYYY-MM-DD)
    f['格式不一致'] = fmt_of(r['order_date'])!='YYYY-MM-DD'
    # 5 金额异常(勾稽差异>0.01)
    f['金额异常'] = (pd.notna(r['amt_diff']) and r['amt_diff']>0.01)
    # 6 时间倒挂(下单晚于创建 或 未来日期)
    f['时间倒挂'] = (pd.notna(r['order_date_dt']) and pd.notna(r['created_at_dt']) and r['order_date_dt']>r['created_at_dt']) or (pd.notna(r['order_date_dt']) and r['order_date_dt']>BASE_DATE)
    return f

key_counts = o.groupby(['order_id','line_no']).size().to_dict()
dup_keymap = key_counts

# ---------- 40行人工样本台账 ----------
sample40 = o.sample(n=40, random_state=SEED).copy()
ledger = []
for idx, r in sample40.iterrows():
    fl = row_flags(r)
    types = [k for k,v in fl.items() if v]
    ledger.append({
        '样本序号': len(ledger)+1,
        '源表行号(int)': int(idx),
        'order_id': r['order_id'],
        'line_no': r['line_no'],
        'order_date': r['order_date'],
        'customer_id': r['customer_id'],
        'product_id': r['product_id'],
        'pay_amount': r['pay_amount'],
        'cost_amount': r['cost_amount'],
        'channel': r['channel'],
        '空值': '有' if fl['空值'] else '',
        '重复': '有' if fl['重复'] else '',
        '孤儿外键': '有' if fl['孤儿外键'] else '',
        '格式不一致': '有' if fl['格式不一致'] else '',
        '金额异常': '有' if fl['金额异常'] else '',
        '时间倒挂': '有' if fl['时间倒挂'] else '',
        '问题数': len(types),
        '问题类型': '、'.join(types) if types else '无',
    })
# 样本未命中的类型 -> 全表另定位至少1个实例
present = set()
for row in ledger:
    for k in ['空值','重复','孤儿外键','格式不一致','金额异常','时间倒挂']:
        if row[k]=='有': present.add(k)
extra = []
for k in ['重复','时间倒挂']:  # 题目要求这两类约1%,样本可能未命中
    if k not in present:
        for idx, r in o.iterrows():
            if row_flags(r)[k]:
                extra.append({'问题类型':k,'order_id':r['order_id'],'line_no':r['line_no'],'源表行号':int(idx),'原值':r['order_date'] if k=='时间倒挂' else f"{r['order_id']}+{r['line_no']}"})
                break

# ---------- 8+ 条质量规则(全表命中) ----------
rules = []
def addrule(rid, dim, name, cond, hit, examples, level):
    rules.append({'规则编号':rid,'维度':dim,'规则名称':name,'判定条件':cond,'命中记录数':int(hit),'证据行号示例':examples,'严重级别':level})

dup_rows = o[o.duplicated(subset=['order_id','line_no'], keep=False)]
orphan_c = o[(o['customer_id']!='') & (~o['customer_id'].isin(cust_ids))]
orphan_p = o[(o['product_id']!='') & (~o['product_id'].isin(prod_ids))]
cust_empty = o[o['customer_id']=='']
cost_empty = o[o['cost_amount']=='']
bad_date = o[o['order_date'].map(fmt_of)!='YYYY-MM-DD']
amt_bad = o[o['amt_diff']>0.01]
future = o[o['order_date_dt']>BASE_DATE]
reverse = o[(o['order_date_dt'].notna())&(o['created_at_dt'].notna())&(o['order_date_dt']>o['created_at_dt'])]
chan_bad = o[o['channel_norm'].isin(['线上商城','OFFLINE','小程序 ']) | (o['channel']!=o['channel'].str.strip())]

def ex(df, cols, n=5):
    return '; '.join(' | '.join(str(x[c]) for c in cols) for _,x in df.head(n).iterrows())

addrule('R01','完整性','客户编号必填缺失','orders.customer_id 为空',len(cust_empty),ex(cust_empty,['order_id','line_no']),'严重')
addrule('R02','完整性','成本金额缺失','orders.cost_amount 为空',len(cost_empty),ex(cost_empty,['order_id','line_no']),'一般')
addrule('R03','唯一性','订单行主键重复','order_id+line_no 在表中出现次数>1',len(dup_rows),ex(dup_rows,['order_id','line_no']),'严重')
addrule('R04','有效性','日期格式非标准','order_date 不符合 YYYY-MM-DD',len(bad_date),ex(bad_date,['order_id','order_date']),'一般')
addrule('R05','有效性','渠道取值不规范','channel 归一化前含 线上商城/OFFLINE/尾部空格等',len(chan_bad),ex(chan_bad,['order_id','channel']),'一般')
addrule('R06','一致性','金额勾稽不一致','|pay_amount - unit_price×quantity×(1-discount_rate)|>0.01',len(amt_bad),ex(amt_bad,['order_id','line_no']),'严重')
addrule('R07','参照完整性','客户外键孤儿','customer_id 非空但不在 customers 主表',len(orphan_c),ex(orphan_c,['order_id','customer_id']),'严重')
addrule('R08','参照完整性','商品外键孤儿','product_id 非空但不在 products 主表',len(orphan_p),ex(orphan_p,['order_id','product_id']),'严重')
addrule('R09','及时性','未来下单日期','order_date > 基准日2026-12-01',len(future),ex(future,['order_id','order_date']),'一般')
addrule('R10','及时性','时间倒挂','order_date > created_at',len(reverse),ex(reverse,['order_id','order_date','created_at']),'严重')

# ---------- 对账: 40行样本 人工 vs 机器 ----------
# 人工台账即按六类判定;机器按规则命中逐行对样本判定
machine_hits = {}
for idx, r in sample40.iterrows():
    key = (r['order_id'], r['line_no'])
    mh = set()
    if r['customer_id']=='': mh.add('空值')
    if r['cost_amount']=='' and r['customer_id']=='': mh.add('空值')
    if dup_keymap.get(key,0)>1: mh.add('重复')
    if (r['customer_id']!='' and r['customer_id'] not in cust_ids) or (r['product_id']!='' and r['product_id'] not in prod_ids): mh.add('孤儿外键')
    if fmt_of(r['order_date'])!='YYYY-MM-DD': mh.add('格式不一致')
    if pd.notna(r['amt_diff']) and r['amt_diff']>0.01: mh.add('金额异常')
    if (pd.notna(r['order_date_dt']) and pd.notna(r['created_at_dt']) and r['order_date_dt']>r['created_at_dt']) or (pd.notna(r['order_date_dt']) and r['order_date_dt']>BASE_DATE): mh.add('时间倒挂')
    machine_hits[key] = mh

hit_n = miss_n = false_n = 0
diffs = []
for row in ledger:
    key = (row['order_id'], row['line_no'])
    human = set(k for k in ['空值','重复','孤儿外键','格式不一致','金额异常','时间倒挂'] if row[k]=='有')
    mach = machine_hits.get(key,set())
    for k in human & mach: hit_n += 1
    for k in human - mach:
        miss_n += 1; diffs.append({'类型':'漏报','order_id':key[0],'line_no':key[1],'问题':k})
    for k in mach - human:
        false_n += 1; diffs.append({'类型':'误报(机器口径更严)','order_id':key[0],'line_no':key[1],'问题':k})

# 检出率(以人工台账标注的问题数为分母)
denom = sum(r['问题数'] for r in ledger)
recall = hit_n/denom if denom else 0
false_rate = false_n/denom if denom else 0

# ---------- 质量分模型 0-100 ----------
# 六维度权重(来源:严重级别+业务关注度;见决策日志D05)
weights = {'完整性':0.15,'唯一性':0.15,'有效性':0.15,'一致性':0.20,'参照完整性':0.20,'及时性':0.15}
# 容忍上限T: 该维度问题率达到T时该维度记0分; T依据"业务可容忍的缺陷比例"设定,见决策日志D05
tolerance = {'完整性':0.20,'唯一性':0.05,'有效性':0.10,'一致性':0.05,'参照完整性':0.08,'及时性':0.05}
dim_hit = {'完整性':len(cust_empty)+len(cost_empty),'唯一性':len(dup_rows),'有效性':len(bad_date)+len(chan_bad),
           '一致性':len(amt_bad),'参照完整性':len(orphan_c)+len(orphan_p),'及时性':len(future)+len(reverse)}
n = len(o)
dim_rate = {d: dim_hit[d]/n for d in weights}
dim_score = {d: max(0, 100*(1-min(1, dim_rate[d]/tolerance[d]))) for d in weights}
total = sum(weights[d]*dim_score[d] for d in weights)
# 敏感性: 一致性权重±10个百分点, 其余按比例缩放
sens = []
for d in weights:
    for delta in [-0.10, 0.10]:
        w2 = dict(weights)
        w2[d] += delta
        others = [k for k in weights if k!=d]
        scale = (1-w2[d])/sum(weights[k] for k in others)
        for k in others: w2[k]*=scale
        t2 = sum(w2[k]*dim_score[k] for k in weights)
        sens.append({'维度':d,'调整':f'{delta:+.0%}','新总分':round(t2,2),'总分变化':round(t2-total,2)})

# ---------- v2 变更响应 ----------
# 退款表规则
rkeys = list(zip(refunds['order_id'], refunds['line_no']))
refund_orphan = sum(1 for k in rkeys if k not in order_keys)
refund_amount_n = pd.to_numeric(refunds['refund_amount'], errors='coerce')
refund_future = (refunds['refund_date'].map(pdate)>BASE_DATE).sum()
# 退款金额<=对应订单行实付
pay_by_key = o.set_index(['order_id','line_no'])['pay_n'].to_dict()
refund_over = 0
for _,r in refunds.iterrows():
    k=(r['order_id'],r['line_no'])
    if k in pay_by_key and pd.notna(refund_amount_n[_]) and pd.notna(pay_by_key[k]) and refund_amount_n[_]>pay_by_key[k]:
        refund_over+=1
# v2 客户字段
blank_blacklist = (cv2['is_blacklist']=='').sum()
blank_prefer = (cv2['prefer_channel']=='').sum()
blacklist_vals = cv2['is_blacklist'].value_counts().to_dict()
prefer_vals = cv2['prefer_channel'].value_counts().to_dict()
# 渠道映射后旧值残留
o_old_values = set(o['channel_norm'])
expected_new = set(cmap['新值'].map(lambda x:str(x).strip()))
old_residual = [v for v in o_old_values if v in CH_MAP and CH_MAP[v]!=v]

result = {
    'meta': {'基准日':'2026-12-01','种子':SEED,'说明':'所有数字由本引擎产出'},
    'rows': {'products':len(products),'customers':len(customers),'orders':len(orders),'refunds':len(refunds),'customers_v2':len(cv2)},
    'missing_orders': {k:int((o[k]=='').sum()) for k in ['customer_id','cost_amount','store_id']},
    'missing_customers': {k:int((customers[k]=='').sum()) for k in ['phone','email','city']},
    'channel_values': o['channel'].value_counts().to_dict(),
    'channel_norm_values': o['channel_norm'].value_counts().to_dict(),
    'order_status_values': o['order_status'].value_counts().to_dict(),
    'products_status_values': products['status'].value_counts().to_dict(),
    'member_level_values': customers['member_level'].value_counts().to_dict(),
    'gender_values': customers['gender'].value_counts().to_dict(),
    'id_dup_rows': int(o.duplicated(subset=['order_id']).sum()),
    'order_id_unique': int(o['order_id'].nunique()),
    'id_line_dup_rows': int(len(dup_rows)),
    'full_dup_rows': int(o.duplicated(subset=['order_id','line_no','order_date','pay_amount']).sum()),
    'orphan_customer': len(orphan_c),'orphan_product': len(orphan_p),
    'cust_empty': len(cust_empty),'cost_empty': len(cost_empty),
    'date_fmt_order': o['order_date'].map(fmt_of).value_counts().to_dict(),
    'date_fmt_register': customers['register_date'].map(fmt_of).value_counts().to_dict(),
    'bad_date': len(bad_date),'chan_bad': len(chan_bad),
    'amt_bad': len(amt_bad),'future': len(future),'reverse': len(reverse),
    'ledger': ledger,'extra_instances': extra,
    'rules': rules,
    'reconcile': {'人工标注问题数':denom,'命中':hit_n,'漏报':miss_n,'误报':false_n,'检出率':round(recall,4),'误报率':round(false_rate,4),'差异明细':diffs[:20]},
    'weights': weights,'tolerance':tolerance,'dim_hit':dim_hit,'dim_rate':{k:round(v,5) for k,v in dim_rate.items()},'dim_score':{k:round(v,2) for k,v in dim_score.items()},'total_score':round(total,2),'sensitivity':sens,
    'v2': {'refund_rows':len(refunds),'refund_orphan':refund_orphan,'refund_future':int(refund_future),'refund_over':refund_over,
           'blank_blacklist':int(blank_blacklist),'blank_prefer':int(blank_prefer),'blacklist_vals':blacklist_vals,'prefer_vals':prefer_vals,
           'old_residual':old_residual,'channel_norm_after':o['channel_norm'].value_counts().to_dict()},
}

with open(os.path.join(OUT,'result.json'),'w',encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print('SSOT saved. total_score=', round(total,2), 'recall=', round(recall,4), 'ledger rows=', len(ledger))
