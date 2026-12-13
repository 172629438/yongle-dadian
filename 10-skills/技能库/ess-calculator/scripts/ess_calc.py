#!/usr/bin/env python3
"""
ESS Calculator v2 — 工商业储能容量测算 (基于 ele-trading 引擎)
新增: 多季节典型日 / 按容量计费 / 循环次数约束 / 容量搜索优化
"""
import sys, os, json, argparse, statistics, random
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ele_trading.interfaces import (
    UserSideBESSParams,
    UserSideBESSDispatchInput,
    UserSideBESSDispatchResult,
)
from ele_trading.user_side_bess_dispatch import run_user_side_bess_dispatch


# ─── 数据模型 ───────────────────────────────────────────

@dataclass
class SeasonProfile:
    name: str
    days: int          # 年天数权重
    load: list[float]  # 96点负荷 (kW)
    price: list[float] # 96点电价 (元/kWh)
    price_type: list[str]


@dataclass
class Candidate:
    power_mw: float
    capacity_mwh: float
    c_rate: float
    daily_revenue: float
    annual_revenue: float
    opex: float
    net_annual: float
    capex: float
    payback_years: float
    cycles_per_day: float
    # 分季明细
    season_details: dict = None


# ─── 核心计算 ───────────────────────────────────────────

def run_season_dispatch(
    season: SeasonProfile,
    bess: UserSideBESSParams,
    daily_demand_rate: float,
    step_hours: float = 0.25,
) -> tuple[float, float, UserSideBESSDispatchResult]:
    """对单个季节跑优化，返回 (日节省, 日循环次数, 结果)"""
    dispatch_input = UserSideBESSDispatchInput(
        timestamps=list(range(len(season.load))),
        load_forecast=season.load,
        buy_price=season.price,
        price_type=season.price_type,
        bess=bess,
        initial_soc=bess.capacity * 0.5,
        demand_charge_rate=daily_demand_rate,
        step_hours=step_hours,
        cycle_cost_rate=0.20,
    )
    try:
        result = run_user_side_bess_dispatch(dispatch_input)
    except RuntimeError:
        return None

    # 基线
    baseline_energy = sum(
        season.price[t] * season.load[t] * step_hours
        for t in range(len(season.load))
    )
    baseline_demand = daily_demand_rate * max(season.load)
    baseline_total = baseline_energy + baseline_demand

    daily_saving = baseline_total - result.total_cost

    # 等效循环次数 = 总放电量 / 额定容量
    total_discharge = sum(result.discharge_power) * step_hours
    cycles = total_discharge / bess.capacity if bess.capacity > 0 else 0

    return daily_saving, cycles, result


def evaluate_config(
    seasons: list[SeasonProfile],
    p_kw: float,
    cap_kwh: float,
    eta_ch: float,
    eta_dis: float,
    daily_demand_rate: float,
    max_cycles_per_day: float = 2.0,
    system_cost_per_wh: float = 1.2,
    opex_rate: float = 0.02,
    step_hours: float = 0.25,
) -> Candidate | None:
    """对一组 (功率, 容量) 参数跑全季评估"""
    bess = UserSideBESSParams(
        capacity=cap_kwh,
        soc_min=cap_kwh * 0.1,
        soc_max=cap_kwh * 0.9,
        p_ch_max=p_kw,
        p_dis_max=p_kw,
        eta_ch=eta_ch,
        eta_dis=eta_dis,
    )

    total_saving = 0.0
    total_days = 0
    total_cycles = 0.0
    details = {}

    for season in seasons:
        ret = run_season_dispatch(season, bess, daily_demand_rate, step_hours)
        if ret is None:
            return None
        saving, cycles, _ = ret

        # 循环次数约束: 如果超过上限，按比例缩减收益
        if cycles > max_cycles_per_day:
            saving *= max_cycles_per_day / cycles
            cycles = max_cycles_per_day

        total_saving += saving * season.days
        total_days += season.days
        total_cycles += cycles * season.days
        details[season.name] = {
            "daily_saving": round(saving, 2),
            "cycles": round(cycles, 2),
            "days": season.days,
        }

    avg_daily = total_saving / total_days if total_days > 0 else 0
    annual_rev = total_saving  # total_saving 已经乘了天数权重
    capex = cap_kwh * system_cost_per_wh * 1000
    opex = capex * opex_rate
    net_annual = annual_rev - opex
    payback = capex / net_annual if net_annual > 0 else float("inf")
    avg_cycles = total_cycles / total_days if total_days > 0 else 0

    return Candidate(
        power_mw=p_kw / 1000,
        capacity_mwh=cap_kwh / 1000,
        c_rate=p_kw / cap_kwh if cap_kwh > 0 else 0,
        daily_revenue=round(avg_daily, 2),
        annual_revenue=round(annual_rev, 2),
        opex=round(opex, 2),
        net_annual=round(net_annual, 2),
        capex=round(capex, 2),
        payback_years=round(payback, 1),
        cycles_per_day=round(avg_cycles, 2),
        season_details=details,
    )


