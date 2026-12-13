# -*- coding: utf-8 -*-
"""Word COM 渲染 docx → PDF（独立进程，不影响用户已开 Word）。"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import win32com.client as wc
import pythoncom

def convert(src, dst):
    pythoncom.CoInitialize()
    app = wc.DispatchEx("Word.Application")
    try:
        app.Visible = False
        app.DisplayAlerts = 0
        doc = app.Documents.Open(src, ReadOnly=True, AddToRecentFiles=False, ConfirmConversions=False)
        try:
            doc.SaveAs2(dst, FileFormat=17)  # 17 = wdFormatPDF
        finally:
            doc.Close(False)
    finally:
        try:
            app.Quit()
        except Exception as e:
            print("(app.Quit warn:", e, ")")
    del app
    pythoncom.CoUninitialize()

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    convert(src, dst)
    print("OK", dst, os.path.getsize(dst), "bytes")
