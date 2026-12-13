"""pdf_forms 技能链自检：造一份带可填字段的 PDF，跑 check -> extract -> fill -> 回读。

用法（在本目录或任意位置）：
    python selftest.py [--keep]

通过标准：末尾打印 SELFTEST PASS，且回读值与写入值一致。
不依赖外部样本文件，PDF 在临时目录现造现用。
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def build_form(path):
    from pypdf import PdfWriter, PdfReader
    from pypdf.generic import (
        DictionaryObject, NameObject, TextStringObject, NumberObject, ArrayObject,
    )

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    refs = []
    for name, rect in (("last_name", [100, 600, 300, 620]), ("company", [100, 560, 300, 580])):
        f = DictionaryObject()
        f.update({
            NameObject("/Type"): NameObject("/Annot"),
            NameObject("/Subtype"): NameObject("/Widget"),
            NameObject("/FT"): NameObject("/Tx"),
            NameObject("/T"): TextStringObject(name),
            NameObject("/Rect"): ArrayObject([NumberObject(v) for v in rect]),
            NameObject("/F"): NumberObject(4),
            NameObject("/DA"): TextStringObject("/Helv 0 Tf 0 g"),
        })
        refs.append(writer._add_object(f))
    page = writer.pages[0]
    page[NameObject("/Annots")] = ArrayObject(refs)
    acro = DictionaryObject()
    acro.update({
        NameObject("/Fields"): ArrayObject(refs),
        NameObject("/DA"): TextStringObject("/Helv 0 Tf 0 g"),
    })
    writer._root_object[NameObject("/AcroForm")] = acro
    with open(path, "wb") as fh:
        writer.write(fh)
    return sorted((PdfReader(path).get_fields() or {}).keys())


def run(args):
    p = subprocess.run([PY] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        print("FAILED:", os.path.basename(args[0]), "rc =", p.returncode)
        print(p.stdout[-1500:])
        print(p.stderr[-1500:])
        raise SystemExit(1)
    return p.stdout.strip()


def main():
    keep = "--keep" in sys.argv
    tmp = tempfile.mkdtemp(prefix="pdfforms-selftest-")
    try:
        src = os.path.join(tmp, "sample_form.pdf")
        info = os.path.join(tmp, "field_info.json")
        values = os.path.join(tmp, "field_values.json")
        out = os.path.join(tmp, "filled.pdf")

        print("== build form ==")
        names = build_form(src)
        print("  fields:", names)
        if names != ["company", "last_name"]:
            raise SystemExit("unexpected field set")
        print("SELFTEST FAIL" if False else "  ok")

        print("== check_fillable_fields ==")
        line = run([os.path.join(HERE, "check_fillable_fields.py"), src])
        print("  ", line)
        if "has fillable form fields" not in line or "does not" in line:
            raise SystemExit("wrong branch detected")

        print("== extract_form_field_info ==")
        print("  ", run([os.path.join(HERE, "extract_form_field_info.py"), src, info]))
        data = json.load(open(info, encoding="utf-8"))
        print("  parsed:", [(f["field_id"], f["type"], f["page"]) for f in data])

        print("== write values ==")
        vals = [
            {"field_id": "last_name", "description": "姓氏", "page": 1, "value": "张"},
            {"field_id": "company", "description": "公司", "page": 1, "value": "LONGi"},
        ]
        json.dump(vals, open(values, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("   ok")

        print("== fill_fillable_fields ==")
        run([os.path.join(HERE, "fill_fillable_fields.py"), src, values, out])
        print("   filled:", os.path.getsize(out), "bytes")

        print("== read back ==")
        from pypdf import PdfReader
        got = PdfReader(out).get_fields() or {}
        got_map = {k: v.get("/V") for k, v in got.items()}
        print("  ", got_map)
        assert got_map.get("last_name") == "张", "last_name mismatch"
        assert got_map.get("company") == "LONGi", "company mismatch"

        print("SELFTEST PASS")
    finally:
        if keep:
            print("kept:", tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
