# -*- coding: utf-8 -*-
"""聚之凯 2026-09 财务数据提取：全量 dump 两份 xlsx，供口径判定与报告生成。"""
import openpyxl, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE = r"C:\Users\LENOVO\Desktop\1"

def dump(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    out = {}
    for ws in wb.worksheets:
        rows = []
        for r in ws.iter_rows():
            vals = []
            for c in r:
                v = c.value
                if v is not None:
                    vals.append({"col": c.column - 1, "row": c.row, "v": v})
            if vals:
                rows.append(vals)
        out[ws.title] = rows
    return out

for name, fn in [("IS", "利润表202609.xlsx"), ("BS", "资产负债表202609.xlsx")]:
    print("=" * 70)
    print("FILE:", fn)
    data = dump(BASE + "\\" + fn)
    for sheet, rows in data.items():
        print("--- SHEET:", sheet)
        for r in rows:
            print(r)
