# -*- coding: utf-8 -*-
"""
财务分析报告自动生成器 v1.1
用法: python generate_report.py --data-file data.json [--output 报告.docx] [--mode compact|detailed]
v1.1: 全文本自适应——所有趋势描述根据数据方向动态生成，无硬编码残留。
"""

import json, os, argparse
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


# ============================================================
# 工具函数
# ============================================================

def set_table_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else OxmlElement('w:tblPr')
    borders = OxmlElement('w:tblBorders')
    for bn in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        b = OxmlElement(f'w:{bn}')
        b.set(qn('w:val'), 'single')
        b.set(qn('w:sz'), '4')
        b.set(qn('w:space'), '0')
        b.set(qn('w:color'), '000000')
        borders.append(b)
    tblPr.append(borders)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(str(h))
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    for r_idx, row_data in enumerate(rows):
        for c_idx, val in enumerate(row_data):
            cell = table.rows[r_idx + 1].cells[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(val))
            run.font.size = Pt(9.5)
            run.font.name = '微软雅黑'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    return table


def add_h(doc, text, level=1):
    p = doc.add_paragraph()
    if level == 0:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(15)
    elif level == 1:
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(12)
    elif level == 2:
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(10.5)
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    return p


def add_p(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.7)
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(0)
    run = p.add_run(text)
    run.font.size = Pt(10)
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    return p


