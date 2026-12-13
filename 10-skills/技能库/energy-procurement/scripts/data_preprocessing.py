"""
储能数据预处理 · 参数化脚本模板
来源：骏洋纺织实战（2026-07-19）
用法：修改下方 CONFIG 区域的参数后直接运行
"""
import openpyxl, calendar, random, os
from datetime import datetime, timedelta
from collections import defaultdict

# ══════════════════════════════════════════════
# CONFIG — 每个项目改这里
# ══════════════════════════════════════════════
PROJECT_NAME = "骏洋纺织"
LOAD_FILE = r"D:\DSwork\骏洋纺织.xlsx"            # 客户负荷快照(15min)
GRID_FILE = r"D:\DSwork\骏洋光伏.xlsx"            # 月度电网用电量
PV_FILE = r"D:\DSwork\湖北骏洋_6000kWp光伏发电量.xlsx"  # PVmaster输出(小时级)
OUTPUT_DIR = r"D:\DSwork"

TARGET_MONTHLY_LOAD = 481749   # 目标月均负荷(kWh)，填0则自动从GRID_FILE计算
PV_CAPACITY_KWP = 6000        # 光伏装机量(kWp)，仅用于输出文件命名
NOISE_LEVEL = 0.022           # 高斯噪声标准差(0.022≈±6%)
RANDOM_SEED = 42              # 固定种子可复现
# ══════════════════════════════════════════════

random.seed(RANDOM_SEED)

def parse_load_template(filepath):
    """解析客户负荷快照→日负荷形状模板(kW)"""
    wb = openpyxl.load_workbook(filepath, data_only=True)
    r1, r2 = [], []
    for row in list(wb.active.iter_rows(min_row=2, values_only=True)):
        a = str(row[1]) if row[1] else ''
        tv = row[3]; pw = float(row[4]) if isinstance(row[4], (int, float)) else 0
        if not a or pw == 0 and not isinstance(row[4], (int, float)):
            continue
        if hasattr(tv, 'hour'): m = tv.hour * 60 + tv.minute
        elif isinstance(tv, (int, float)): m = int((tv - int(tv)) * 1440 + 0.5)
        else: continue
        (r2 if '2701' in a else r1).append((m, pw))
    tp = sorted(set(m for m, _ in r1 + r2))
    d1, d2 = dict(r1), dict(r2)
    return tp, [d1.get(m, 0) + d2.get(m, 0) for m in tp]

def parse_monthly_grid(filepath):
    """解析月度电网用电量→{月份: kWh}"""
    wb = openpyxl.load_workbook(filepath, data_only=True)
    monthly = {}
    in_y25 = False
    for row in wb.active.iter_rows(min_row=4, values_only=True):
        s, g = row[0], row[2]
        if isinstance(s, str) and '月份' in str(s):
            if in_y25: break
            in_y25 = True; continue
        if not in_y25 or not isinstance(s, (int, float)): continue
        d = datetime(1899, 12, 30) + timedelta(days=int(s))
        monthly[d.month] = float(g) if g is not None and str(g).strip() != '' else 0
    return monthly

def parse_pv_hourly(filepath):
    """解析PVmaster小时级发电量→{小时键: kWh}"""
    wb = openpyxl.load_workbook(filepath, data_only=True)
    pv = {}
    for row in wb.active.iter_rows(min_row=2, values_only=True):
        pv[row[0]] = float(row[1]) if row[1] else 0
    return pv

def generate_load_curve(tp, tmpl, monthly_kwh, year=2025):
    """生成全年15分钟负荷曲线"""
    out = []
    for mo in range(1, 13):
        days = calendar.monthrange(year, mo)[1]
        mk = monthly_kwh.get(mo, 0)
        if mk <= 0: continue
        cvs = []
        for day in range(1, days + 1):
            cv = []
            for i, p in enumerate(tmpl):
                si = i
                if 5 <= mo <= 9: si = max(0, i - 1)
                elif mo in (11, 12, 1, 2): si = min(len(tmpl) - 1, i + 1)
                bp = tmpl[si] * 0.6 + (tmpl[max(0, i - 1)] + tmpl[min(len(tmpl) - 1, i + 1)]) * 0.2
                ns = 1 + random.gauss(0, NOISE_LEVEL)
                ns = max(0.94, min(1.06, ns))
                cv.append(bp * ns)
            cvs.append(cv)
        rkw = sum(sum(p * 0.25 for p in c) for c in cvs)
        sc = mk / rkw if rkw > 0 else 1
        for day, cv in enumerate(cvs, 1):
            dt = datetime(year, mo, day)
            for i, p in enumerate(cv):
                t = dt + timedelta(minutes=tp[i])
                out.append((t, p * sc))
    return out

