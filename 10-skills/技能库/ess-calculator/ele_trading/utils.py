"""Minimal utils extracted from ele-trading — only what ess-calculator needs."""
from pulp import LpStatus


def check_pulp_status(model, context: str = "dispatch") -> None:
    """检查 PuLP 求解状态，非 Optimal 则抛出 RuntimeError。"""
    status = LpStatus[model.status]
    if status != "Optimal":
        raise RuntimeError(f"{context} failed: {status}")


def clean_value(val):
    """安全获取 PuLP 变量值，None → 0.0。"""
    if val is None:
        return 0.0
    try:
        v = float(val)
        return 0.0 if abs(v) < 1e-9 else v
    except (TypeError, ValueError):
        return 0.0
