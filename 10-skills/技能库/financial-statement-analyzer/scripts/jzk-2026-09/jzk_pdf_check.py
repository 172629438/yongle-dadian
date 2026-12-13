# -*- coding: utf-8 -*-
"""dump PDF spans（pt 单位），用于折行/越界人工判定。"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import fitz

def dump(pdf, page=None, y_lo=-1, y_hi=99999):
    d = fitz.open(pdf)
    pages = range(len(d)) if page is None else [page - 1]
    for pi in pages:
        p = d[pi]
        print("===== PAGE %d / %d =====" % (pi + 1, len(d)))
        rows = []
        for b in p.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                for s in l['spans']:
                    x0, y0, x1, y1 = s['bbox']
                    if y_lo <= y0 <= y_hi and s['text'].strip():
                        rows.append((round(y0, 1), round(x0, 1), round(x1, 1), round(s['size'], 1), s['font'], s['text']))
        rows.sort(key=lambda r: (r[0], r[1]))
        for r in rows:
            print("y=%6.1f x=%6.1f-%6.1f sz=%4.1f %-22s | %s" % (r[0], r[1], r[2], r[3], r[4][:22], r[5][:64]))

if __name__ == "__main__":
    pdf = sys.argv[1]
    page = int(sys.argv[2]) if len(sys.argv) > 2 else None
    y_lo = float(sys.argv[3]) if len(sys.argv) > 3 else -1
    y_hi = float(sys.argv[4]) if len(sys.argv) > 4 else 99999
    dump(pdf, page, y_lo, y_hi)