def generate_pv_curve(pv_raw, year=2025):
    """生成全年小时级PV曲线(月均额度)"""
    total = sum(pv_raw.values())
    monthly_avg = round(total / 12)

    mtpl = defaultdict(lambda: defaultdict(float))
    mtpl_c = defaultdict(lambda: defaultdict(int))
    mtpl_d = defaultdict(set)
    for hk, kwh in pv_raw.items():
        m = int(hk[:2]); d = int(hk[3:5]); h = int(hk[6:8])
        mtpl[m][h] += kwh; mtpl_c[m][h] += 1; mtpl_d[m].add(d)

    out = []
    for mo in range(1, 13):
        nd = len(mtpl_d[mo])
        pvh = {}
        tpl_daily = sum(mtpl[mo][h] / mtpl_c[mo][h] for h in range(24) if mtpl_c[mo][h] > 0)
        for h in range(24):
            if mtpl_c[mo][h] > 0:
                pvh[h] = mtpl[mo][h] / mtpl_c[mo][h] * monthly_avg / nd / tpl_daily
            else:
                pvh[h] = 0
        for d in sorted(mtpl_d[mo]):
            for h in range(24):
                dt = datetime(year, mo, d, h, 0)
                out.append((dt, pvh[h]))
    return out

def fuse_net_load(load_curve, pv_curve):
    """融合负荷与PV→净负荷"""
    pv_map = {}
    for dt, kw in pv_curve:
        pv_map[dt.strftime('%Y-%m-%d %H:00')] = kw

    out = []
    for dt, load_kw in load_curve:
        hour_key = dt.strftime('%Y-%m-%d %H:00')
        pv_kw = pv_map.get(hour_key, 0)
        out.append((dt, load_kw - pv_kw))
    return out

def save_curve(data, filepath, columns):
    """保存曲线到Excel"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(columns)
    for row in data:
        ws.append([row[0].strftime('%Y-%m-%d %H:%M'), round(row[1], 1)])
    ws.column_dimensions['A'].width = 18
    ws.column_dimensions['B'].width = 14
    wb.save(filepath)
    return filepath

# ════════════════════ 主流程 ════════════════════
if __name__ == '__main__':
    print(f"=== {PROJECT_NAME} 储能数据预处理 ===")

    # 1. 负荷
    print("1/4 解析负荷快照...")
    tp, tmpl = parse_load_template(LOAD_FILE)
    tkwh = sum(p * 0.25 for p in tmpl)
    print(f"   日负荷模板: {len(tmpl)}点 {tkwh:.0f}kWh")

    # 2. 电网
    print("2/4 解析月度电网数据...")
    monthly = parse_monthly_grid(GRID_FILE)
    if TARGET_MONTHLY_LOAD > 0:
        # 统一月均
        monthly = {m: TARGET_MONTHLY_LOAD for m in range(1, 13)}
    total_load = sum(monthly.values())
    print(f"   年总负荷: {total_load:,.0f}kWh ({len(monthly)}个月)")

    # 3. PV
    print("3/4 解析PV发电数据...")
    pv_raw = parse_pv_hourly(PV_FILE)
    pv_curve = generate_pv_curve(pv_raw)
    total_pv = sum(kw for _, kw in pv_curve)
    print(f"   年总PV: {total_pv:,.0f}kWh ({PV_CAPACITY_KWP}kWp)")

    # 4. 生成负荷曲线
    print("4/4 生成全年负荷+净负荷...")
    load_curve = generate_load_curve(tp, tmpl, monthly)
    net_curve = fuse_net_load(load_curve, pv_curve)

    # 输出
    load_file = save_curve(load_curve, os.path.join(OUTPUT_DIR, f"{PROJECT_NAME}_全年负荷曲线.xlsx"), ['datetime', 'load_kw'])
    pv_file = save_curve(pv_curve, os.path.join(OUTPUT_DIR, f"{PROJECT_NAME}_{PV_CAPACITY_KWP}kWp_PV曲线.xlsx"), ['datetime', 'pv_kw'])
    net_file = save_curve(net_curve, os.path.join(OUTPUT_DIR, f"{PROJECT_NAME}_净负荷曲线_{PV_CAPACITY_KWP}kWp.xlsx"), ['datetime', 'net_load_kw'])

    # 统计
    pos = sum(1 for _, v in net_curve if v > 0)
    neg = sum(1 for _, v in net_curve if v < 0)
    tpos = sum(v * 0.25 for _, v in net_curve if v > 0)
    tneg = sum(abs(v) * 0.25 for _, v in net_curve if v < 0)

    print(f"\n✅ 输出:")
    print(f"   {load_file}")
    print(f"   {pv_file}")
    print(f"   {net_file}")
    print(f"\n📊 统计:")
    print(f"   负荷: {total_load:,.0f} kWh | PV: {total_pv:,.0f} kWh | 覆盖率: {total_pv/total_load*100:.1f}%")
    print(f"   取电: {pos}点 {tpos:,.0f}kWh | 返送: {neg}点 {tneg:,.0f}kWh")
