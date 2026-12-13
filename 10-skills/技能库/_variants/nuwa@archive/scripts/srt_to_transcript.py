#!/usr/bin/env python3
"""SRT/VTT字幕清洗为纯文本transcript。去时间戳/序号/HTML标签/重复行。"""
import sys, re
from pathlib import Path

def clean_srt(content: str) -> str:
    lines = content.strip().split('\n')
    texts = []
    for line in lines:
        line = line.strip()
        if re.match(r'^\d+$', line): continue
        if re.match(r'\d{2}:\d{2}:\d{2}', line): continue
        if not line: continue
        line = re.sub(r'<[^>]+>', '', line)
        if line: texts.append(line)
    deduped = []
    for t in texts:
        if not deduped or t != deduped[-1]: deduped.append(t)
    return '\n\n'.join(deduped)

def main():
    if len(sys.argv) < 2:
        print("用法: python3 srt_to_transcript.py <input.srt> [output.txt]"); sys.exit(1)
    inp = Path(sys.argv[1])
    if not inp.exists(): print(f"文件不存在: {inp}"); sys.exit(1)
    out = Path(sys.argv[2]) if len(sys.argv) >= 3 else inp.parent / f"{inp.stem}_transcript.txt"
    content = inp.read_text(encoding='utf-8')
    transcript = clean_srt(content)
    out.write_text(transcript, encoding='utf-8')
    print(f"OK: {out} ({len(transcript)} chars)")

if __name__ == '__main__': main()
