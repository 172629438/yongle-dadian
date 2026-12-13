# -*- coding: utf-8 -*-
"""
成文数字独立复算（financial-statement-analyzer v2.0 配套脚本）

做法：从原始 xlsx 重算一份「可复算值集合」（金额 / 万元 / 比率 / 百分比），
      再把 docx 正文与表格里出现的每一个数字令牌丢进集合里核对，
      不在集合里的令牌全部列出来人工回看 —— 誊抄错、口径错都会在这里现形。

用法：
    python verify_docx_numbers.py --docx 报告.docx --is 利润表.xlsx --bs 资产负债表.xlsx
    python verify_docx_numbers.py ... --dump        # 额外打印全部可复算值，便于人工核对

注意：本脚本只做「数字是否可复算」的机械核对，不做归因判断。
      引用往期报告的数字（如「1-5月的47.92%」）会落在待确认清单里，属正常，人工确认来源即可。
"""
import argparse, re, sys, zipfile
from xml.etree import ElementTree as ET

import openpyxl

sys.stdout.reconfigure(encoding='utf-8')
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TOL = 0.011


def norm(s):
    return re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", str(s))


def load_pairs(path, name_col, value_cols):
    """返回 {规范化科目名: {值列号: float}}；name_col 是科目名列，value_cols 是本/上期两列"""
    ws = openpyxl.load_workbook(path, data_only=True).active
    out = {}
    for row in ws.iter_rows(values_only=True):
        name = row[name_col] if len(row) > name_col else None
        if not name:
            continue
        for vc in value_cols:
            v = row[vc] if len(row) > vc else None
            if isinstance(v, (int, float)):
                out.setdefault(norm(name), {})[vc] = float(v)
    return out


def pick(d, name):
    """精确 → 唯一后缀 → 多候选时取最短（最规范的那一行）
    例："净利润" 会同时命中"持续经营净利润""终止经营净利润"，取最短的"四、净利润…"
    找不到返回 None（调用方务必判空）
    """
    n = norm(name)
    if n in d:
        return n
    for test in (lambda k: k.endswith(n), lambda k: n in k):
        hits = sorted([k for k in d if test(k)], key=len)
        if hits:
            return hits[0]
    return None


def money(x):
    return "{:,.2f}".format(x)


