# -*- coding: utf-8 -*-
"""ops-alert-report · 运维告警日报生成器（v1.1 · 含数据校验层）

用法：
  python build_report.py demo  --days 7 --end 2026-10-22 --data <dir>
  python build_report.py build --csv <csv> --reports <dir> --out <dir> [--title 运维告警日报]
                              [--allow-unknown] [--expected-days N]

CSV 契约：date, alarm_type, severity, count（count 可缺省；缺省时每行按 1 条计）
校验层：日期归一（含时区）/ 级别白名单 / 数量非负整数 / 覆盖天数 / 重复提示 / 空集拦截
脏数据原则：**要么明确报错（可诊断），要么显式标注后继续；不允许静默给出自相矛盾的结果。**
"""
import argparse, base64, json, pathlib
from datetime import date, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

SEVS = ["严重", "重要", "提示"]
SEV_WHITELIST = set(SEVS)
COLORS = {"严重": "#B4453C", "重要": "#C98A3E", "提示": "#7A8B99", "其他": "#A0A0A0"}
INK, AXIS, GRID = "#1A1A1A", "#2C3E50", "#E6E6E6"
MUTE, LINE, SOFT = "#7A7A7A", "#DCDCDC", "#4A4A4A"

TYPES = ["离线", "高温", "通信中断", "电压异常"]
BASE = {"离线": {"严重": 2, "重要": 5, "提示": 8},
        "高温": {"严重": 1, "重要": 4, "提示": 9},
        "通信中断": {"严重": 3, "重要": 6, "提示": 7},
        "电压异常": {"严重": 0, "重要": 2, "提示": 6}}
FACTOR = [1.0, 1.2, 0.8, 1.4, 1.1, 0.9, 1.3]


class DataError(Exception):
    """可诊断的数据问题：消息直接给用户看，必须说清第几行、什么字段、怎么处理。"""


# ---------------- 数据层 ----------------

def make_demo(days: int, end: date) -> pd.DataFrame:
    rows = []
    for i in range(days):
        d = end - timedelta(days=days - 1 - i)
        f = FACTOR[i % len(FACTOR)]
        for t in TYPES:
            for s in SEVS:
                rows.append({"date": d.isoformat(), "alarm_type": t, "severity": s,
                             "count": int(round(BASE[t][s] * f))})
    return pd.DataFrame(rows)


def read_csv_smart(path: pathlib.Path):
    """编码自适应读取：utf-8-sig → gbk；空文件给可诊断消息。"""
    for enc in ("utf-8-sig", "gbk"):
        try:
            return pd.read_csv(path, encoding=enc), enc
        except UnicodeDecodeError:
            continue
        except pd.errors.EmptyDataError:
            raise DataError(f"文件没有可解析内容（0 字节或全空）：{path.name}。请检查导出是否中断。") from None
        except FileNotFoundError:
            raise DataError(f"文件不存在：{path}") from None
    raise DataError(f"编码无法识别（已尝试 utf-8-sig / gbk）：{path.name}。请另存为 UTF-8 或 GBK 后重试。")


