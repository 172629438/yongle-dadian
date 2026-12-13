"""
飞书多维表格 - 列出未投稿稿件

凭据：从环境变量读（2026-12-07 安全整改，原先明文硬编码）。
  set FEISHU_BASE_TOKEN=...
  set FEISHU_TABLE_ID=tbl...
"""
import json, os, subprocess, sys

BASE_TOKEN = os.environ.get("FEISHU_BASE_TOKEN", "")
TABLE_ID = os.environ.get("FEISHU_TABLE_ID", "")
if not BASE_TOKEN or not TABLE_ID:
    sys.exit("缺凭据：请先设环境变量 FEISHU_BASE_TOKEN 与 FEISHU_TABLE_ID（不要写回脚本）")

def run():
    """列出最近未投稿的稿件"""
    result = subprocess.run(
        ["lark-cli", "base", "+record-list",
         "--base-token", BASE_TOKEN,
         "--table-id", TABLE_ID,
         "--limit", "200",
         "--format", "json"],
        capture_output=True, text=True, timeout=30
    )
    data = json.loads(result.stdout)
    items = data['data']['data']
    fields = data['data']['fields']
    field_index = {name: i for i, name in enumerate(fields)}
    
    output = []
    for it in reversed(items):
        seq = str(it[field_index['序号']])
        submit = it[field_index['是否投稿']]
        attach = it[field_index['附件_01_word/pdf']]
        
        if not attach or submit == ['是']:
            continue
        
        author = it[field_index['投稿人_01_word/pdf']] or \
                 it[field_index['投稿人_03_表单填写']] or '无'
        date = it[field_index['报送时间']]
        attach_name = attach[0].get('name', '?')
        file_token = attach[0].get('file_token', '')
        
        output.append({
            "seq": seq,
            "author": author,
            "date": str(date),
            "file_name": attach_name,
            "file_token": file_token,
        })
    
    return output[:10]  # 最多返回10条

if __name__ == "__main__":
    records = run()
    for r in records:
        print(f"序号 {r['seq']:>3} | {r['author']} | {r['date']}")
        print(f"         | 附件: {r['file_name']}")
        print("-" * 70)
