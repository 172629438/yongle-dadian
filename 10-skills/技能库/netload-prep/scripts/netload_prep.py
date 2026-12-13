#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
netload_prep.py — 光储项目数据准备：源数据体检 → 粒度归一 → 净负荷计算 → 风险识别

设计原则：
  1) 先体检，后动手。结构/口径/年度不明，先打报告，不猜。
  2) 自动识别结构（工作表/表头/列/粒度/时间格式），但把识别结果全部打印供核对。
  3) 能量守恒优先。粒度归一不做「凭空造电」的变换，逐日电量可校验为 0 偏差。
  4) 长数字标识一律按文本处理（21 位电能表资产号走一遍浮点就永久失真）。

用法：
  python netload_prep.py --load 负荷.xlsx --pv 光伏.xlsx --out-dir ./out --project 秦皇岛佳盟
  python netload_prep.py --load 负荷.xlsx --inspect              # 只体检，不出文件
  python netload_prep.py --load 负荷.xlsx --pv 光伏.xlsx --method step   # 阶梯保持口径
"""
from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime

import numpy as np
import pandas as pd

NOMINAL_YEAR = 2001  # 非闰年，作为「无年份数据」的挂靠年，规避 02-29 陷阱

# ------------------------------------------------------------------ 关键词
KW_TIME = ('时间', '时刻', 'time')
KW_DATE = ('日期', 'date')
KW_ACTIVE = ('总有功功率', '有功功率', '正向有功', '功率')
KW_ENERGY = ('发电量', '电量', '电度', 'kwh')
KW_EXCLUDE = ('无功', '功率因数', '互感器', '倍率', '电压', '电流', '频率')

FMT_WITH_YEAR = ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y/%m/%d %H:%M:%S',
                 '%Y/%m/%d %H:%M', '%Y%m%d%H%M%S', '%Y-%m-%d', '%Y/%m/%d')
# 无年份文本 → 前缀名义年后用带年份格式解析，避免 "无年份解析" 歧义与闰日陷阱
FMT_NO_YEAR = (('%m-%d %H:%M:%S', '%Y-%m-%d %H:%M:%S', '-'),
               ('%m-%d %H:%M', '%Y-%m-%d %H:%M', '-'),
               ('%m/%d %H:%M:%S', '%Y/%m/%d %H:%M:%S', '-'),
               ('%m/%d %H:%M', '%Y/%m/%d %H:%M', '-'),
               ('%m-%d', '%Y-%m-%d', '-'),
               ('%m/%d', '%Y/%m/%d', '-'),
               ('%m月%d日 %H:%M', '%Y年%m月%d日 %H:%M', ''))


def log(msg=''):
    print(msg, flush=True)


def head(title):
    log('')
    log('=' * 74)
    log(title)
    log('=' * 74)


# ================================================================== 结构识别
def read_raw(path, sheet=None):
    xl = pd.ExcelFile(path)
    sheet = sheet or xl.sheet_names[0]
    if sheet not in xl.sheet_names:
        raise SystemExit(f'工作表 {sheet!r} 不存在，可选：{xl.sheet_names}')
    # dtype=object：所有单元格按原样取回，长数字标识不被转成浮点
    raw = pd.read_excel(path, sheet_name=sheet, header=None, dtype=object)
    return raw, sheet


def _m(name, kws):
    s = str(name).lower()
    return any(k.lower() in s for k in kws)


def _cells(row):
    return [c for c in row if c is not None and not (isinstance(c, float) and np.isnan(c))]


def find_header(raw, max_scan=12):
    """定位表头行。返回 (起, 止)；两行式表头（分组行 + 字段行）返回不同值。"""
    start = None
    for i in range(min(max_scan, len(raw))):
        cs = _cells(raw.iloc[i])
        if len(cs) < 2:
            continue
        kw = sum(1 for c in cs if _m(c, KW_TIME + KW_DATE + KW_ACTIVE + KW_ENERGY))
        if kw >= max(2, int(np.ceil(len(cs) * 0.5))):
            start = i
            break
    if start is None:
        return None, None
    end = start
    for i in range(start + 1, min(start + 4, len(raw))):
        cs = _cells(raw.iloc[i])
        if len(cs) < 2:
            break
        kw = sum(1 for c in cs if _m(c, KW_TIME + KW_DATE + KW_ACTIVE + KW_ENERGY))
        if kw >= max(2, int(np.ceil(len(cs) * 0.5))):
            end = i
        else:
            break
    return start, end


def build_frame(raw, h0, h1):
    names = []
    for j in range(raw.shape[1]):
        nm = None
        for i in range(h1, h0 - 1, -1):
            v = raw.iat[i, j]
            if v is not None and not (isinstance(v, float) and np.isnan(v)) and str(v).strip():
                nm = str(v).strip()
                break
        names.append(nm or f'col{j}')
    seen, cols = {}, []
    for nm in names:
        seen[nm] = seen.get(nm, 0) + 1
        cols.append(nm if seen[nm] == 1 else f'{nm}_{seen[nm]}')
    df = raw.iloc[h1 + 1:].copy()
    df.columns = cols
    return df.dropna(how='all').reset_index(drop=True)


def pick_col(cols, prefer, avoid=()):
    for group in prefer:
        for c in cols:
            if _m(c, group) and not _m(c, KW_EXCLUDE) and c not in avoid:
                return c
    return None


def numify(s):
    txt = (s.astype(str).str.replace(',', '', regex=False).str.replace('－', '-', regex=False)
           .str.strip())
    return pd.to_numeric(txt.replace({'': None, 'nan': None, 'None': None, '--': None, '/': None}),
                         errors='coerce')


# ================================================================== 时间解析
def _has_year(s):
    return bool(re.search(r'(19|20)\d{2}', str(s)))


def parse_dt(s):
    txt = s.astype(str).str.strip()
    probe = txt[(txt != '') & (txt.str.lower() != 'nan')]
    if probe.empty:
        return None, False
    with_year = _has_year(probe.iloc[0])
    if with_year:
        for f in FMT_WITH_YEAR:
            out = pd.to_datetime(s, format=f, errors='coerce')
            if out.notna().mean() > 0.9:
                return out, True
    else:
        for f_old, f_new, sep in FMT_NO_YEAR:
            src = (txt.map(lambda v: f'{NOMINAL_YEAR}' + sep + str(v))
                   if sep else txt.map(lambda v: f'{NOMINAL_YEAR}年' + str(v)))
            out = pd.to_datetime(src, format=f_new, errors='coerce')
            if out.notna().mean() > 0.9:
                return out, False
    out = pd.to_datetime(s, errors='coerce', format='mixed')
    if out.notna().mean() > 0.5:
        return out, with_year
    return None, with_year


def resolve_datetimes(df, cols, over_time=None, over_date=None):
    """→ (datetime 序列, 是否带年份, 日期列名, 时间列名)"""
    tcol = over_time or pick_col(cols, [KW_TIME])
    dcol = over_date or pick_col(cols, [KW_DATE])
    if dcol and tcol and dcol != tcol:
        d, _ = parse_dt(df[dcol])
        if d is None:
            raise SystemExit(f'日期列 {dcol!r} 解析失败')
        tv = df[tcol].astype(str).str.strip()
        tof = pd.to_datetime(tv, format='%H:%M:%S', errors='coerce')
        tof = tof.fillna(pd.to_datetime(tv, format='%H:%M', errors='coerce'))
        if tof.isna().mean() > 0.5:
            raise SystemExit(f'时间列 {tcol!r} 解析失败（不是 HH:MM）')
        tof = tof.fillna(pd.to_datetime(tv, format='%H:%M:%S.%f', errors='coerce'))
        dt = d.dt.normalize() + pd.to_timedelta(tof.dt.hour.astype('Int64'), 'h') \
            + pd.to_timedelta(tof.dt.minute.astype('Int64'), 'm')
        return dt, True, dcol, tcol
    single = tcol or pick_col(cols, [KW_DATE])
    if single is None:
        raise SystemExit(f'找不到时间列，现有列：{cols}')
    dt, wy = parse_dt(df[single])
    if dt is None:
        raise SystemExit(f'时间列 {single!r} 解析失败')
    return dt, wy, None, single


def detect_gran(dt, cap=1440):
    d = dt.sort_values().diff().dt.total_seconds().div(60).dropna()
    d = d[(d > 0) & (d <= cap)]
    return int(np.round(d.mode().iloc[0])) if not d.empty else 60


# ================================================================== 体检
def qa_report(name, dt, gran, valcol, values, has_year):
    head(f'【体检】{name}')
    days = dt.dt.normalize()
    expect = int(round(24 * 60 / gran))
    log(f'  时间范围      : {dt.min()}  →  {dt.max()}')
    log(f'  年份标注      : {"有" if has_year else f"无 → 按名义年 {NOMINAL_YEAR} 挂靠，只能按 MM-DD 对齐"}')
    log(f'  采样粒度      : {gran} 分钟')
    log(f'  记录数        : {len(dt)}')
    dup = int(dt.duplicated().sum())
    log(f'  重复时间戳    : {dup}' + ('   ← 去重前必须确认口径' if dup else ''))
    per_day = days.value_counts()
    log(f'  覆盖天数      : {days.nunique()}')
    if has_year:
        full = pd.date_range(days.min(), days.max(), freq='D')
        miss = sorted(set(full.strftime('%Y-%m-%d')) - set(pd.to_datetime(per_day.index).strftime('%Y-%m-%d')))
        log(f'  理论连续      : {len(full)} 天；缺失日期 {len(miss)} 天'
            + (f'  例：{miss[:5]}' if miss else ''))
    else:
        miss = []
        log(f'  月-日覆盖     : {days.nunique()} 个不同月-日'
            + ('（不足 365，跨年对齐时会复用已有月-日）' if days.nunique() < 365 else ''))
    bad = per_day[per_day != expect]
    log(f'  每日点数      : 期望 {expect}；异常 {len(bad)} 天'
        + (f'  例：{[(str(k)[:10], int(v)) for k, v in list(bad.items())[:5]]}' if len(bad) else ''))
    nan = int(values.isna().sum())
    log(f'  空缺值        : {nan} 行' + ('   ← 不插补，净负荷同步留空' if nan else ''))
    log(f'  数值列        : {valcol}')
    log(f'  数值范围      : {values.min():.2f} ~ {values.max():.2f}')
    neg = int((values < 0).sum())
    if neg:
        log(f'  ⚠ 负值        : {neg} 行（{100 * neg / len(values):.2f}%），最小 {values.min():.2f}'
            f'   ← 源数据已存在反向潮流/既有电源，需确认表计口径')
    tot = values.sum() * gran / 60
    log(f'  总电量        : {tot / 1000:.3f} MWh（日均 {tot / max(days.nunique(), 1):.1f} kWh/日）')
    return {'dup': dup, 'missing_days': miss, 'nan': nan, 'neg': neg, 'days': int(days.nunique())}


# ================================================================== 粒度归一
def upscale_hourly(wide_hour, tgt_min, method='linear'):
    """
    (n_day, 24) 小时均值功率 → (n_day, 24*k) 目标粒度功率。
    method=linear：f = j*step/60，逐日电量严格守恒（日界处 23:00 的下一小时取次日 00:00=0）。
    method=step  ：每小时内所有点位取该小时均值。
    """
    v = np.asarray(wide_hour, dtype=float)
    k = int(round(60 / tgt_min))
    if k <= 1 or method == 'step':
        return np.repeat(v[:, :, None], max(k, 1), axis=2)
    nxt = np.roll(v, -1)          # 展平后即按时间顺序，最后一个点回绕到 01-01 00:00 = 0
    f = np.arange(k) * (tgt_min / 60.0)
    return v[:, :, None] + (nxt - v)[:, :, None] * f[None, None, :]


# ================================================================== 图表
def make_chart(path, df, load_col, pv_col, net_col, proj, step_h=0.25):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    plt.rcParams['axes.unicode_minus'] = False
    for nm in ('Microsoft YaHei', 'SimHei', 'Noto Sans CJK SC', 'Source Han Sans SC'):
        if any(nm.lower() in f.name.lower() for f in font_manager.fontManager.ttflist):
            plt.rcParams['font.sans-serif'] = [nm]
            break
    C = {'load': '#3A4A63', 'pv': '#E8A33D', 'net': '#1FB6C9', 'neg': '#D9534F'}
    D = df.dropna(subset=[load_col, net_col]).copy()
    D['date'] = D['_dt'].dt.normalize()
    D['ym'] = D['_dt'].dt.strftime('%Y-%m')
    mwh = lambda s: s.sum() * step_h / 1000

    fig, axes = plt.subplots(2, 2, figsize=(16, 9.4))
    fig.suptitle(f'{proj} · 源数据体检与净负荷诊断', fontsize=15.5, y=0.985)

    ax = axes[0][0]
    ym = list(D.groupby('ym', sort=True).size().index)
    x = np.arange(len(ym))
    ax.bar(x - 0.27, D.groupby('ym')[load_col].apply(mwh).reindex(ym).values, 0.27,
           label='负荷', color=C['load'])
    ax.bar(x, D.groupby('ym')[pv_col].apply(mwh).reindex(ym).values, 0.27,
           label='光伏', color=C['pv'])
    ax.bar(x + 0.27, D.groupby('ym')[net_col].apply(mwh).reindex(ym).values, 0.27,
           label='净负荷', color=C['net'])
    ax.set_xticks(x)
    ax.set_xticklabels([i.replace('-', '\n') for i in ym], fontsize=8)
    ax.set_ylabel('电量 (MWh)')
    ax.set_title('月度电量（按实际年月）', fontsize=11)
    ax.legend(frameon=False, fontsize=9, ncol=3)
    ax.grid(axis='y', alpha=.25); ax.set_axisbelow(True)

    cnt = D.groupby('date').size()
    complete = set(cnt[cnt == cnt.max()].index)
    cand = D[D['date'].isin(complete)].groupby('date')[pv_col].sum()

    def day_pick(months):
        sub = cand[[d.month in months for d in cand.index]]
        sub = sub[sub > 0]
        return sub.idxmax() if len(sub) else None

    def day_plot(ax, day, title):
        if day is None:
            ax.set_title(title + '（无可用整日）', fontsize=11)
            return
        s = D[D['date'] == day].sort_values('_dt')
        tt = np.array([t.hour + t.minute / 60 for t in s['_dt']])
        ax.plot(tt, s[load_col].values, color=C['load'], lw=1.9, label='负荷 有功功率')
        ax.plot(tt, s[pv_col].values, color=C['pv'], lw=2, label='光伏出力')
        ax.plot(tt, s[net_col].values, color=C['net'], lw=2.1, label='净负荷 = 负荷 − 光伏')
        ax.axhline(0, color='#aaa', lw=.9, ls='--')
        lo = min(s[net_col].min(), s[load_col].min(), 0)
        hi = max(s[load_col].max(), s[pv_col].max())
        pad = max(hi - lo, 1) * 0.30
        ax.set_ylim(lo - pad * .15, hi + pad)
        ax.set_xlim(0, 24); ax.set_xticks(range(0, 25, 4))
        ax.set_xlabel('时刻 (h)'); ax.set_ylabel('功率 (kW)')
        ax.set_title(title, fontsize=11)
        ax.legend(frameon=True, framealpha=.92, edgecolor='none', fontsize=9, loc='upper left')
        ax.grid(alpha=.25); ax.set_axisbelow(True)

    ds, dw = day_pick([6, 7, 8]), day_pick([12, 1, 2])
    day_plot(axes[0][1], ds, f'夏季典型晴日 {ds:%m-%d}' if ds is not None else '夏季典型日')
    day_plot(axes[1][0], dw, f'冬季典型晴日 {dw:%m-%d}' if dw is not None else '冬季典型日')

    ax = axes[1][1]
    s1 = np.sort(D[net_col].values)[::-1]
    s2 = np.sort(D[load_col].values)[::-1]
    ax.plot(np.arange(s2.size) / s2.size * 100, s2, color=C['load'], lw=1.9, label='负荷')
    ax.plot(np.arange(s1.size) / s1.size * 100, s1, color=C['net'], lw=2.1, label='净负荷')
    ax.axhline(0, color=C['neg'], lw=1, ls='--')
    ax.set_xlabel('持续时间占比 (%)'); ax.set_ylabel('功率 (kW)')
    ax.set_title('持续负荷曲线（Load Duration Curve）', fontsize=11)
    ax.legend(frameon=False, fontsize=9, loc='upper right')
    ax.grid(alpha=.25); ax.set_axisbelow(True)

    plt.tight_layout(rect=[0, .005, 1, .965])
    plt.savefig(path, dpi=150, facecolor='white')
    plt.close()
    return path


# ================================================================== 主流程
def main():
    ap = argparse.ArgumentParser(description='源数据体检 + 粒度归一 + 净负荷计算')
    ap.add_argument('--load', required=True)
    ap.add_argument('--pv')
    ap.add_argument('--out-dir', default='.')
    ap.add_argument('--project', default=None)
    ap.add_argument('--load-sheet', default=None)
    ap.add_argument('--pv-sheet', default=None)
    ap.add_argument('--load-col', default=None)
    ap.add_argument('--pv-col', default=None)
    ap.add_argument('--load-time-col', default=None)
    ap.add_argument('--load-date-col', default=None)
    ap.add_argument('--pv-time-col', default=None)
    ap.add_argument('--method', choices=('linear', 'step'), default='linear')
    ap.add_argument('--inspect', action='store_true', help='只体检打印，不写文件')
    ap.add_argument('--no-chart', action='store_true')
    a = ap.parse_args()

    proj = a.project or os.path.splitext(os.path.basename(a.load))[0]
    stamp = datetime.now().strftime('%Y%m%d')

    # ---------------- 负荷 ----------------
    raw, sheet = read_raw(a.load, a.load_sheet)
    h0, h1 = find_header(raw)
    if h0 is None:
        raise SystemExit(f'未能识别 {a.load} 的表头行；请用 --load-sheet 指定工作表或人工确认结构')
    ldf = build_frame(raw, h0, h1)
    log(f'[结构] {os.path.basename(a.load)} / 工作表 {sheet!r} / 表头第 {h0 + 1}~{h1 + 1} 行'
        + ('（两行式表头，取末行作字段名）' if h1 > h0 else ''))
    log(f'[结构] 字段：{list(ldf.columns)}')
    ldt, lwy, l_dcol, l_tcol = resolve_datetimes(ldf, list(ldf.columns), a.load_time_col, a.load_date_col)
    lcol = a.load_col or pick_col(list(ldf.columns), [KW_ACTIVE, ('功率',), KW_ENERGY])
    if lcol is None:
        raise SystemExit(f'未能识别负荷功率列，请用 --load-col 指定；现有列：{list(ldf.columns)}')
    lval_raw = numify(ldf[lcol])
    lgran = detect_gran(ldt.dropna())
    qa = qa_report('负荷', ldt.dropna(), lgran, lcol, lval_raw.dropna(), lwy)
    if a.inspect and not a.pv:
        return

    # ---------------- 光伏 ----------------
    pv_tab = None      # 全年 MM-DD × 目标粒度 的宽表（功率 kW）
    wide = None
    gran_p = None
    if a.pv:
        praw, psheet = read_raw(a.pv, a.pv_sheet)
        p0, p1 = find_header(praw)
        if p0 is None:
            raise SystemExit(f'未能识别 {a.pv} 的表头行')
        pdf = build_frame(praw, p0, p1)
        log(f'[结构] {os.path.basename(a.pv)} / 工作表 {psheet!r} / 表头第 {p0 + 1}~{p1 + 1} 行'
            + ('（两行式表头）' if p1 > p0 else ''))
        log(f'[结构] 字段：{list(pdf.columns)}')
        pdt, pwy, _, _ = resolve_datetimes(pdf, list(pdf.columns), a.pv_time_col, None)
        pcol = a.pv_col or pick_col(list(pdf.columns), [KW_ENERGY, ('发电',), KW_ACTIVE, ('功率',)])
        if pcol is None:
            raise SystemExit(f'未能识别光伏数值列，请用 --pv-col 指定；现有列：{list(pdf.columns)}')
        gran_p = detect_gran(pdt.dropna())
        is_energy = _m(pcol, KW_ENERGY)
        log(f'[口径] 光伏列 {pcol!r} 判定为「{"电量" if is_energy else "功率"}」；'
            + (f'源粒度 {gran_p} min → 平均功率 = 值 ÷ {gran_p / 60.0}h' if is_energy
               else '按原值使用，不做单位换算'))
        powlike = pval = numify(pdf[pcol])
        if is_energy:
            powlike = pval / (gran_p / 60.0)
        qa_pv = qa_report('光伏', pdt.dropna(), gran_p, pcol, powlike.dropna(), pwy)
        if not pwy:
            log(f'[对齐] 光伏无年份 → 按 MM-DD 对齐；负荷覆盖 '
                f'{ldt.min().date()} ~ {ldt.max().date()}，每个 MM-DD 复用该日光伏曲线。')

        ptmp = pd.DataFrame({'dt': pdt, 'mmdd': pdt.dt.strftime('%m-%d'),
                             'hh': pdt.dt.hour, 'v': powlike}).dropna(subset=['dt'])
        dupk = int(ptmp.duplicated(subset=['mmdd', 'hh']).sum())
        if dupk:
            log(f'[警告] 光伏有 {dupk} 个重复的（月-日, 小时）组合，取均值。')
        grp = ptmp.groupby(['mmdd', 'hh'], as_index=False)['v'].mean()
        cnt = grp.groupby('mmdd')['hh'].nunique()
        if (cnt < 24).any():
            log(f'[警告] 光伏有 {int((cnt < 24).sum())} 个日期不足 24 小时'
                f'（例：{list(cnt[cnt < 24].index[:5])}），缺失小时按 0 处理，请确认源数据完整性。')
        wide = grp.pivot_table(index='mmdd', columns='hh', values='v').reindex(columns=range(24)).fillna(0.0)

        k = int(round(60 / lgran))
        up = upscale_hourly(wide.values, lgran, a.method).reshape(len(wide), -1)
        cols_t = [f'{h}:{m:02d}' for h in range(24) for m in range(0, 60, lgran)]
        pv_tab = pd.DataFrame(up, index=wide.index, columns=cols_t)

        e_src = wide.sum(axis=1)
        e_tgt = pv_tab.sum(axis=1) * (lgran / 60.0)
        dev = (e_tgt - e_src).abs()
        log('')
        log(f'[校验] 能量守恒：源口径 {e_src.sum():.3f} kWh | 目标粒度 {e_tgt.sum():.3f} kWh '
            f'| 单日最大偏差 {dev.max():.6f} kWh')
        if dev.max() > 1e-6:
            log('       ⚠ 有偏差。若源列实为「功率」或源粒度非 60min，偏差属正常；否则查缺小时与重复时间戳。')
        sample = wide.index[:1][0]
        src_pts = wide.loc[sample, :].values
        tgt_pts = pv_tab.loc[sample, cols_t[::k]].values
        if np.allclose(src_pts, tgt_pts):
            log('       整点一致性：✅ 整点值等于原始小时值（原始数据未被改动）')

    # ---------------- 对齐 ----------------
    if pv_tab is not None:
        pv_arr = pv_tab.values
        pos = pv_tab.index.get_indexer(ldt.dt.strftime('%m-%d').values)
        hh = ldt.dt.hour.values.astype(int)
        mm = ldt.dt.minute.values.astype(int)
        j = mm // lgran
        base = np.where(pos >= 0, pos * len(cols_t) + hh * k + j, -1)
        pv_ser = np.full(len(ldt), np.nan)
        ok = base >= 0
        pv_ser[ok] = pv_arr.reshape(-1)[base[ok]]
        miss = int((~ok).sum())
        log(f'[对齐] MM-DD + HH:MM 匹配：{len(ldt) - miss}/{len(ldt)} 行命中，未命中 {miss} 行')
        pv_ser = pd.Series(pv_ser, index=ldf.index)

    # ---------------- 组装 ----------------
    out = pd.DataFrame({'_dt': ldt.values})
    for c in ldf.columns:
        out[c] = lval_raw.values if c == lcol else ldf[c].values
    risks = {}
    if pv_tab is not None:
        out['光伏出力_kW'] = np.round(pv_ser.values, 2)
        out['净负荷_kW'] = (lval_raw.round(2) - out['光伏出力_kW']).round(2).values
        out['光伏电量_kWh'] = (out['光伏出力_kW'] * lgran / 60.0).round(3)

        v = out.dropna(subset=['净负荷_kW']).copy()
        v['ym'] = v['_dt'].dt.strftime('%Y-%m')
        m0 = v.groupby('ym').apply(lambda d: pd.Series({
            '负荷最大需量_kW': round(d[lcol].max(), 2),
            '净负荷最大需量_kW': round(d['净负荷_kW'].max(), 2),
            '负荷峰时刻': d.loc[d[lcol].idxmax(), '_dt'].strftime('%H:%M'),
            '净负荷峰时刻': d.loc[d['净负荷_kW'].idxmax(), '_dt'].strftime('%H:%M'),
        }), include_groups=False)
        m0['需量削减_kW'] = (m0['负荷最大需量_kW'] - m0['净负荷最大需量_kW']).round(2)
        m0['削减率_%'] = (m0['需量削减_kW'] / m0['负荷最大需量_kW'] * 100).round(1)
        m0 = m0.reset_index().rename(columns={'ym': '年月'})

        risks = {
            '源负荷负值点': int((lval_raw < 0).sum()),
            '源负荷最低_kW': round(float(lval_raw.min()), 2) if lval_raw.notna().any() else None,
            '倒送点数': int((v['净负荷_kW'] < 0).sum()),
            '倒送占比_%': round(100 * (v['净负荷_kW'] < 0).mean(), 2),
            '净负荷最低_kW': round(float(v['净负荷_kW'].min()), 2),
            '需量无削减月数': int((m0['需量削减_kW'] <= 0.01).sum()),
            '月数': int(len(m0)),
            '全期峰值削减_%': round(100 * (1 - v['净负荷_kW'].max() / lval_raw.max()), 2),
        }
    else:
        m0 = None

    if a.inspect:
        return

    # ---------------- 产出 ----------------
    os.makedirs(a.out_dir, exist_ok=True)
    xlsx = os.path.join(a.out_dir,
                        f'{proj}_光伏{lgran}分钟及净负荷_{stamp}.xlsx' if pv_tab is not None
                        else f'{proj}_负荷体检_{stamp}.xlsx')
    notes = [
        ['项目', '说明'],
        ['项目', proj],
        ['生成时间', datetime.now().strftime('%Y-%m-%d %H:%M')],
        ['', ''],
        ['【识别结果】', ''],
        ['负荷文件', os.path.basename(a.load)],
        ['负荷结构', f'工作表 {sheet!r}；表头第 {h0 + 1}~{h1 + 1} 行；粒度数 {lgran} min；'
                     f'{qa["days"]} 天；{len(ldf)} 行'],
        ['负荷功率列', lcol],
        ['负荷时间列', l_tcol + (f' + {l_dcol}' if l_dcol else '')],
        ['负荷年份', '有' if lwy else '无'],
        ['负荷空缺值', f'{qa["nan"]} 行（净负荷同步留空，未插补）'],
    ]
    if pv_tab is not None:
        notes += [
            ['光伏文件', os.path.basename(a.pv)],
            ['光伏结构', f'工作表 {psheet!r}；表头第 {p0 + 1}~{p1 + 1} 行；源粒度 {gran_p} min'],
            ['光伏数值列', pcol],
            ['光伏年份', '有' if pwy else f'无（按名义年 {NOMINAL_YEAR} 挂靠）'],
            ['光伏空缺值', f'{qa_pv["nan"]} 行'],
        ]
    notes += [
        ['', ''],
        ['【转换口径】', ''],
        ['口径认定', '源列名含「电量(kWh)」→ 视为该时段电量，数值等于该时段平均功率(kW)；'
                     '含「功率(kW)」→ 直接使用'],
        ['插值方法', (f'线性插值：目标粒度 {lgran} min，每小时取 {int(60 / lgran)} 个点位，'
                     f'权重 f = 0 … {1 - lgran / 60:.2f}') if a.method == 'linear'
                    else '阶梯保持：每小时内所有点位取该小时均值'],
        ['非负性', '线性插值不产生负值或过冲'],
        ['能量守恒', '逐日电量守恒（日出前后均为 0，日边界误差严格为 0）'],
        ['', ''],
        ['【对齐规则】', ''],
        ['匹配键', 'MM-DD + HH:MM' if (pv_tab is not None and not pwy) else '完整时间戳'],
        ['隐含假设', '光伏无年份时，负荷每个 MM-DD 复用该日光伏曲线；源数据仅一年时跨年部分为外推'],
        ['净负荷公式', '净负荷(kW) = 负荷有功功率(kW) − 光伏出力(kW)'],
        ['表内自洽', '先对负荷与光伏各保留两位小数再相减，保证「负荷 − 光伏 = 净负荷」逐行成立'],
        ['', ''],
    ]
    if pv_tab is not None:
        notes += [
            ['【关键提示】', ''],
            ['① 需量电费', f'{risks["月数"]} 个月中 {risks["需量无削减月数"]} 个月的月度最大需量出现在'
                           '夜间无光伏时段，光伏扣减后需量不降。压降需量电费须依靠储能，光伏难以削峰。'],
            ['② 倒送风险', f'净负荷最低 {risks["净负荷最低_kW"]} kW；负值 {risks["倒送点数"]} 点'
                           f'（{risks["倒送占比_%"]}%）。需评估并网点容量、防逆流限功率或储能充电消纳。'],
            ['③ 重复扣减', f'源负荷本身已有 {risks["源负荷负值点"]} 个负值点'
                           f'（最低 {risks["源负荷最低_kW"]} kW）。若该电表读数已包含既有光伏，'
                           '本表再扣减将构成重复扣减，需与业主确认表计位置与既有电源。'],
        ]

    with pd.ExcelWriter(xlsx, engine='openpyxl') as w:
        if pv_tab is not None:
            tab = (pv_tab.stack().reset_index()
                   .rename(columns={'mmdd': '日期(月-日)', 'level_1': '时间', 0: '光伏出力_kW'}))
            tab.insert(0, '序号', np.arange(1, len(tab) + 1))
            tab['光伏电量_kWh'] = (tab['光伏出力_kW'] * lgran / 60.0).round(3)
            tab.to_excel(w, sheet_name=f'①光伏{lgran}分钟(全年)', index=False)
        out.drop(columns=['_dt']).to_excel(w, sheet_name=f'②净负荷({lgran}分钟)', index=False)
        if m0 is not None:
            m0.to_excel(w, sheet_name='③月度需量对比', index=False)
        pd.DataFrame(notes[1:], columns=notes[0]).to_excel(w, sheet_name='④说明与数据质量', index=False)

    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = load_workbook(xlsx)
    fill = PatternFill('solid', fgColor='16324F')
    for ws in wb.worksheets:
        ws.freeze_panes = 'A2'
        for c in ws[1]:
            c.fill = fill
            c.font = Font(color='FFFFFF', bold=True, size=10)
            c.alignment = Alignment(horizontal='center', vertical='center')
        for col in ws.columns:
            L = max((len(str(c.value)) for c in col if c.value is not None), default=8)
            ws.column_dimensions[col[0].column_letter].width = min(max(L + 3, 11), 32)
    ws = wb['④说明与数据质量']
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 100
    for r in ws.iter_rows(min_row=2):
        r[0].font = Font(bold=True, size=10)
        r[1].alignment = Alignment(wrap_text=True, vertical='top')
    # 长数字标识锁文本格式
    ws = wb[f'②净负荷({lgran}分钟)']
    hdr = [c.value for c in ws[1]]
    for idx, name in enumerate(hdr, start=1):
        if name and any(kw in str(name) for kw in ('资产号', '编号', 'ID', 'id', '户号', '表号')):
            for r in ws.iter_rows(min_row=2, min_col=idx, max_col=idx):
                r[0].number_format = '@'
    wb.save(xlsx)

    png = None
    if pv_tab is not None and not a.no_chart:
        png = make_chart(os.path.join(a.out_dir, f'{proj}_净负荷诊断图_{stamp}.png'),
                         out, lcol, '光伏出力_kW', '净负荷_kW', proj, lgran / 60.0)

    head('【产出】')
    log('  ' + xlsx)
    if png:
        log('  ' + png)
    if risks:
        log('')
        log('【结论摘要】')
        log(json.dumps(risks, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