def validate(df, allow_unknown=False, expected_days=None, enc="utf-8-sig"):
    """返回 (清洗后的 df, issues)。有 ERROR 抛 DataError；WARN 显式保留。"""
    issues = []
    def err(row, field, msg): issues.append(("ERROR", row, field, msg))
    def warn(row, field, msg): issues.append(("WARN", row, field, msg))

    if len(df) == 0:
        raise DataError("CSV 只有表头、没有数据行。请补数据，或检查导出是否被截断。")

    raw_cols = [str(c) for c in df.columns]
    clean_cols = [c.strip().lstrip("\ufeff") for c in raw_cols]
    df = df.copy()
    df.columns = clean_cols
    if raw_cols != clean_cols:
        warn(0, "columns", "列名含空格或 BOM，已自动去除")
    if enc != "utf-8-sig":
        warn(0, "encoding", f"按 {enc} 解码（非 UTF-8），请确认中文无乱码")

    need = {"date", "alarm_type", "severity"}
    miss = need - set(df.columns)
    if miss:
        raise DataError(f"缺列：{sorted(miss)}。契约列：date, alarm_type, severity, count(可选)；"
                        f"当前列：{list(df.columns)}。请检查表头（是否多了空格或换了名）。")

    detail_mode = "count" not in df.columns
    if detail_mode:
        df["count"] = 1
        warn(0, "count", "无 count 列，按每行 1 条计数（明细模式）")

    def rowof(i):
        return int(i) + 2  # 表头占第 1 行

    # 1) 数量：非负整数
    raw_count = df["count"]
    num = pd.to_numeric(raw_count, errors="coerce")
    for i, v in num.items():
        if pd.isna(v):
            err(rowof(i), "count", f"非数字或空值：{raw_count.loc[i]!r}；应为非负整数")
        elif v < 0:
            err(rowof(i), "count", f"负数：{v}；告警条数不能为负")
        elif float(v) != int(v):
            err(rowof(i), "count", f"小数：{v}；请先确认口径（是否合并/拆分）再给整数")
    count_ok = not any(x[0] == "ERROR" and x[2] == "count" for x in issues)
    if count_ok:
        df["count"] = num.astype(int)
        if int(df["count"].max()) > 100000:
            warn(0, "count", f"存在极大值 {int(df['count'].max())}，可能拉爆图表；请确认是否为真实数据")

    # 2) 日期：统一解析 + 时区换算到本地日
    raw_date = df["date"].astype(str).str.strip()
    parsed = pd.to_datetime(raw_date, errors="coerce", utc=True, format="mixed")
    bad_date = parsed.isna()
    for i in df.index[bad_date]:
        err(rowof(i), "date", f"无法解析为日期：{raw_date.loc[i]!r}；建议格式 YYYY-MM-DD")
    if parsed.notna().any():
        has_tz = raw_date.str.contains(r"[Zz]$|[+-]\d{2}:?\d{2}$", regex=True).any()
        loc = parsed.dt.tz_convert("Asia/Shanghai").dt.date
        df["date"] = [d.isoformat() if pd.notna(d) else "" for d in loc]
        if has_tz:
            warn(0, "date", "检测到时区标记，已统一换算为 Asia/Shanghai 本地日（跨日可能重排）")
        has_slash = raw_date.str.contains("/", regex=False).any()
        has_dash = raw_date.str.contains("-", regex=False).any()
        if has_slash and has_dash:
            warn(0, "date", "检测到多种日期格式（含 / 与 -），已统一解析")
    else:
        df["date"] = raw_date

    # 3) 级别：空值与白名单
    for i, v in df["severity"].items():
        s = "" if pd.isna(v) else str(v).strip()
        if s == "":
            err(rowof(i), "severity", "级别为空；应为 严重/重要/提示")
        elif s not in SEV_WHITELIST:
            if allow_unknown:
                df.at[i, "severity"] = "其他"
                warn(rowof(i), "severity", f"未知级别 {v!r} 已归入「其他」（--allow-unknown）")
            else:
                err(rowof(i), "severity",
                    f"未知级别 {v!r}；白名单 {'/'.join(SEVS)}（确需保留请加 --allow-unknown 归入「其他」）")

    # 4) 类型：空值
    for i, v in df["alarm_type"].items():
        if pd.isna(v) or str(v).strip() == "":
            err(rowof(i), "alarm_type", "告警类型为空；请补类型或删除该行（空类型会让类型图丢数据）")

    # 5) 重复：仅聚合模式提示（明细模式重复是常态）
    if not detail_mode:
        dup = df.duplicated(subset=["date", "alarm_type", "severity"], keep=False)
        if dup.any():
            warn(0, "count", f"{int(dup.sum())} 行 日期+类型+级别 相同，将按求和聚合；若是重复导出请先去重")

    # 6) 覆盖天数（基于本地日，不用 UTC 的 parsed）
    day_list = sorted(d for d in df["date"].unique() if d)
    days_actual = len(day_list)
    if days_actual >= 2:
        lo = date.fromisoformat(day_list[0]); hi = date.fromisoformat(day_list[-1])
        days_nominal = expected_days or ((hi - lo).days + 1)
        if days_actual < days_nominal:
            all_days = [str(d) for d in pd.date_range(lo, hi, freq="D").date]
            missing = [d for d in all_days if d not in set(day_list)]
            warn(0, "date", f"实际覆盖 {days_actual} 天、名义 {days_nominal} 天"
                            + (f"，缺 {', '.join(missing[:5])}" if missing else ""))
    elif days_actual == 1:
        warn(0, "date", "仅覆盖 1 天，环比不可计算（报告中显示 —）；若本应多天请检查导出或筛选条件")

    errors = [x for x in issues if x[0] == "ERROR"]
    if errors:
        head = [f"[第{r}行] {f}：{m}" for _, r, f, m in errors[:8]]
        tail = f"\n…另有 {len(errors) - 8} 条同类问题" if len(errors) > 8 else ""
        raise DataError(f"数据校验未通过（{len(errors)} 处）：\n" + "\n".join(head) + tail)
    return df, issues