def build_universe(is_x, bs_x):
    money_set, wan_set, ratio_set, pct_set, rows = set(), set(), set(), set(), []

    def add_pct(v, label=None):
        if v is None:
            return
        pct_set.add(round(abs(v), 2))
        if label:
            rows.append("  %-30s %+9.2f%%" % (label, v))

    def add_wan(v, label=None):
        if v is None:
            return
        wan_set.add(round(v / 1e4, 2)); wan_set.add(round(-v / 1e4, 2))
        if label:
            rows.append("  %-30s %+10.2f 万元" % (label, v / 1e4))

    def add_money(v, label=None):
        if v is None:
            return
        money_set.add(money(v)); money_set.add(money(abs(v)))
        if label:
            rows.append("  %-30s %14s 元" % (label, money(v)))

    def rel(cur, prev):
        try:
            return (cur - prev) / abs(prev) * 100.0 if prev else None
        except Exception:
            return None

    def get(d, name):
        k = pick(d, name)
        if k is None:
            return (None, None)
        v = list(d[k].values())
        return (v[0], v[1] if len(v) > 1 else None)

    # ---- 利润表：逐项（本期 + 上期都要登记）+ 同比 ----
    for key, cols in is_x.items():
        vals = list(cols.values())
        for v in vals:
            add_money(v, key if v is vals[0] else key + "(上期)")
            add_wan(v)
        if len(vals) >= 2:
            add_pct(rel(vals[0], vals[1]), key + " 同比")

    # ---- 资产负债表：逐项（期末 + 年初都要登记）+ 较年初 ----
    for key, cols in bs_x.items():
        vals = list(cols.values())
        for v in vals:
            add_money(v, key if v is vals[0] else key + "(年初)")
            add_wan(v)
        if len(vals) >= 2:
            add_money(vals[0] - vals[1])
            add_wan(vals[0] - vals[1])
            if vals[1]:
                add_pct(rel(vals[0], vals[1]), key + " 较年初")

    rev = get(is_x, "营业收入"); cost = get(is_x, "营业成本"); net = get(is_x, "净利润")
    fin = get(is_x, "财务费用"); inte = get(is_x, "利息费用")
    gp = (rev[0] - cost[0], rev[1] - cost[1])
    add_money(gp[0], "毛利"); add_money(gp[1], "毛利(上期)")
    add_wan(gp[0]); add_wan(gp[1])
    add_money(gp[1] - gp[0], "毛利减少"); add_wan(gp[1] - gp[0], "毛利减少")
    add_pct(gp[0] / rev[0] * 100, "毛利率(本期)")
    add_pct(gp[1] / rev[1] * 100, "毛利率(上期)")
    pp = gp[0] / rev[0] * 100 - gp[1] / rev[1] * 100
    add_pct(pp, "毛利率变动(pp)")
    ratio_set.add(round(abs(pp), 2))          # 「X.XX 个百分点」写作小数
    add_pct(net[0] / rev[0] * 100, "净利率(本期)")
    add_pct(net[1] / rev[1] * 100, "净利率(上期)")
    add_pct(rel(gp[0], gp[1]), "毛利额同比")
    add_money(net[0] - net[1], "净利润变动额"); add_wan(net[0] - net[1], "净利润变动额")
    add_money(fin[0] - fin[1], "财务费用变动额"); add_wan(fin[0] - fin[1], "财务费用变动额")
    add_wan(fin[1])
    add_pct(rel(fin[0], fin[1]), "财务费用同比")
    rd = get(is_x, "研发费用")
    add_wan(rd[1]); add_money(rd[1])
    if inte[0] is not None:
        add_wan(inte[0], "利息费用"); add_wan(inte[1])
        add_pct(rel(inte[0], inte[1]), "利息费用同比")

    sell = get(is_x, "销售费用"); admin = get(is_x, "管理费用"); tax = get(is_x, "税金及附加")
    for nm, it in (("销售费用", sell), ("管理费用", admin), ("税金及附加", tax)):
        if it[0] is not None:
            add_wan(it[1])
        if it[0] is not None and rev[0]:
            add_pct(it[0] / rev[0] * 100, nm + "占收入比")
            # 同一数字常写成「每百元收入 X 元」，当作小数令牌登记
            ratio_set.add(round(it[0] / rev[0] * 100, 2))
            add_wan(it[0] - it[1], nm + "变动额")
    if fin[0] is not None and rev[0]:
        ratio_set.add(round(fin[0] / rev[0] * 100, 2))
    tot = abs(net[0] - net[1])
    if tot:
        for nm, v in (("财务费用", fin[0] - fin[1]), ("管理费用", admin[0] - admin[1]),
                      ("毛利", gp[1] - gp[0]), ("销售费用", sell[0] - sell[1]),
                      ("税金及附加", tax[0] - tax[1])):
            add_pct(v / tot * 100, nm + "对亏损变动贡献")

    # ---- 资产负债表派生 ----
    TA = get(bs_x, "资产总计"); TL = get(bs_x, "负债合计")
    RE = get(bs_x, "未分配利润"); CAP = get(bs_x, "实收资本")
    CA = get(bs_x, "流动资产合计"); CL = get(bs_x, "流动负债合计")
    AR = get(bs_x, "应收账款"); NT = get(bs_x, "应收票据"); AP = get(bs_x, "应付账款")
    INV = get(bs_x, "存货"); OP = get(bs_x, "其他应付款"); PRE = get(bs_x, "预收款项")
    EQ = (TA[0] - TL[0], TA[1] - TL[1])          # 直接重算，不依赖科目名

    add_pct(TL[0] / TA[0] * 100, "资产负债率(期末)")
    add_pct(TL[1] / TA[1] * 100, "资产负债率(年初)")
    ratio_set.add(round(CA[0] / CL[0], 2)); ratio_set.add(round(CA[1] / CL[1], 2))
    rows.append("  %-30s %.4f / %.4f" % ("流动比率(期末/年初)", CA[0] / CL[0], CA[1] / CL[1]))
    add_wan(TA[0] - TA[1], "资产总计增量")
    add_wan(TL[0] - TL[1], "负债合计增量")
    add_wan(EQ[0], "所有者权益(期末)"); add_wan(EQ[1], "所有者权益(年初)")
    add_wan(CA[0] - CA[1], "流动资产增量"); add_wan(CA[1] - CA[0], "非流动资产减量")
    add_wan(RE[0] - RE[1], "未分配利润变动")
    add_wan(CAP[0], "实收资本")
    add_money(AR[0] + NT[0], "应收款合计")
    add_wan(AR[0] + NT[0], "应收款合计")
    add_pct(rel(AR[0] + NT[0], AR[1] + NT[1]), "应收款合计较年初")
    if AR[0] != AR[1]:
        ratio_set.add(round(NT[0] / abs(AR[1] - AR[0]) * 100, 1))
        add_pct(NT[0] / abs(AR[1] - AR[0]) * 100, "票据新增/应收下降")
    combo = (INV[0] + AR[0] + NT[0], INV[1] + AR[1] + NT[1])
    add_money(combo[0], "存货+应收合计"); add_wan(combo[0])
    add_pct(rel(combo[0], combo[1]), "存货+应收较年初")
    add_wan(combo[0] - combo[1], "存货+应收增量")
    if OP[1]:
        add_pct(rel(OP[0], OP[1]), "其他应付款较年初")
    if PRE[0] is not None and CL[0]:
        add_pct(PRE[0] / CL[0] * 100, "预收款项占流动负债")
        add_wan(PRE[0], "预收款项")

    # ---- 勾稽自检：口径判定的直接证据 ----
    d_re = RE[0] - RE[1]
    rows.append("")
    rows.append("  【勾稽】未分配利润变动 %s 元 vs 利润表净利润 %s 元 → %s"
                % (money(d_re), money(net[0]),
                   "一致 ⇒ 利润表为「本年累计」口径" if abs(d_re - net[0]) < 0.01
                   else "不一致 ⇒ 必须重新判定口径，不要动笔！"))
    return money_set, wan_set, ratio_set, pct_set, rows