def search_optimal_config(
    seasons: list[SeasonProfile],
    transformer_cap: float,
    demand_charge_rate: float = 48.0,
    billing_mode: str = "demand",  # "demand" | "capacity"
    eta_ch: float = 0.95,
    eta_dis: float = 0.95,
    max_cycles_per_day: float = 2.0,
    system_cost_per_wh: float = 1.2,
    opex_rate: float = 0.02,
    power_range: list[float] = None,
    hours_range: list[float] = None,
) -> list[dict]:
    """多季容量搜索"""
    if power_range is None:
        power_range = [500, 1000, 1500, 2000, 3000]
    if hours_range is None:
        hours_range = [2, 3, 4]

    # 按容量计费: 需量管理收益为 0，不优化 max_grid_import
    daily_demand_rate = demand_charge_rate / 30 if billing_mode == "demand" else 0.0

    candidates = []
    for p_kw in power_range:
        if p_kw > transformer_cap * 0.8:
            continue
        for hours in hours_range:
            cap_kwh = p_kw * hours
            c = evaluate_config(
                seasons, p_kw, cap_kwh, eta_ch, eta_dis,
                daily_demand_rate, max_cycles_per_day,
                system_cost_per_wh, opex_rate,
            )
            if c:
                candidates.append(c)

    candidates.sort(key=lambda x: x.net_annual, reverse=True)
    return candidates


# ─── 报告 ───────────────────────────────────────────────

def format_report(
    candidates: list[Candidate],
    billing_mode: str,
    system_cost_per_wh: float = 1.2,
    opex_rate: float = 0.02,
    top_n: int = 5,
) -> str:
    if not candidates:
        return "未找到可行配置。检查负荷数据、变压器容量和储能参数。"

    best = candidates[0]
    billing_label = "按需量计费" if billing_mode == "demand" else "按容量计费"

    lines = [
        f"# 工商业储能容量测算报告",
        f"计费方式: {billing_label} | 系统成本: {system_cost_per_wh}元/Wh",
        "",
        "## 推荐配置",
        f"- 功率: **{best.power_mw} MW**",
        f"- 容量: **{best.capacity_mwh} MWh**",
        f"- 充放电倍率: {best.c_rate:.2f}C",
        f"- 日均循环: {best.cycles_per_day:.1f} 次",
        "",
        "## 经济性",
        f"- 日均节省: ¥{best.daily_revenue:,.0f}",
        f"- 年毛收益: ¥{best.annual_revenue:,.0f}",
        f"- 年运维费: ¥{best.opex:,.0f} ({opex_rate*100:.0f}% CAPEX)",
        f"- 年净收益: ¥{best.net_annual:,.0f}",
        f"- 系统投资: ¥{best.capex:,.0f}",
        f"- 静态回收期: **{best.payback_years} 年**",
        "",
    ]

    # 分季明细
    if best.season_details:
        lines.append("## 分季测算")
        lines.append(f"{'季节':<8} {'天数':<6} {'日节省':<12} {'日循环':<8}")
        lines.append("-" * 38)
        for name, detail in best.season_details.items():
            lines.append(
                f"{name:<8} {detail['days']:<6} "
                f"¥{detail['daily_saving']:<11,.0f} {detail['cycles']:<8}"
            )
        lines.append("")

    # 候选方案
    lines.append("## 候选方案对比")
    lines.append(
        f"{'功率MW':<8} {'容量MWh':<8} {'倍率':<6} "
        f"{'日节省':<12} {'净年收益':<14} {'回收期':<8}"
    )
    lines.append("-" * 62)
    for c in candidates[:top_n]:
        lines.append(
            f"{c.power_mw:<8} {c.capacity_mwh:<8} {c.c_rate:<6.2f} "
            f"¥{c.daily_revenue:<11,.0f} ¥{c.net_annual:<13,.0f} "
            f"{c.payback_years:<8}"
        )

    # 底部说明
    lines.append("")
    lines.append("---")
    lines.append(
        "⚠ 注: 以上为典型日测算，未含税费/残值/需求响应/辅助服务等收益。"
        "实际项目需根据具体电价政策和负荷特性调整。"
    )

    return "\n".join(lines)