def load_csv(path: pathlib.Path, allow_unknown=False, expected_days=None):
    """兼容旧调用：读 → 校验 → 返回清洗后的 DataFrame。"""
    raw, enc = read_csv_smart(path)
    df, _issues = validate(raw, allow_unknown=allow_unknown, expected_days=expected_days, enc=enc)
    return df


# ---------------- 聚合层 ----------------

def aggregate(df: pd.DataFrame) -> dict:
    total = int(df["count"].sum())
    by_type = df.groupby("alarm_type", sort=False)["count"].sum().sort_values(ascending=False)
    sev_cols = [s for s in SEVS if s in set(df["severity"])] + \
               [s for s in df["severity"].unique() if s not in SEVS]
    by_sev = df.groupby("severity", sort=False, observed=False)["count"].sum()
    by_day = df.pivot_table(index="date", columns="severity", values="count",
                            aggfunc="sum", observed=False, dropna=True).fillna(0)
    by_day["合计"] = by_day.sum(axis=1)
    days = len(by_day)
    if days >= 2:
        last, prev = by_day.index[-1], by_day.index[-2]
        delta = int(by_day.loc[last, "合计"]) - int(by_day.loc[prev, "合计"])
        delta_pct = round(delta / max(1, int(by_day.loc[prev, "合计"])) * 100, 1)
    else:
        last = prev = by_day.index[-1] if days else ""
        delta, delta_pct = 0, None
    return {
        "total": total, "days": days, "daily_avg": round(total / max(1, days), 1),
        "by_type": {k: int(v) for k, v in by_type.items()},
        "by_severity": {str(k): int(v) for k, v in by_sev.items()},
        "by_day": {k: int(v) for k, v in by_day["合计"].items()},
        "last_day": {"date": last, "total": int(by_day.loc[last, "合计"]) if days else 0,
                     "prev_date": prev, "prev_total": int(by_day.loc[prev, "合计"]) if days else 0,
                     "delta": delta, "delta_pct": delta_pct},
        "top_type": ({"name": by_type.index[0], "count": int(by_type.iloc[0]),
                      "share_pct": round(int(by_type.iloc[0]) / max(1, total) * 100, 1)}
                     if len(by_type) else {"name": "—", "count": 0, "share_pct": 0}),
        "serious_share_pct": round(int(by_sev.get("严重", 0)) / max(1, total) * 100, 1),
        "by_day_detail": by_day, "by_type_sev": df.pivot_table(
            index="alarm_type", columns="severity", values="count", aggfunc="sum",
            observed=False, dropna=True).fillna(0).reindex(by_type.index),
    }


# ---------------- 渲染层 ----------------

def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(AXIS)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(colors=AXIS, labelsize=10)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fmt_pct(v):
    return "—" if v is None else f"{v:+.1f}%"


def pad_max(v: float) -> float:
    """坐标轴上限：按真实最大值位数自适应预留标签空间。
    3 位 1.08 / 4 位 1.12 / 5 位及以上 1.15。
    依据：标签宽度按像素计，位数越多占轴长比例越大；低于 1.08 时 3 位数字会贴边。"""
    d = len(str(int(v))) if v > 0 else 1
    k = 1.08 if d <= 3 else (1.12 if d == 4 else 1.15)
    return v * k


