# srt_to_txt.py
"""把 SRT 字幕转换成纯文本 TXT。"""
import argparse
import re
from pathlib import Path


def srt_to_text(srt_path: Path) -> str:
    """读取 SRT，去掉序号和时间戳，每条字幕拼成一行，返回纯文本。"""
    content = srt_path.read_text(encoding="utf-8")
    # 按空行分割成字幕块
    blocks = re.split(r"\n\s*\n", content.strip())

    lines = []
    for block in blocks:
        block_lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not block_lines:
            continue
        # 跳过纯数字的序号行、含 --> 的时间戳行，剩下的就是字幕文本
        text_parts = [
            ln for ln in block_lines
            if not ln.isdigit() and "-->" not in ln
        ]
        if text_parts:
            lines.append(" ".join(text_parts))

    return "\n".join(lines)


def convert(srt_path: Path, txt_path: Path) -> Path:
    """读取 SRT，写出 TXT。"""
    text = srt_to_text(srt_path)
    txt_path.parent.mkdir(parents=True, exist_ok=True)
    txt_path.write_text(text, encoding="utf-8")
    return txt_path


def main():
    parser = argparse.ArgumentParser(description="把 SRT 字幕转换成纯文本 TXT")
    parser.add_argument("srt", type=Path, help="输入 SRT 字幕文件路径")
    parser.add_argument(
        "--output", "-o",
        type=Path,
        default=None,
        help="输出 TXT 路径，默认与 SRT 同名同目录",
    )
    args = parser.parse_args()

    srt_path = Path(args.srt)
    if not srt_path.exists():
        raise FileNotFoundError(f"SRT 文件不存在: {srt_path}")

    txt_path = args.output or srt_path.with_suffix(".txt")
    convert(srt_path, txt_path)
    print(f"文本已生成: {txt_path}")


if __name__ == "__main__":
    main()