# ─── 示例数据 ───────────────────────────────────────────

def generate_sample_data() -> list[SeasonProfile]:
    """生成三季示例数据 (浙江大工业 96点)"""
    price_map = {"valley": 0.29, "flat": 0.67, "peak": 1.00, "sharp": 1.22}

    hourly_price_type = [
        "valley","valley","valley","valley","valley","valley","valley","valley",
        "peak","peak","peak","flat","flat","sharp","sharp","sharp",
        "peak","peak","flat","flat","peak","peak","sharp","valley",
    ]

    def make_season(name: str, days: int, scale: float):
        """制造一季数据，scale 调整负荷水平

        抖动用固定种子的 Random，不用内置 hash：Python 字符串 hash 每次进程启动都
        随机化（PYTHONHASHSEED），会导致同一命令两次跑出不同的经济性数值，
        无法作为回归基线。2026-11-11 实测：net_annual 两次跑差 2,885 元。
        """
        base = [300,280,260,250,240,280,400,600,
                800,850,820,780,750,720,700,680,
                650,620,700,850,900,880,750,500]
        rng = random.Random(20260101)  # 固定种子，保逐位可复现
        load = []
        for h in base:
            for _ in range(4):
                load.append(int((h + rng.randint(-25, 24)) * scale))
        price = []
        price_type_list = []
        for pt in hourly_price_type:
            for _ in range(4):
                price.append(price_map[pt])
                price_type_list.append(pt)
        return SeasonProfile(name=name, days=days, load=load, price=price, price_type=price_type_list)

    return [
        make_season("夏季", 122, 1.15),     # 夏季负荷高 (空调)
        make_season("冬季", 90, 1.05),
        make_season("过渡季", 118, 0.85),   # 春秋负荷低
    ]


# ─── CLI ────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="ESS Calculator v2 — 工商业储能容量测算")
    parser.add_argument("--sample", action="store_true", help="使用三季示例数据")
    parser.add_argument("--transformer", type=float, default=2000, help="变压器容量 kVA")
    parser.add_argument("--demand-rate", type=float, default=48.0, help="需量电价 元/kW/月")
    parser.add_argument("--billing", choices=["demand", "capacity"], default="demand",
                        help="demand=按需量计费, capacity=按容量计费")
    parser.add_argument("--cost", type=float, default=1.2, help="系统单位成本 元/Wh")
    parser.add_argument("--max-cycles", type=float, default=2.0, help="每日最大循环次数")
    parser.add_argument("--output", type=str, default="ess_report.json")
    parser.add_argument("--power", type=str, default="500,1000,1500,2000,3000",
                        help="搜索功率范围 kW (逗号分隔)")
    parser.add_argument("--hours", type=str, default="2,3,4",
                        help="搜索容量小时数 (逗号分隔)")
    args = parser.parse_args()

    if not args.sample:
        print("请使用 --sample 运行示例")
        sys.exit(1)

    seasons = generate_sample_data()
    power_range = [float(x) for x in args.power.split(",")]
    hours_range = [float(x) for x in args.hours.split(",")]

    print(f"数据: {sum(s.days for s in seasons)}天/年 ({', '.join(s.name for s in seasons)})")
    print(f"变压器: {args.transformer} kVA | 计费: {args.billing}")
    print(f"系统成本: {args.cost}元/Wh | 最大循环: {args.max_cycles}次/天\n")

    candidates = search_optimal_config(
        seasons=seasons,
        transformer_cap=args.transformer,
        demand_charge_rate=args.demand_rate,
        billing_mode=args.billing,
        max_cycles_per_day=args.max_cycles,
        system_cost_per_wh=args.cost,
        power_range=power_range,
        hours_range=hours_range,
    )

    report = format_report(candidates, args.billing, args.cost)
    print(report)

    if candidates:
        output = {
            "engine": "ele-trading v2 (multi-season)",
            "recommended": {
                "power_mw": candidates[0].power_mw,
                "capacity_mwh": candidates[0].capacity_mwh,
                "net_annual": candidates[0].net_annual,
                "payback_years": candidates[0].payback_years,
            },
            "candidates": [
                {
                    "power_mw": c.power_mw,
                    "capacity_mwh": c.capacity_mwh,
                    "c_rate": round(c.c_rate, 2),
                    "daily_revenue": c.daily_revenue,
                    "net_annual": c.net_annual,
                    "payback_years": c.payback_years,
                    "cycles_per_day": c.cycles_per_day,
                    "season_details": c.season_details,
                }
                for c in candidates[:10]
            ],
        }
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        print(f"\n详细结果 → {args.output}")


if __name__ == "__main__":
    main()