def draw(s: dict, out: pathlib.Path) -> tuple:
    sev_of_type = s["by_type_sev"]
    by_day = s["by_day_detail"]
    sev_cols = [c for c in sev_of_type.columns]
    n = s["days"]

    fig, ax = plt.subplots(figsize=(9, 5.0), dpi=200)
    left = pd.Series([0] * len(sev_of_type), index=sev_of_type.index)
    for c in sev_cols:
        ax.barh(sev_of_type.index, sev_of_type[c], left=left, color=COLORS.get(c, "#A0A0A0"),
                label=str(c), height=0.56, edgecolor="none")
        left = left + sev_of_type[c]
    for i, (name, val) in enumerate(s["by_type"].items()):
        ax.text(val + max(1, val * 0.01), i, str(int(val)), va="center", fontsize=10, color=INK)
    ax.invert_yaxis()
    # G3：显式设上限，自适应真实最长条——matplotlib 自动取整会截断末端标签
    real_max = float(sev_of_type.sum(axis=1).max())
    ax.set_xlim(0, pad_max(real_max))
    ax.set_xlabel("告警条数（单位：条）", fontsize=10.5, color=INK)
    ax.set_title(f"告警类型分布 · 近 {n} 天（n={s['total']}）", fontsize=13, color=INK, pad=12, loc="left")
    ax.legend(frameon=False, fontsize=9.5, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=len(sev_cols))
    style_ax(ax)
    fig.tight_layout()
    p1 = out / "type-dist.png"
    fig.savefig(p1, facecolor="white")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=200)
    xs = [d[5:] for d in by_day.index]
    ax.bar(xs, by_day["合计"], color="#EDEFF2", label="合计", width=0.5, zorder=1)
    for c in sev_cols:
        ax.plot(xs, by_day[c], color=COLORS.get(c, "#A0A0A0"), linewidth=2, marker="o",
                markersize=4, label=str(c), zorder=3)
    for x, y in zip(xs, by_day["合计"]):
        ax.annotate(str(int(y)), (x, y), textcoords="offset points", xytext=(0, 5),
                    ha="center", fontsize=9, color=AXIS, zorder=4)
    ax.set_ylabel("告警条数（单位：条）", fontsize=10.5, color=INK)
    ax.set_ylim(0, pad_max(float(by_day["合计"].max())))   # G3：顶部标签不贴顶
    ax.set_xlabel("日期（月-日）", fontsize=10.5, color=INK)
    ax.set_title(f"告警日趋势 · 按级别（{min(by_day.index)} 至 {max(by_day.index)}）",
                 fontsize=13, color=INK, pad=12, loc="left")
    ax.legend(frameon=False, fontsize=9.5, ncol=len(sev_cols) + 1,
              loc="upper center", bbox_to_anchor=(0.5, -0.16))
    style_ax(ax)
    fig.tight_layout()
    p2 = out / "daily-trend.png"
    fig.savefig(p2, facecolor="white")
    plt.close(fig)
    return p1, p2


def b64(p: pathlib.Path) -> str:
    return base64.b64encode(p.read_bytes()).decode("ascii")


def quality_block(s: dict) -> str:
    ws = s.get("warnings") or []
    if not ws:
        return ""
    items = "".join(f"<li>{w['msg']}</li>" for w in ws)
    return (f"<div class='quality'><b>数据质量说明（{len(ws)} 条）</b>"
            f"<ul>{items}</ul></div>")


