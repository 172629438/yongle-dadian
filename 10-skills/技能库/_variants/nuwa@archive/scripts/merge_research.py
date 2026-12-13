#!/usr/bin/env python3
"""合并6个Agent调研结果，生成Phase 1.5调研Review摘要表格。"""
import sys, re
from pathlib import Path

AGENTS = {'01-writings':'著作','02-conversations':'对话','03-expression-dna':'表达','04-external-views':'他者','05-decisions':'决策','06-timeline':'时间线'}

def main():
    if len(sys.argv) < 2: print("用法: python3 merge_research.py <skill目录>"); sys.exit(1)
    rd = Path(sys.argv[1]) / 'references' / 'research'
    if not rd.exists(): print(f"目录不存在: {rd}"); sys.exit(1)
    
    print(f"{'Agent':<12} {'来源数':<8} {'关键发现'}")
    print("-" * 50)
    for key, label in AGENTS.items():
        f = rd / f"{key}.md"
        if not f.exists():
            print(f"{label:<12} {'缺失':<8}")
            continue
        content = f.read_text(encoding='utf-8')
        urls = len(set(re.findall(r'https?://[^\s\)]+', content)))
        heads = re.findall(r'^##\s+(.+)$', content, re.MULTILINE)[:2]
        print(f"{label:<12} {urls:<8} {'; '.join(heads) if heads else '(无标题)'}")

if __name__ == '__main__': main()