def docx_text(path):
    root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml").decode("utf-8"))
    return "\n".join("".join(t.text or "" for t in p.iter(W + "t")) for p in root.iter(W + "p"))


def near(v, s, tol=TOL):
    return any(abs(v - b) <= tol for b in s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", required=True)
    ap.add_argument("--is", dest="isx", required=True, help="利润表 xlsx")
    ap.add_argument("--bs", required=True, help="资产负债表 xlsx")
    ap.add_argument("--dump", action="store_true", help="打印全部可复算值")
    a = ap.parse_args()

    is_x = load_pairs(a.isx, 0, [1, 2])
    bs_x = load_pairs(a.bs, 0, [1, 2])
    # 资产负债表右侧（负债+所有者权益）与左栏同名科目不同，可直接合并
    for k, v in load_pairs(a.bs, 3, [4, 5]).items():
        bs_x.setdefault(k, {}).update(v)
    money_set, wan_set, ratio_set, pct_set, rows = build_universe(is_x, bs_x)

    if a.dump:
        print("=" * 74)
        print("可复算值明细")
        for r in rows:
            if r:
                print(r)
        print()

    text = docx_text(a.docx)
    money_plain = {x.lstrip("+-") for x in money_set}
    bad = []
    for m in re.finditer(r"([+-]?\d{1,3}(?:,\d{3})+\.\d{2})", text):
        if m.group(1).lstrip("+-") not in money_plain:
            bad.append(("金额", m.group(1)))
    for m in re.finditer(r"([+-]?\d+(?:\.\d+)?)\s*万元", text):
        v = float(m.group(1))
        if not (near(v, wan_set) or near(-v, wan_set)):
            bad.append(("万元", m.group(1) + " 万元"))
    for m in re.finditer(r"([+-]?\d+(?:\.\d+)?)\s*%", text):
        v = abs(float(m.group(1)))
        if not near(v, pct_set, 0.06):
            bad.append(("百分比", m.group(1) + "%"))
    for m in re.finditer(r"(?<![\d.,])(\d+\.\d{2})(?![\d,.%])(?!\s*[万元])", text):
        if float(m.group(1)) == 0:
            continue
        if not near(float(m.group(1)), ratio_set, 0.06):
            bad.append(("小数", m.group(1)))

    seen, uniq = set(), []
    for kind, tok in bad:
        if (kind, tok) not in seen:
            seen.add((kind, tok)); uniq.append((kind, tok))

    print("=" * 74)
    if not uniq:
        print("✓ 全文数字均可用原始 xlsx 复算出来")
    else:
        print("以下 %d 个数字无法从本次原始表复算，请人工回看：" % len(uniq))
        for kind, tok in uniq:
            print("   [%s] %s" % (kind, tok))
        print("\n提示：引用往期报告的数字会落在这里（属正常，确认来源即可）；"
              "其余每一个都可能是誊抄错或口径错。")


if __name__ == "__main__":
    main()