def render_html(s: dict, img1: pathlib.Path, img2: pathlib.Path, title: str) -> str:
    odds = s["last_day"]
    rows = "".join(f"<tr><td>{k}</td><td class='n'>{v}</td>"
                   f"<td class='n'>{round(v / max(1, s['total']) * 100, 1)}%</td></tr>"
                   for k, v in s["by_type"].items())
    sev = s["by_severity"]
    sev_rows = "".join(f"<tr><td>{k}</td><td class='n'>{sev.get(k, 0)}</td>"
                       f"<td class='n'>{round(sev.get(k, 0) / max(1, s['total']) * 100, 1)}%</td></tr>"
                       for k in (SEVS + [k for k in sev if k not in SEVS]) if k in sev)
    types = list(s["by_type"].items())
    second = types[1] if len(types) > 1 else ("—", 0)
    peak_d = max(s["by_day"], key=s["by_day"].get)
    low_d = min(s["by_day"], key=s["by_day"].get)
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>{title} {s['last_day']['date']}</title>
<style>
  @page {{ size: A4; margin: 18mm 16mm; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; padding:0; background:#fff; color:{INK};
         font-family:"Microsoft YaHei","Segoe UI",sans-serif; font-size:12px; line-height:1.65; }}
  .page {{ padding: 4mm 0; }}
  h1 {{ font-size:22px; font-weight:600; margin:0 0 4px; }}
  .meta {{ font-size:11px; color:{MUTE}; margin-bottom:12px; }}
  .notice {{ border-left:3px solid #C98A3E; background:#FBF7F0; padding:8px 11px;
             font-size:11px; color:{SOFT}; margin-bottom:13px; }}
  .quality {{ border-left:3px solid #7A8B99; background:#F6F8FA; padding:8px 11px;
              font-size:10.5px; color:{SOFT}; margin-bottom:13px; }}
  .quality ul {{ margin:4px 0 0 16px; padding:0; }}
  h2 {{ font-size:14px; font-weight:600; margin:16px 0 6px; padding-bottom:4px;
        border-bottom:1px solid {LINE}; page-break-after: avoid; }}
  .kpis {{ display:flex; gap:10px; margin:6px 0 4px; }}
  .kpi {{ flex:1 1 0; border:1px solid {LINE}; padding:10px 12px; }}
  .kpi .v {{ font-size:24px; font-weight:600; font-family:"YouSheBiaoTiHei","Microsoft YaHei",sans-serif;
             font-variant-numeric: tabular-nums; line-height:1.2; }}
  .kpi .k {{ font-size:10.5px; color:{MUTE}; margin-top:2px; }}
  figure {{ margin:6px 0 0; }}
  figure img {{ width:78%; display:block; border:1px solid {LINE}; margin:0 auto;
                 page-break-inside: avoid; }}
  figcaption {{ font-size:10.5px; color:{MUTE}; margin-top:4px; page-break-before: avoid; }}
  table {{ width:100%; border-collapse:collapse; margin-top:6px; font-size:11.5px; }}
  th,td {{ text-align:left; padding:5px 6px; border-bottom:1px solid {LINE}; }}
  th {{ font-weight:500; color:{MUTE}; font-size:10.5px; }}
  td.n {{ font-variant-numeric: tabular-nums; }}
  ul {{ margin:6px 0 0 18px; padding:0; }}
  li {{ margin:3px 0; }}
  .foot {{ margin-top:18px; padding-top:8px; border-top:1px solid {LINE};
           font-size:10px; color:{MUTE}; }}
