# -*- coding: utf-8 -*-
"""fix_tables.py — 自动合并表格表头的 group 单元格（表头+其后空列→跨列），修复表头与数据列不对齐。"""
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

def fix_header(table):
    ncol=len(table.columns)
    ci=0
    while ci<ncol:
        cell=table.cell(0,ci)
        if cell.text.strip():
            j=ci+1
            while j<ncol and not table.cell(0,j).text.strip():
                j+=1
            end=j-1
            if end>ci:
                try: table.cell(0,ci).merge(table.cell(0,end))
                except Exception as e: print('  merge err',ci,end,e)
            ci=j
        else:
            ci+=1

def main(path):
    prs=Presentation(path)
    merged=0
    for si,sl in enumerate(prs.slides):
        for sh in sl.shapes:
            if sh.shape_type==MSO_SHAPE_TYPE.TABLE:
                before=len(sh.table.columns)
                fix_header(sh.table)
                merged+=1
                print(f'  slide{si+1} 表 {before}列 header合并完成')
    prs.save(path)
    print('saved',path,'处理表格数',merged)

if __name__=='__main__':
    main(r'./工商业储能产品价格会议_布局优化.pptx')