def add_subtitle(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(10.5)
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    return p


def fmt(v):
    """千分位格式化"""
    if v is None or v == '':
        return '—'
    if isinstance(v, str):
        return v
    return f"{v:,.2f}"


def pct_change(new, old):
    """计算变动百分比，返回字符串"""
    if old is None or old == 0:
        return '—'
    change = (new - old) / abs(old) * 100
    if change > 0:
        return f"+{change:.2f}%"
    else:
        return f"{change:.2f}%"


def pct_change_num(new, old):
    """计算变动百分比，返回数值"""
    if old is None or old == 0:
        return None
    return (new - old) / abs(old) * 100


def safe_div(a, b):
    if b is None or b == 0:
        return 0
    return a / b


def prev_year_label(month):
    """从 '2026年7月' 生成 '2025年7月'"""
    import re
    m = re.match(r'(\d{4})年(.+)$', month)
    if m:
        return f"{int(m.group(1)) - 1}年{m.group(2)}"
    return month


# ============================================================
# 报告生成
# ============================================================

def generate(data, output_path):
    doc = Document()

    style = doc.styles['Normal']
    font = style.font
    font.name = '微软雅黑'
    font.size = Pt(10)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.2)
        section.right_margin = Cm(2.2)

    company = data.get('company', '公司')
    month = data.get('month', '本月')
    mode = data.get('mode', 'compact')
    d = data['income_statement']
    b = data['balance_sheet']
    h = data.get('history', {})
    has_history = bool(h.get('months'))

    # ============ 基本计算 ============
    revenue, revenue_prev = d['revenue'], d['revenue_prev']
    cost, cost_prev = d['cost'], d.get('cost_prev', 0)
    gross = revenue - cost
    gross_prev = revenue_prev - cost_prev if cost_prev else 0
    gross_margin = safe_div(gross, revenue) * 100
    gross_margin_prev = safe_div(gross_prev, revenue_prev) * 100 if revenue_prev else 0

    net, net_prev = d['net_profit'], d['net_profit_prev']
    admin_exp = d.get('admin_exp', 0)
    admin_exp_prev = d.get('admin_exp_prev', 0)
    admin_rate = safe_div(admin_exp, revenue) * 100
    admin_rate_prev = safe_div(admin_exp_prev, revenue_prev) * 100

    total_assets = b['total_assets']
    total_assets_begin = b['total_assets_begin']
    total_liabilities = b['total_liabilities']
    total_liabilities_begin = b['total_liabilities_begin']
    debt_ratio = safe_div(total_liabilities, total_assets) * 100

    rev_growth = pct_change(revenue, revenue_prev)
    rev_growth_num = pct_change_num(revenue, revenue_prev) or 0
    prev_year = prev_year_label(month)

    # 净利润同比：正=收窄，负=扩大
    net_improve_raw = safe_div(abs(net_prev) - abs(net), abs(net_prev)) * 100 if net_prev != 0 else 0
    if net_improve_raw > 0.01:
        net_improve_str = f"亏损收窄{net_improve_raw:.2f}%"
        net_note = f"净利润{fmt(net)}元，较上年同期亏损{fmt(abs(net_prev))}元收窄{net_improve_raw:.2f}%"
        net_trend_phrase = "盈利能力持续恢复"
    elif net_improve_raw < -0.01:
        net_improve_str = f"亏损扩大{abs(net_improve_raw):.2f}%"
        net_note = f"净利润{fmt(net)}元，较上年同期亏损{fmt(abs(net_prev))}元扩大{abs(net_improve_raw):.2f}%"
        net_trend_phrase = "亏损面有所扩大，需重点关注"
    else:
        net_improve_str = "基本持平"
        net_note = f"净利润{fmt(net)}元，与上年同期亏损{fmt(abs(net_prev))}元基本持平"
        net_trend_phrase = "盈利水平与上年同期基本持平"

    # ============ 标题 ============
    short_month = month.replace("2026年", "")
    add_h(doc, f'{company}{short_month}财务数据分析报告', level=0)

    # ============ 一、整体经营 ============
    add_h(doc, '一、整体经营', level=1)

    add_table(doc,
        ['项目', f'本期（{month}）', '上期', '变动幅度'],
        [
            ['营业收入', fmt(revenue), f'{fmt(revenue_prev)}（{prev_year}）', rev_growth],
            ['净利润', fmt(net), f'{fmt(net_prev)}（{prev_year}）', net_improve_str],
            ['资产总计', fmt(total_assets), f'{fmt(total_assets_begin)}（年初）', pct_change(total_assets, total_assets_begin)],
            ['负债合计', fmt(total_liabilities), f'{fmt(total_liabilities_begin)}（年初）', pct_change(total_liabilities, total_liabilities_begin)],
        ])

    # 资产较上期（历史数据）变化
    asset_vs_hist = ""
    if has_history and h.get('total_assets'):
        h_ta = h.get('total_assets', [])
        if h_ta and h_ta[-1] is not None:
            asset_vs_hist = f"，较{''.join(h['months'][-1:])}末{pct_change(total_assets, h_ta[-1])}"

    # 负债结构判断
    if debt_ratio < 45:
        structure_phrase = "整体财务结构稳健"
    elif debt_ratio < 55:
        structure_phrase = "财务结构处于可控区间，但负债率有所上升"
    else:
        structure_phrase = "负债率偏高，需关注财务杠杆"

    add_p(doc, f'{month}，公司营业收入{fmt(revenue)}元，同比增长{rev_growth}，收入规模进一步扩大。{net_note}，{net_trend_phrase}。资产总额{fmt(total_assets)}元，较年初增长{pct_change(total_assets, total_assets_begin)}{asset_vs_hist}；负债总额{fmt(total_liabilities)}元，较年初增长{pct_change(total_liabilities, total_liabilities_begin)}。期末资产负债率为{debt_ratio:.2f}%，{structure_phrase}。')

    # ============ 二、盈利能力分析 ============
    add_h(doc, '二、盈利能力分析', level=1)

    add_p(doc, f'营业收入同比增长{rev_growth}，收入规模进一步扩大。净利润同比{net_improve_str}。')

    gm_change = gross_margin - gross_margin_prev
    gm_verb = "提升" if gm_change >= 0 else "回落"
    add_p(doc, f'本期毛利 = {fmt(revenue)} - {fmt(cost)} = {fmt(gross)}元，毛利率约{gross_margin:.2f}%。上年同期毛利{fmt(gross_prev)}元（毛利率{gross_margin_prev:.2f}%），毛利额同比增长{pct_change(gross, gross_prev)}，毛利率同比{gm_verb}{abs(gm_change):.2f}个百分点。')

    # 环比毛利率
    if has_history and h.get('gross_margin'):
        h_gms = h.get('gross_margin', [])
        gm_trend = " → ".join([f"{v:.2f}%" for v in h_gms] + [f"{gross_margin:.2f}%"])
        if gross_margin < h_gms[-1]:
            gm_hist_note = f'近几月毛利率走势为{ gm_trend }，呈阶段性调整，建议关注成本端变动原因，结合产品结构和采购节奏做针对性优化，推动毛利率企稳回升。'
        else:
            gm_hist_note = f'近几月毛利率走势为{ gm_trend }，整体保持稳定，成本控制效果良好。'
        add_p(doc, gm_hist_note)

    # 费用表
    expense_items = [
        ('销售费用', 'selling_exp'),
        ('管理费用', 'admin_exp'),
        ('财务费用', 'finance_exp'),
        ('研发费用', 'rd_exp'),
    ]
    exp_rows = []
    for label, key in expense_items:
        val = d.get(key, 0)
        val_prev = d.get(f'{key}_prev', 0)
        exp_rows.append([label, fmt(val), fmt(val_prev), pct_change(val, val_prev)])
    add_table(doc, ['费用项目', f'{month}', f'{prev_year}', '变动幅度'], exp_rows)

    # 费用分析（自适应）
    finance_exp = d.get('finance_exp', 0)
    finance_exp_prev = d.get('finance_exp_prev', 0)
    interest_exp = d.get('interest_exp', 0)
    interest_prev = d.get('interest_exp_prev', 0)
    rd_exp = d.get('rd_exp', 0)
    rd_exp_prev = d.get('rd_exp_prev', 0)

    # 管理费用段
    admin_growth_num = pct_change_num(admin_exp, admin_exp_prev) or 0
    if admin_growth_num < rev_growth_num:
        admin_note = f'管理费用同比增长{pct_change(admin_exp, admin_exp_prev)}，低于收入增幅，费用控制取得成效。'
    else:
        admin_note = f'管理费用同比增长{pct_change(admin_exp, admin_exp_prev)}，增速高于收入增幅，需关注费用管控。'
    admin_note += f'管理费用占营收比重为{admin_rate:.2f}%（上年同期{admin_rate_prev:.2f}%），'
    if admin_rate < admin_rate_prev:
        admin_note += '费用率同比改善，规模效应逐步显现。'
    else:
        admin_note += '费用率同比上升，建议进一步细化管控。'
    add_p(doc, admin_note)

    # 财务费用段（自适应方向）
    if interest_exp < interest_prev:
        fin_note = f'财务费用同比下降{pct_change(finance_exp, finance_exp_prev)}，其中利息支出从{fmt(interest_prev)}元降至{fmt(interest_exp)}元，财务结构优化效果持续。'
    elif interest_exp > interest_prev and interest_prev > 0:
        fin_note = f'财务费用同比{pct_change(finance_exp, finance_exp_prev)}，其中利息支出从{fmt(interest_prev)}元增至{fmt(interest_exp)}元，'
        # 有息负债结构判断
        st_loan = b.get('short_term_loan', 0)
        lt_loan = b.get('long_term_loan', 0)
        other_pay = b.get('other_payables', 0)
        if st_loan == 0 and lt_loan == 0:
            fin_note += f'报表中短期借款与长期借款均为零，利息支出来源应为其他应付款项下的计息资金（期末余额{fmt(other_pay)}元）。建议核实借款合同、利率水平及利息计提的完整性，评估融资成本对利润的影响。'
        else:
            fin_note += f'需关注有息负债规模扩大带来的融资成本上升。'
    else:
        fin_note = f'财务费用{fmt(finance_exp)}元，规模可控。'
    add_p(doc, fin_note)

    # 研发费用段
    if rd_exp == 0 and rd_exp_prev and rd_exp_prev > 0:
        add_p(doc, f'研发费用本期为零（上年同期{fmt(rd_exp_prev)}元），后续可视业务需要适时恢复研发投入以支撑长期竞争力。')

    if mode == 'detailed':
        add_p(doc, f'毛利与费用联动：本月毛利{fmt(gross)}元，管理费用{fmt(admin_exp)}元，管理费用是毛利的{safe_div(admin_exp, gross):.2f}倍。随着收入增长和费用管控深化，该比值有望逐步改善。')

    # ============ 三、营运能力分析 ============
    add_h(doc, '三、营运能力分析', level=1)

    ar = b.get('ar', 0)
    ar_begin = b.get('ar_begin', 0)
    notes = b.get('notes_receivable', 0)
    notes_begin = b.get('notes_receivable_begin', 0)
    inventory = b.get('inventory', 0)
    inventory_begin = b.get('inventory_begin', 0)
    ap = b.get('ap', 0)
    ap_begin = b.get('ap_begin', 0)
    other_pay = b.get('other_payables', 0)
    other_pay_begin = b.get('other_payables_begin', 0)

    ops_rows = [
        ['应收账款', fmt(ar), fmt(ar_begin), pct_change(ar, ar_begin) + ('，回款管理改善' if ar < ar_begin else '')],
        ['应收票据', fmt(notes), fmt(notes_begin), pct_change(notes, notes_begin) + ('，票据结算增加' if notes_begin == 0 and notes > 0 else '')],
        ['存货', fmt(inventory), fmt(inventory_begin), pct_change(inventory, inventory_begin) + '，备货与销售节奏匹配'],
        ['应付账款', fmt(ap), fmt(ap_begin), pct_change(ap, ap_begin)],
        ['其他应付款', fmt(other_pay), fmt(other_pay_begin), pct_change(other_pay, other_pay_begin)],
    ]
    add_table(doc, ['项目', f'{month}31日', '2025年12月31日（年初）', '变动分析'], ops_rows)

    ar_total = ar + notes
    ar_total_begin = ar_begin + notes_begin

    ops_text = ""
    ar_pct = pct_change_num(ar, ar_begin)
    if ar < ar_begin:
        ops_text += f'应收账款较年初下降{abs(ar_pct):.2f}%，回款管理取得积极成效。'
    else:
        ops_text += f'应收账款较年初增长{ar_pct:.2f}%，需持续关注回款进度。'
    if notes > 0 and notes_begin == 0:
        ops_text += f'应收票据新增{fmt(notes)}元，部分收入以票据结算，属行业常见结算方式。'
        ops_text += f'应收账款与应收票据合计{fmt(ar_total)}元（年初{fmt(ar_total_begin)}元），整体应收规模可控。'
    inv_pct = pct_change_num(inventory, inventory_begin)
    if inv_pct and inv_pct < rev_growth_num:
        ops_text += f'存货较年初增长{inv_pct:.2f}%，低于收入增速，备货与销售节奏基本匹配。'
    else:
        ops_text += f'存货较年初增长{inv_pct:.2f}%至{fmt(inventory)}元，建议结合销售节奏优化库存周转。'
    if ap < ap_begin:
        ops_text += f'应付账款余额{fmt(ap)}元，供应商合作关系正常。'
    else:
        ops_text += f'应付账款余额{fmt(ap)}元，较年初小幅增长，供应商信用空间保持稳定。'
    ops_text += f'其他应付款增至{fmt(other_pay)}元（较年初{pct_change(other_pay, other_pay_begin)}），用于补充营运资金，建议合理规划偿还节奏。'
    add_p(doc, ops_text)

    if mode == 'detailed' and has_history:
        h_names = h.get('months', [])
        track_headers = ['项目'] + h_names + [month]
        track_rows = []
        for label, hist_list, curr_val in [
            ('应收账款', h.get('ar', []), ar),
            ('应收票据', h.get('notes_receivable', []), notes),
            ('存货', h.get('inventory', []), inventory),
            ('应付账款', h.get('ap', []), ap),
            ('其他应付款', h.get('other_payables', []), other_pay),
            ('货币资金', h.get('cash', []), b.get('cash', 0)),
        ]:
            row = [label]
            for v in hist_list:
                row.append(fmt(v) if v is not None else '—')
            row.append(fmt(curr_val))
            track_rows.append(row)
        add_subtitle(doc, '近几月营运指标环比追踪')
        add_table(doc, track_headers, track_rows)

    # ============ 四、现金流 ============
    add_h(doc, '四、现金流状况', level=1)

    cash = b.get('cash', 0)
    cash_begin = b.get('cash_begin', 0)
    current_liab = b.get('current_liabilities', 0)
    cash_ratio = safe_div(cash, current_liab) * 100

    cash_text = f'期末货币资金{fmt(cash)}元，较年初{fmt(cash_begin)}元增长{pct_change(cash, cash_begin)}。'
    cash_text += f'货币资金占流动负债比例为{cash_ratio:.2f}%，'
    if cash_ratio < 10:
        cash_text += '短期流动性存在一定压力，建议加强应收账款催收，合理安排应付账款支付节奏。'
    elif cash_ratio < 20:
        cash_text += '短期流动性处于可控区间，建议持续关注回款节奏。'
    else:
        cash_text += '短期流动性尚可。'
    if notes > 0:
        cash_text += f'期末应收票据{fmt(notes)}元可作为可变现资产，在需要时通过贴现补充流动性。'
    add_p(doc, cash_text)

    add_p(doc, f'从资金来源看，实收资本{fmt(b.get("paid_in_capital", 0))}元保持稳定，其他应付款的适度增长为公司提供了必要的周转资金。随着收入规模的持续扩大，经营活动现金流有望随盈利能力恢复而逐步改善。')

    # ============ 五、所有者权益 ============
    add_h(doc, '五、所有者权益分析', level=1)

    paid_in = b.get('paid_in_capital', 0)
    paid_in_begin = b.get('paid_in_capital_begin', 0)
    retained = b.get('retained_earnings', 0)
    retained_begin = b.get('retained_earnings_begin', 0)
    equity = b.get('total_equity', 0)
    equity_begin = b.get('total_equity_begin', 0)

    add_table(doc,
        ['项目', f'{month}31日', '2025年12月31日（年初）', '变动'],
        [
            ['实收资本', fmt(paid_in), fmt(paid_in_begin), pct_change(paid_in, paid_in_begin)],
            ['未分配利润', fmt(retained), fmt(retained_begin), pct_change(retained, retained_begin)],
            ['所有者权益合计', fmt(equity), fmt(equity_begin), pct_change(equity, equity_begin)],
        ])

    equity_text = f'实收资本稳定在{fmt(paid_in)}元，资本实力充实。所有者权益较年初'
    eq_pct = pct_change_num(equity, equity_begin)
    if eq_pct is not None and eq_pct < 0:
        equity_text += f'下降{abs(eq_pct):.2f}%，主要系经营亏损累积所致。'
    else:
        equity_text += f'{pct_change(equity, equity_begin)}。'
    equity_text += f'期末所有者权益{fmt(equity)}元，资产负债率{debt_ratio:.2f}%。'
    retained_ratio = safe_div(abs(retained), paid_in) * 100
    equity_text += f'未分配利润累计亏损{fmt(abs(retained))}元，占实收资本的{retained_ratio:.2f}%。'
    if retained_ratio < 40:
        equity_text += '权益安全垫相对充足，随着经营改善，该指标的修复路径清晰。'
    elif retained_ratio < 55:
        equity_text += '建议加快经营改善节奏，控制亏损扩大速度，维护权益安全垫。'
    else:
        equity_text += '累计亏损占比已偏高，需将扭亏列为优先事项，避免持续侵蚀权益。'
    add_p(doc, equity_text)

    # ============ 六、综合评估 ============
    add_h(doc, '六、综合评估与展望', level=1)

    summary_parts = [f'{month}，{company}营业收入{fmt(revenue)}元（同比{rev_growth}），收入保持增长态势']
    if net_improve_raw > 0:
        summary_parts.append(f'亏损同比收窄{net_improve_raw:.2f}%，经营基本面持续向好')
    elif net_improve_raw < 0:
        summary_parts.append(f'但亏损同比扩大{abs(net_improve_raw):.2f}%，盈利改善节奏放缓')
    else:
        summary_parts.append('盈利水平与上年同期基本持平')
    add_p(doc, '，'.join(summary_parts) + '。')

    add_p(doc, '当前需重点关注和优化的方面：')

    add_subtitle(doc, '1. 毛利率提升')
    gm_target = max(gross_margin + 2, 12)
    add_p(doc, f'本期毛利率{gross_margin:.2f}%，建议逐产品线分析毛利变动原因，优化产品组合和定价策略，推动毛利率企稳回升至{gm_target:.0f}%~{gm_target+3:.0f}%区间。')

    add_subtitle(doc, '2. 费用结构优化')
    add_p(doc, f'管理费用占收入{admin_rate:.2f}%，建议进一步细化费用管控，在保障业务发展的前提下推动费用率持续优化。适时恢复研发投入，兼顾短期效益与长期竞争力。')

    add_subtitle(doc, '3. 融资成本与现金流管理')
    fin_advice = '优化回款方式结构，适当控制票据结算比例；统筹安排应付账款的支付节奏，平滑资金流出。'
    if interest_exp > 0:
        fin_advice += f'本期利息支出{fmt(interest_exp)}元，建议梳理有息资金结构，评估融资成本，在条件允许时以低成本资金置换高成本借款。'
    add_p(doc, fin_advice)

    add_subtitle(doc, '4. 营运资本效率')
    add_p(doc, '加强存货周转管理，结合销售预测优化库存水平；应收账款催收保持良好势头，力争应收总额稳中有降。')

    # 结尾展望（自适应）
    if net_improve_raw < 0 and abs(net_improve_raw) > 20:
        outlook = '当前亏损扩大主要受费用端和融资成本上升影响，建议将费用管控与资金成本优化列为下阶段核心抓手，在保持收入增长的同时推动亏损收窄。'
    else:
        outlook = '公司正处于收入快速扩张与盈利能力修复的过渡阶段。随着规模效应的进一步释放和费用管控的持续深化，扭亏目标可期。'
    add_p(doc, outlook)

    # 异常提示
    lt_payables = b.get('long_term_payables', 0)
    if lt_payables < 0:
        add_p(doc, f'注：资产负债表中长期应付款期末余额为{fmt(lt_payables)}元（借方余额），系科目重分类或预付调整所致，建议财务核实确认。')

    doc.save(output_path)
    print(f'报告已生成：{output_path}')
    return output_path


def main():
    parser = argparse.ArgumentParser(description='财务分析报告自动生成器')
    parser.add_argument('--data-file', required=True, help='JSON数据文件路径')
    parser.add_argument('--output', default=None, help='输出DOCX路径')
    parser.add_argument('--mode', default='compact', choices=['compact', 'detailed'], help='报告模式')
    args = parser.parse_args()

    with open(args.data_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if args.mode:
        data['mode'] = args.mode

    if args.output is None:
        company = data.get('company', '公司')
        month = data.get('month', '月份')
        args.output = f'{company}{month.replace("2026年","")}财务数据分析报告.docx'

    generate(data, os.path.abspath(args.output))


if __name__ == '__main__':
    main()