</style></head>
<body><div class="page">
  <h1>{title}</h1>
  <div class="meta">统计期间 {min(s['by_day'])} 至 {max(s['by_day'])}（{s['days']} 天）·
    数据源 {s.get('source', 'CSV')} · 生成日期 {max(s['by_day'])}</div>
  <div class="notice">{s.get('disclaimer', '')}</div>
  {quality_block(s)}

  <h2>一、概览</h2>
  <div class="kpis">
    <div class="kpi"><div class="v">{s['total']}</div><div class="k">告警总数（条）</div></div>
    <div class="kpi"><div class="v">{s['daily_avg']}</div><div class="k">日均（条/天）</div></div>
    <div class="kpi"><div class="v">{s['serious_share_pct']}%</div><div class="k">严重级占比</div></div>
    <div class="kpi"><div class="v">{fmt_pct(odds['delta_pct'])}</div><div class="k">末日环比</div></div>
  </div>

  <h2>二、类型与级别分布</h2>
  <figure><img src="data:image/png;base64,{b64(img1)}" alt="告警类型分布">
    <figcaption>图 1　告警类型分布（按级别堆叠）。{s['top_type']['name']}最多，
      共 {s['top_type']['count']} 条，占 {s['top_type']['share_pct']}%。</figcaption></figure>
  <table><tr><th>告警类型</th><th>条数</th><th>占比</th></tr>{rows}</table>
  <table style="margin-top:12px"><tr><th>级别</th><th>条数</th><th>占比</th></tr>{sev_rows}</table>

  <h2>三、日趋势</h2>
  <figure><img src="data:image/png;base64,{b64(img2)}" alt="告警日趋势">
    <figcaption>图 2　按级别的日趋势，浅灰柱为当日合计。峰值 {s['by_day'][peak_d]} 条，
      谷值 {s['by_day'][low_d]} 条。</figcaption></figure>

  <h2>四、结论</h2>
  <ul>
    <li>近 {s['days']} 天共 {s['total']} 条告警，日均 {s['daily_avg']} 条；严重级 {sev.get('严重', 0)} 条，
      占 {s['serious_share_pct']}%。</li>
    <li>类型集中在 <b>{s['top_type']['name']}</b>（{s['top_type']['count']} 条，
      {s['top_type']['share_pct']}%），其次为 {second[0]}（{second[1]} 条）。</li>
    <li>日趋势峰值 {peak_d}（{s['by_day'][peak_d]} 条），谷值 {low_d}（{s['by_day'][low_d]} 条）。</li>
    <li>末日（{odds['date']}）{odds['total']} 条，较前一日 {odds['prev_total']} 条
      {('增加' if odds['delta'] >= 0 else '减少')} {abs(odds['delta'])} 条（{fmt_pct(odds['delta_pct'])}）。</li>
  </ul>

  <h2>五、建议</h2>
  <ul>
    <li>对占比最高的 {s['top_type']['name']} 类告警做一次根因排查。</li>
    <li>严重级按级别建立升级路径，避免与提示级混在同一队列。</li>
    <li>末日环比 {fmt_pct(odds['delta_pct'])}，建议连续观察 2–3 天，确认趋势还是抖动。</li>
  </ul>

  <h2>六、口径与来源</h2>
  <ul>
    <li>数据：{s.get('source', 'CSV')}，字段 date / alarm_type / severity / count。</li>
    <li>口径：条数按天汇总（时区统一换算为 Asia/Shanghai 本地日）；占比 = 该类 ÷ 总数；环比 = 末日 − 前一日。</li>
    <li>校验：读取时执行日期/级别/数量/覆盖/重复/空集六类校验；不通过的已在交付前拦截。</li>
    <li>工具：pandas 聚合 · matplotlib 出图（200 dpi）· HTML 与 docx 同源 · PDF 由 HTML 打印。</li>
  </ul>
  <div class="foot">本报告由 ops-alert-report 自动生成 · {max(s['by_day'])}</div>
