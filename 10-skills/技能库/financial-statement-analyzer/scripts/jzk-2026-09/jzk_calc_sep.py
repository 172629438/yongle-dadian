# -*- coding: utf-8 -*-
"""聚之凯 2026-09 报告全量数字计算（格式化输出，供文本替换脚本使用）+ 贡献度自检。"""
import openpyxl, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
BASE = r"C:\Users\LENOVO\Desktop\1"

is_ws = openpyxl.load_workbook(BASE + r"\利润表202609.xlsx", data_only=True).active
bs_wb = openpyxl.load_workbook(BASE + r"\资产负债表202609.xlsx", data_only=True)
bs = bs_wb.active

def f(v): return float(v or 0)
def m(v): return "{:,.2f}".format(v)
def w(v): return "{:,.2f}".format(v / 10000.0)
def pct(cur, prev): return (cur - prev) / abs(prev) * 100.0

# ---- 利润表（行号按 dump：6收入 7成本 8税金 9销售 10管理 11研发 12财务 13利息 26净利润）----
rev, revp = f(is_ws.cell(6, 2).value), f(is_ws.cell(6, 3).value)
cost, costp = f(is_ws.cell(7, 2).value), f(is_ws.cell(7, 3).value)
tax, taxp = f(is_ws.cell(8, 2).value), f(is_ws.cell(8, 3).value)
sell, sellp = f(is_ws.cell(9, 2).value), f(is_ws.cell(9, 3).value)
admin, adminp = f(is_ws.cell(10, 2).value), f(is_ws.cell(10, 3).value)
rd, rdp = f(is_ws.cell(11, 2).value), f(is_ws.cell(11, 3).value)
fin, finp = f(is_ws.cell(12, 2).value), f(is_ws.cell(12, 3).value)
inte, intep = f(is_ws.cell(13, 2).value), f(is_ws.cell(13, 3).value)
net, netp = f(is_ws.cell(26, 2).value), f(is_ws.cell(26, 3).value)

# ---- 资产负债表（左右两栏统一提取：精确匹配，去空白归一化）----
def norm_name(s):
    return s.replace(' ', '').replace('\u3000', '')

def g2(name):
    for namecol, valcol, valcol2 in ((1, 2, 3), (4, 5, 6)):
        for r in range(1, 45):
            n = bs.cell(r, namecol).value
            if isinstance(n, str) and norm_name(n) == name:
                return f(bs.cell(r, valcol).value), f(bs.cell(r, valcol2).value)
    raise KeyError(name)

cash_c, cash_y = g2('货币资金')
nt_c, nt_y = g2('应收票据')
ar_c, ar_y = g2('应收账款')
pre_c, pre_y = g2('预付款项')
oar_c, oar_y = g2('其他应收款')
inv_c, inv_y = g2('存货')
fa_c, fa_y = g2('固定资产')
lt_c, lt_y = g2('长期待摊费用')
ca_c, ca_y = g2('流动资产合计')
nca_c, nca_y = g2('非流动资产合计')
ta_c, ta_y = g2('资产总计')

ap_c, ap_y = g2('应付账款')
prec_c, prec_y = g2('预收款项')
taxp_c, taxp_y = g2('应交税费')
op_c, op_y = g2('其他应付款')
cl_c, cl_y = g2('流动负债合计')
ltp_c, ltp_y = g2('长期应付款')
tl_c, tl_y = g2('负债合计')
cap_c, cap_y = g2('实收资本（或股本）')
re_c, re_y = g2('未分配利润')
eq_c, eq_y = g2('所有者权益(或股东权益)合计')

print("=" * 78)
print("【1】核心变动（同比 / 较年初）")
print("收入:   %s vs %s  → %+.2f%%" % (m(rev), m(revp), pct(rev, revp)))
print("成本:   %s vs %s  → %+.2f%%" % (m(cost), m(costp), pct(cost, costp)))
gp, gpp = rev - cost, revp - costp
print("毛利:   %s vs %s  → %+.2f%%" % (m(gp), m(gpp), pct(gp, gpp)))
gpm, gpmp = gp / rev * 100, gpp / revp * 100
print("毛利率: %.2f%% vs %.2f%%  变动 %.2f pp" % (gpm, gpmp, gpm - gpmp))
print("净利:   %s vs %s  → 亏损%s %.2f%%" % (m(net), m(netp),
      "扩大" if abs(net) > abs(netp) else "收窄", abs(pct(net, netp))))
