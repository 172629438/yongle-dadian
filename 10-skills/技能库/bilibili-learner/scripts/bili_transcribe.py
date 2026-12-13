"""用faster-whisper转写B站视频为文字"""
import sys, os
from faster_whisper import WhisperModel

def transcribe(video_path, output_dir=None):
    print("🔄 加载语音识别模型...")
    # 用 tiny 模型（最快，~150MB，第一次会下载）
    model = WhisperModel("tiny", device="cpu", compute_type="int8")

    print("🎤 正在转写音频...")
    segments, info = model.transcribe(video_path, language="zh", beam_size=1)

    print(f"   检测到语言: {info.language} (概率: {info.language_probability:.2%})")

    # 收集结果
    text_parts = []
    ts_lines = []
    for seg in segments:
        start = f"{int(seg.start//60):02d}:{int(seg.start%60):02d}"
        text_parts.append(seg.text.strip())
        ts_lines.append(f"[{start}] {seg.text.strip()}")

    full_text = " ".join(text_parts)
    ts_text = "\n".join(ts_lines)

    print(f"✅ 转录完成! 共 {len(text_parts)} 段, {len(full_text)} 字")
    print(f"\n📖 预览:")
    print("-" * 40)
    preview = full_text[:300] + "..." if len(full_text) > 300 else full_text
    print(preview)

    # 保存文件
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        base = os.path.splitext(os.path.basename(video_path))[0]

        # 纯文本
        raw_path = os.path.join(output_dir, f"{base}_转写.txt")
        with open(raw_path, 'w', encoding='utf-8') as f:
            f.write(full_text)
        print(f"\n📄 保存到: {raw_path}")

        # 带时间戳
        ts_path = os.path.join(output_dir, f"{base}_转写_时间戳.txt")
        with open(ts_path, 'w', encoding='utf-8') as f:
            f.write(ts_text)
        print(f"📄 保存到: {ts_path}")

    return full_text

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python bili_transcribe.py {视频路径}")
        sys.exit(1)
    video = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.getcwd(), 'bili_temp')

    if not os.path.exists(video):
        print(f"❌ 找不到文件: {video}")
        sys.exit(1)

    transcribe(video, out)