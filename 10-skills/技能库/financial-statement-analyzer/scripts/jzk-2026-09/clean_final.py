# -*- coding: utf-8 -*-
"""WORK → FINAL：容器清理（缩略图/元数据/WPS 痕迹/语言标签）+ 元数据重写。"""
import zipfile, re, os, datetime, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

WORK = r"C:\Users\LENOVO\.hanako\_tmp\jzk_sep\work_2026-09.docx"
FINAL = r"D:\DSwork\reports\聚之凯2026年9月财务数据分析报告.docx"
DOC_TITLE = "聚之凯2026年9月财务数据分析报告"
PAGES = 4  # 渲染实测页数

z = zipfile.ZipFile(WORK)
parts = {n: z.read(n) for n in z.namelist() if not n.endswith('/')}
z.close()

# ---- 全包扫描残留 ----
print("--- 残留扫描 ---")
for n in sorted(parts):
    if n.endswith(('.xml', '.rels')):
        s = parts[n].decode('utf-8', errors='ignore')
        for token in ('ja-JP', 'python-docx', 'WPS'):
            if token in s:
                print("  ", n, "contains", token)

# ---- core.xml 重写 ----
body_text = re.sub(r'<[^>]+>', '', parts['word/document.xml'].decode('utf-8'))
cjk = len(re.findall(r'[\u4e00-\u9fff]', body_text))
latin = len(re.findall(r'[A-Za-z0-9][A-Za-z0-9,.\-%]*', body_text))
chars = len(re.sub(r'\s', '', body_text))

now = datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')
parts['docProps/core.xml'] = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"'
    ' xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/"'
    ' xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
    '<dc:title>%s</dc:title>'
    '<dc:creator>苏州聚之凯传动科技有限公司</dc:creator>'
    '<cp:lastModifiedBy>苏州聚之凯传动科技有限公司</cp:lastModifiedBy>'
    '<dcterms:created xsi:type="dcterms:W3CDTF">%s</dcterms:created>'
    '<dcterms:modified xsi:type="dcterms:W3CDTF">%s</dcterms:modified>'
    '<cp:revision>1</cp:revision></cp:coreProperties>' % (DOC_TITLE, now, now)).encode('utf-8')

# ---- app.xml 重写 ----
parts['docProps/app.xml'] = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"'
    ' xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
    '<Template>Normal.dotm</Template><Pages>%d</Pages><Words>%d</Words><Characters>%d</Characters>'
    '<Lines>0</Lines><Paragraphs>0</Paragraphs><ScaleCrop>false</ScaleCrop><LinksUpToDate>false</LinksUpToDate>'
    '<CharactersWithSpaces>%d</CharactersWithSpaces><DocSecurity>0</DocSecurity></Properties>'
    % (PAGES, cjk + latin, chars, chars)).encode('utf-8')

# ---- 缩略图删除 + rels 关系清理 ----
removed = []
if 'docProps/thumbnail.jpeg' in parts:
    parts.pop('docProps/thumbnail.jpeg')
    removed.append('docProps/thumbnail.jpeg')
parts['_rels/.rels'] = re.sub(
    rb'<Relationship [^>]*Type="[^"]*metadata/thumbnail"[^>]*/>', b'',
    parts['_rels/.rels'])

# ---- settings.xml 语言标签 ----
if 'word/settings.xml' in parts:
    parts['word/settings.xml'] = (parts['word/settings.xml'].decode('utf-8')
                                  .replace('w:eastAsia="ja-JP"', 'w:eastAsia="zh-CN"')
                                  .encode('utf-8'))

# ---- 打包 FINAL（[Content_Types].xml 保证首位）----
order = list(parts.keys())
if '[Content_Types].xml' in order:
    order.remove('[Content_Types].xml')
    order.insert(0, '[Content_Types].xml')
tmp = FINAL + '.tmp'
with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in order:
        z.writestr(n, parts[n])
os.replace(tmp, FINAL)

print("--- 处理结果 ---")
print("removed:", removed)
print("FINAL saved:", FINAL, os.path.getsize(FINAL), "bytes | 字数", cjk + latin)