print("净利率: %.2f%% vs %.2f%% 变动 %+.2f pp" % (net / rev * 100, netp / revp * 100, net / rev * 100 - netp / revp * 100))
print()
print("税金:   %s vs %s → %+.2f%%" % (m(tax), m(taxp), pct(tax, taxp)))
print("销售:   %s vs %s → %+.2f%%" % (m(sell), m(sellp), pct(sell, sellp)))
print("管理:   %s vs %s → %+.2f%%" % (m(admin), m(adminp), pct(admin, adminp)))
print("研发:   %s vs %s → -100.00%%" % (m(rd), m(rdp)))
print("财务:   %s vs %s → %+.2f%%" % (m(fin), m(finp), pct(fin, finp)))
print("利息:   %s vs %s → %+.2f%%" % (m(inte), m(intep), pct(inte, intep)))
print()
print("销售费用率: %.2f%% vs %.2f%%  (每百元 %.2f vs %.2f 元)" % (sell/rev*100, sellp/revp*100, sell/rev*100, sellp/revp*100))
print("管理费用率: %.2f%% vs %.2f%%" % (admin/rev*100, adminp/revp*100))
print("财务费用率: %.2f%% vs %.2f%%" % (fin/rev*100, finp/revp*100))
print()
print("=" * 78)
print("【2】资产 / 负债 / 权益（期末 vs 年初）")
for nm, c, y0 in [("货币资金", cash_c, cash_y), ("应收票据", nt_c, nt_y), ("应收账款", ar_c, ar_y),
                  ("预付款项", pre_c, pre_y), ("其他应收款", oar_c, oar_y), ("存货", inv_c, inv_y),
                  ("固定资产", fa_c, fa_y), ("长期待摊费用", lt_c, lt_y),
                  ("流动资产合计", ca_c, ca_y), ("非流动资产合计", nca_c, nca_y), ("资产总计", ta_c, ta_y),
                  ("应付账款", ap_c, ap_y), ("预收款项", prec_c, prec_y), ("应交税费", taxp_c, taxp_y),
                  ("其他应付款", op_c, op_y), ("流动负债合计", cl_c, cl_y), ("长期应付款", ltp_c, ltp_y),
                  ("负债合计", tl_c, tl_y), ("实收资本", cap_c, cap_y), ("未分配利润", re_c, re_y),
                  ("所有者权益合计", eq_c, eq_y)]:
    d = c - y0
    print("%-12s %18s %18s  Δ %s (%+.2f%%)" % (nm, m(c), m(y0), m(d), pct(c, y0) if y0 else 0))
print()
print("资产负债率: %.2f%% vs %.2f%%" % (tl_c / ta_c * 100, tl_y / ta_y * 100))
print("流动比率:   %.2f vs %.2f" % (ca_c / cl_c, ca_y / cl_y))
print("货币资金/流动负债: %.2f%% vs %.2f%%" % (cash_c / cl_c * 100, cash_y / cl_y * 100))
print("应收合计:   %s vs %s → %+.2f%%" % (m(ar_c + nt_c), m(ar_y + nt_y), pct(ar_c + nt_c, ar_y + nt_y)))
print("存货+应收:  %s vs %s → %+.2f%%" % (m(inv_c + ar_c + nt_c), m(inv_y + ar_y + nt_y), pct(inv_c + ar_c + nt_c, inv_y + ar_y + nt_y)))
print("票据新增/应收下降: %.1f%%" % (nt_c / abs(ar_y - ar_c) * 100))
print("预收占流动负债: %.2f%%" % (prec_c / cl_c * 100))
print()
print("=" * 78)
print("【3】贡献度拆分（净利变动 = %s）" % m(net - netp))
items = [("毛利变动", gp - gpp), ("税金及附加变动", -(tax - taxp)),
         ("销售费用变动", -(sell - sellp)), ("管理费用变动", -(admin - adminp)),
         ("研发费用变动", -(rd - rdp)), ("财务费用变动", -(fin - finp)),
         ("营业外收支变动", 0.0)]
tot = 0
for nm, v in items:
    tot += v
    print("  %-14s %+15s" % (nm, m(v)))
print("  合计 %+15s  vs 实际 %+15s  → %s" % (m(tot), m(net - netp), "✓" if abs(tot - (net - netp)) < 0.01 else "✗ 差 %.2f" % (tot - (net - netp))))
print()
print("=" * 78)
print("【4】格式化文本候选")
print("T1 列: %s / %s / %s / %s" % (m(rev), m(revp), "%+.2f%%" % pct(rev, revp), ""))
print("T1 净利变动文字: 亏损扩大%.2f%%" % abs(pct(net, netp)))
print("T2 单元格: ", [m(sell), m(sellp), "%+.2f%%" % pct(sell, sellp)])
print("           ", [m(admin), m(adminp), "%+.2f%%" % pct(admin, adminp)])
print("           ", [m(fin), m(finp), "%+.2f%%" % pct(fin, finp)], " 财务符号: %s" % ("+" if pct(fin, finp) > 0 else ""))
print("           ", [m(rd), m(rdp), "-100.00%"])
print("T3 变动: 应收 %+.2f%% / 票据 %s / 存货 %+.2f%% / 应付 %+.2f%% / 其他应付 %+.2f%%"
      % (pct(ar_c, ar_y), m(nt_c), pct(inv_c, inv_y), pct(ap_c, ap_y), pct(op_c, op_y)))
print("T4 变动: 未分配 %+.2f%%(加深) 权益 %+.2f%%" % (pct(re_c, re_y), pct(eq_c, eq_y)))
print("万元: 收入 %s / 净利 %s / 资产 %s / 负债 %s / 权益 %s / 未分配 %s" %
      (w(rev), w(net), w(ta_c), w(tl_c), w(eq_c), w(re_c)))
print("万元(上年/年初): 收入 %s / 净利 %s / 资产 %s / 负债 %s" % (w(revp), w(netp), w(ta_y), w(tl_y)))
print("其他万元: 货币 %s(年初%s) / 票据 %s / 存货 %s / 应收 %s / 应付 %s / 其他应付 %s / 长期应付年初 %s"
      % (w(cash_c), w(cash_y), w(nt_c), w(inv_c), w(ar_c), w(ap_c), w(op_c), w(ltp_y)))
print("费用万元: 财务増量 %s / 管理増量 %s / 销售増量 %s / 毛利増量 %s" % (w(fin-finp), w(admin-adminp), w(sell-sellp), w(gp-gpp)))
print("毛利式: %s - %s = %s" % (m(rev), m(cost), m(gp)))
print("上年毛利式: %s - %s = %s" % (m(revp), m(costp), m(gpp)))
print("毛利率: 本期 %.2f%% 上年 %.2f%% 变动 %.2fpp" % (gpm, gpmp, gpmp - gpm))
