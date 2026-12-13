# -*- coding: utf-8 -*-
"""回归测试用：对 20 个脏数据用例逐个跑校验层，输出判定。

用法：python tests\\probe_dirty.py [用例目录]
判定口径：明确报错 / 标注继续 / 未捕获异常（后者即失败）
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
BR = HERE.parent / "scripts" / "build_report.py"
CASES = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\LENOVO\.hanako\_tmp\data\dirty")

spec = importlib.util.spec_from_file_location("br", BR)
br = importlib.util.module_from_spec(spec)
spec.loader.exec_module(br)

counts = {"明确报错": 0, "标注继续": 0, "未捕获异常": 0}
print(f"{'file':28} {'判定':10} detail")
for f in sorted(CASES.glob("*.csv")):
    try:
        raw, enc = br.read_csv_smart(f)
        df, issues = br.validate(raw, allow_unknown=False, expected_days=None, enc=enc)
        s = br.aggregate(df)
        warns = [m for lv, r, fl, m in issues if lv == "WARN"]
        verdict = "标注继续" if warns else "通过"
        counts[verdict] = counts.get(verdict, 0) + 1
        detail = f"total={s['total']} days={s['days']}"
        if warns:
            detail += " | WARN: " + "；".join(warns)[:70]
        print(f"{f.name:28} {verdict:10} {detail}")
    except br.DataError as e:
        counts["明确报错"] += 1
        print(f"{f.name:28} {'明确报错':10} " + str(e).replace('\n', ' | ')[:110])
    except Exception as e:
        counts["未捕获异常"] += 1
        print(f"{f.name:28} {'未捕获异常':10} {type(e).__name__}: {str(e)[:70]}")

print("\n汇总:", counts)