</div></body></html>"""


def render_docx(s: dict, img1: pathlib.Path, img2: pathlib.Path, title: str, out: pathlib.Path):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Microsoft YaHei"
    st.font.size = Pt(10.5)
    st.paragraph_format.line_spacing = 1.5

    def _fmt(p, with_next=False, together=False):
        """with_next：不与下一段分离；together：自身不被拆页"""
        if p is None:
            return p
        pf = p.paragraph_format
        if with_next:
            pf.keep_with_next = True
        if together:
            pf.keep_together = True
        return p

    def _h(text, level=1):
        return _fmt(doc.add_heading(text, level=level), with_next=True)

    def _pic(path, width_cm):
        """插图 + 让图片段落与下一段（caption）绑定"""
        doc.add_picture(str(path), width=Cm(width_cm))
        return _fmt(doc.paragraphs[-1], with_next=True)

    def _grid(tbl, header_rows=1):
        """所有行不跨页拆；表头行跨页重复"""
        for r in tbl.rows:
            r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i in range(min(header_rows, len(tbl.rows))):
            el = OxmlElement("w:tblHeader")
            el.set(qn("w:val"), "true")
            tbl.rows[i]._tr.get_or_add_trPr().append(el)

    h = doc.add_heading(title, level=0)
    for r in h.runs:
        r.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    _fmt(h, with_next=True)
    meta = doc.add_paragraph(f"统计期间 {min(s['by_day'])} 至 {max(s['by_day'])}（{s['days']} 天）")
    meta.runs[0].font.size = Pt(9); meta.runs[0].font.color.rgb = RGBColor(0x7A, 0x7A, 0x7A)
    _fmt(meta, with_next=True)

    if s.get("disclaimer"):
        d = doc.add_paragraph(s["disclaimer"])
        d.runs[0].font.size = Pt(9); d.runs[0].font.color.rgb = RGBColor(0x4A, 0x4A, 0x4A)

    ws = s.get("warnings") or []
    if ws:
        q = doc.add_paragraph("数据质量说明：" + "；".join(w["msg"] for w in ws))
        q.runs[0].font.size = Pt(8.5); q.runs[0].font.color.rgb = RGBColor(0x7A, 0x7A, 0x7A)

    _h("一、概览")
    odds = s["last_day"]
    t = doc.add_table(rows=2, cols=4)
    heads = ["告警总数（条）", "日均（条/天）", "严重级占比", "末日环比"]
    vals = [str(s["total"]), str(s["daily_avg"]), f"{s['serious_share_pct']}%", fmt_pct(odds["delta_pct"])]
    for i in range(4):
        t.cell(0, i).text = heads[i]
        t.cell(1, i).text = vals[i]
        for para in t.cell(0, i).paragraphs:
            for r in para.runs:
                r.font.size = Pt(8.5)
        for para in t.cell(1, i).paragraphs:
            for r in para.runs:
                r.font.size = Pt(14); r.font.bold = True
    _grid(t)

    _h("二、类型与级别分布")
    _pic(img1, 11.0)                      # 略缩到 15cm，给类型表留出同页空间
    cap = doc.add_paragraph(f"图 1　告警类型分布（按级别堆叠）。{s['top_type']['name']}最多，共 {s['top_type']['count']} 条，占 {s['top_type']['share_pct']}%。")
    cap.runs[0].font.size = Pt(8.5)
    # caption 不设 keepNext：它下面是 heading，绑住会把「标题+首条」一起拖到下一页

    t2 = doc.add_table(rows=1, cols=3)
    for i, htxt in enumerate(["告警类型", "条数", "占比"]):
        t2.cell(0, i).text = htxt
    for k, v in s["by_type"].items():
        row = t2.add_row().cells
        row[0].text = k; row[1].text = str(v)
        row[2].text = f"{round(v / max(1, s['total']) * 100, 1)}%"
    _grid(t2)

    # 不用强制分页：表跨页由 tblHeader 重复表头兜住，自然流动反而更紧凑（实测强制分页会产生碎片页）
    _h("三、日趋势")
    _pic(img2, 15.0)
    peak_d = max(s["by_day"], key=s["by_day"].get)
    low_d = min(s["by_day"], key=s["by_day"].get)
    cap2 = doc.add_paragraph(f"图 2　按级别的日趋势，浅灰柱为当日合计。峰值 {s['by_day'][peak_d]} 条，谷值 {s['by_day'][low_d]} 条。")
    cap2.runs[0].font.size = Pt(8.5)
    # 同上，图2 的 caption 也不绑

    _h("四、结论")
    for line in [
        f"近 {s['days']} 天共 {s['total']} 条告警，日均 {s['daily_avg']} 条；严重级 {s['by_severity'].get('严重', 0)} 条，占 {s['serious_share_pct']}%。",
        f"类型集中在 {s['top_type']['name']}（{s['top_type']['count']} 条，{s['top_type']['share_pct']}%）。",
        f"日趋势峰值 {peak_d}（{s['by_day'][peak_d]} 条），谷值 {low_d}（{s['by_day'][low_d]} 条）。",
        f"末日 {odds['total']} 条，较前一日 {odds['prev_total']} 条{('增加' if odds['delta'] >= 0 else '减少')} {abs(odds['delta'])} 条（{fmt_pct(odds['delta_pct'])}）。",
    ]:
        doc.add_paragraph(line, style="List Bullet")

    _h("五、建议")
    for line in [f"对 {s['top_type']['name']} 类告警做根因排查。",
                 "严重级按级别建立升级路径，不与提示级混队列。",
                 f"末日环比 {fmt_pct(odds['delta_pct'])}，建议连续观察 2–3 天。"]:
        doc.add_paragraph(line, style="List Bullet")

    _h("六、口径与来源")
    # 拆两段短句（各一行内），从物理上避免跨页拆开产生孤行
    d1 = doc.add_paragraph(f"数据：{s.get('source', 'CSV')}。")
    _fmt(d1, with_next=True, together=True)   # 与下一段绑定，整节一起换页
    d2 = doc.add_paragraph("口径：按天汇总（Asia/Shanghai）；占比 = 该类 ÷ 总数；环比 = 末日 − 前一日。")
    _fmt(d2, together=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))


# ---------------- 入口 ----------------

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("demo")
    d.add_argument("--days", type=int, default=7)
    d.add_argument("--end", default=date.today().isoformat())
    d.add_argument("--data", default=r"C:\Users\LENOVO\.hanako\_tmp\data")

    b = sub.add_parser("build")
    b.add_argument("--csv", required=True)
    b.add_argument("--reports", required=True)
    b.add_argument("--out", default=r"C:\Users\LENOVO\.hanako\_tmp\out\ops-alerts")
    b.add_argument("--title", default="运维告警日报")
    b.add_argument("--disclaimer", default="本报告使用样例数据生成，仅用于验证流程；结论不代表真实设备或现场状态。")
    b.add_argument("--allow-unknown", action="store_true", help="未知级别归入「其他」而不是报错")
    b.add_argument("--expected-days", type=int, default=None, help="名义天数，用于缺天提示")

    a = ap.parse_args()

    if a.cmd == "demo":
        end = date.fromisoformat(a.end)
        data_dir = pathlib.Path(a.data); data_dir.mkdir(parents=True, exist_ok=True)
        df = make_demo(a.days, end)
        p = data_dir / f"ops-alerts-{end.strftime('%Y%m%d')}-{a.days}d.csv"
        df.to_csv(p, index=False, encoding="utf-8-sig")
        print("CSV:", p, "| rows:", len(df), "| total:", int(df['count'].sum()))
        return

    csv = pathlib.Path(a.csv)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rep = pathlib.Path(a.reports); rep.mkdir(parents=True, exist_ok=True)

    try:
        raw, enc = read_csv_smart(csv)
        df, issues = validate(raw, allow_unknown=a.allow_unknown, expected_days=a.expected_days, enc=enc)
    except DataError as e:
        print("DATA_ERROR:", e)
        raise SystemExit(2)

    s = aggregate(df)
    s["source"] = f"{csv.name}（{enc}）"
    s["disclaimer"] = a.disclaimer
    s["warnings"] = [{"level": lv, "row": r, "field": f, "msg": m}
                     for lv, r, f, m in issues if lv == "WARN"]
    s.pop("by_day_detail"); s.pop("by_type_sev")
    (out / "summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")

    s2 = aggregate(df)
    img1, img2 = draw(s2, out)

    stem = f"{a.title}-{max(s['by_day']).replace('-', '')}"
    html_path = rep / f"{stem}.html"
    html_path.write_text(render_html(s, img1, img2, a.title), encoding="utf-8")
    docx_path = rep / f"{stem}.docx"
    render_docx(s, img1, img2, a.title, docx_path)

    if s["warnings"]:
        print(f"WARNINGS ({len(s['warnings'])}):")
        for w in s["warnings"]:
            print("  -", w["msg"])
    print("HTML:", html_path, html_path.stat().st_size)
    print("DOCX:", docx_path, docx_path.stat().st_size)
    print("PNG :", img1, img2)


if __name__ == "__main__":
    main()
