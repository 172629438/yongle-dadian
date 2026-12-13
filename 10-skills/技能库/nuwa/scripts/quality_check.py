#!/usr/bin/env python3
"""自动检查SKILL.md是否通过Phase 4质量标准。"""
import sys, re
from pathlib import Path

def check_models(content): 
    c = len(re.findall(r'^###\s+(?:模型|Model)\s*\d', content, re.MULTILINE))
    return c, 3 <= c <= 7

def check_limits(content): 
    return bool(re.search(r'局限|失效|不适用|盲区', content, re.IGNORECASE))

def check_dna(content):
    return len(re.findall(r'句式|词汇|语气|幽默|节奏|确定性|引用', content)) >= 3

def check_boundary(content):
    return len(re.findall(r'^[-*]\s+', content[content.find('诚实边界'):content.find('##', content.find('诚实边界')+1)] if '诚实边界' in content else '')) >= 3

def main():
    if len(sys.argv) < 2: print("用法: python3 quality_check.py <SKILL.md>"); sys.exit(1)
    content = Path(sys.argv[1]).read_text(encoding='utf-8')
    
    checks = [
        ("心智模型3-7个", *check_models(content)),
        ("有局限性标注", check_limits(content), None),
        ("表达DNA≥3项", check_dna(content), None),
        ("诚实边界≥3条", check_boundary(content), None),
    ]
    
    for name, result, detail in checks:
        status = "PASS" if result else "FAIL"
        extra = f" ({detail})" if detail else ""
        print(f"[{status}] {name}{extra}")

if __name__ == '__main__': main()
