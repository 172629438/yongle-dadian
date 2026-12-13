# -*- coding: utf-8 -*-
"""回归测试用：生成 20 种脏数据用例（每种一个独立文件）。

用法：python tests\\gen_dirty_cases.py [输出目录]
默认输出：%HANAKO%\\_tmp\\data\\dirty
配套：python tests\\probe_dirty.py [用例目录]
"""
import pathlib
import sys

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\LENOVO\.hanako\_tmp\data\dirty")
OUT.mkdir(parents=True, exist_ok=True)
HEAD = "date,alarm_type,severity,count\n"


def w(name, text, enc="utf-8"):
    p = OUT / name
    p.write_text(text, encoding=enc)
    return p


BASE = [
    ("2026-10-20", "离线", "严重", 2), ("2026-10-20", "离线", "提示", 5),
    ("2026-10-20", "高温", "严重", 1), ("2026-10-20", "高温", "提示", 4),
    ("2026-10-21", "离线", "严重", 3), ("2026-10-21", "离线", "提示", 6),
    ("2026-10-21", "高温", "严重", 1), ("2026-10-21", "高温", "提示", 5),
    ("2026-10-22", "离线", "严重", 2), ("2026-10-22", "离线", "提示", 7),
    ("2026-10-22", "高温", "严重", 0), ("2026-10-22", "高温", "提示", 6),
]


def rows(rs):
    return HEAD + "".join(f"{d},{t},{s},{c}\n" for d, t, s, c in rs)


cases = [
    ("01-missing-day.csv", rows(BASE[:4]), "utf-8"),
    ("02-count-null.csv", HEAD + "2026-10-20,离线,严重,\n2026-10-20,离线,提示,5\n", "utf-8"),
    ("03-severity-null.csv", HEAD + "2026-10-20,离线,严重,2\n2026-10-20,离线,,5\n", "utf-8"),
    ("04-date-null.csv", HEAD + "2026-10-20,离线,严重,2\n,离线,提示,5\n", "utf-8"),
    ("05-type-null.csv", HEAD + "2026-10-20,离线,严重,2\n2026-10-20,,提示,5\n", "utf-8"),
    ("06-duplicate.csv", HEAD + "2026-10-20,离线,严重,2\n2026-10-20,离线,严重,2\n", "utf-8"),
    ("07-detail-rows.csv", "date,alarm_type,severity\n2026-10-20,离线,严重\n2026-10-20,离线,严重\n2026-10-20,高温,提示\n", "utf-8"),
    ("08-tz-timestamp.csv", HEAD + "2026-10-20T00:00:00+08:00,离线,严重,2\n2026-10-20T08:00:00+08:00,离线,提示,5\n", "utf-8"),
    ("09-utc-mixed.csv", HEAD + "2026-10-20T16:00:00Z,离线,严重,2\n2026-10-21,离线,提示,5\n", "utf-8"),
    ("10-negative-count.csv", HEAD + "2026-10-20,离线,严重,-3\n2026-10-20,离线,提示,5\n", "utf-8"),
    ("11-huge-count.csv", HEAD + "2026-10-20,离线,严重,999999\n2026-10-20,离线,提示,5\n", "utf-8"),
    ("12-float-count.csv", HEAD + "2026-10-20,离线,严重,3.7\n2026-10-20,离线,提示,5\n", "utf-8"),
    ("13-string-count.csv", HEAD + "2026-10-20,离线,严重,3条\n2026-10-20,离线,提示,5\n", "utf-8"),
    ("14-header-only.csv", HEAD, "utf-8"),
    ("15-zero-byte.csv", "", "utf-8"),
    ("16-single-day.csv", rows(BASE[:4]), "utf-8"),
    ("17-gbk.csv", rows(BASE[:4]), "gbk"),
    ("18-space-column.csv", "date, alarm_type,severity,count\n2026-10-20,离线,严重,2\n", "utf-8"),
    ("19-severity-synonym.csv", HEAD + "2026-10-20,离线,高危,2\n2026-10-20,离线,提示,5\n", "utf-8"),
    ("20-mixed-date-format.csv", HEAD + "2026/10/20,离线,严重,2\n2026-10-21,离线,提示,5\n", "utf-8"),
]

for name, text, enc in cases:
    w(name, text, enc)
print(f"generated {len(cases)} cases -> {OUT}")
