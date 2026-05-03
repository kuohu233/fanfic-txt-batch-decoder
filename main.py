import os
import argparse
from charset_normalizer import from_bytes

# 用法：
# python main.py [--input] [--output_dir]
# e.g. python main.py --input \lite-test

# 确定路径
input_dir = os.getcwd()

parser = argparse.ArgumentParser(
    description="Batch decode txt files and convert to UTF-8"
)

parser.add_argument(
    "--input",
    default=os.getcwd(),
    help="Input directory (default: current directory)"
)

parser.add_argument(
    "--output",
    help="Output directory (default: input_dir_decoded)"
)

args = parser.parse_args()

input_dir = args.input
output_dir = args.output or input_dir.rstrip("/\\") + "_decoded"

os.makedirs(output_dir, exist_ok=True)

# 解码 - 检测，解码，重写
def detect_encoding(raw_bytes):
    result = from_bytes(raw_bytes).best()
    if result:
        return str(result.encoding)
    return None


def is_chinese_char(ch):
    return '\u4e00' <= ch <= '\u9fff'


def chinese_ratio(text):
    if not text:
        return 0
    total = len(text)
    chinese = sum(1 for c in text if is_chinese_char(c))
    return chinese / total


def decode_file(file_path):
    with open(file_path, "rb") as f:
        raw = f.read()

    candidates = []

    encodings_to_try = [
        "gb18030",
        "gbk",
        "gb2312",
        "big5",
        "utf-8",
        "utf-8-sig",
        "utf-16",
        "cp1252",
        "latin1",
    ]

    # First pass: strict decoding (no errors ignored)
    for enc in encodings_to_try:
        try:
            text = raw.decode(enc)
            chinese = chinese_ratio(text)

            if enc in ("gb18030", "gbk", "gb2312", "big5"):
                score = chinese + 1.0
            else:
                score = chinese

            candidates.append((score, enc, text, chinese))
        except Exception:
            continue

    # Fallback: lenient decoding if nothing worked
    if not candidates:
        for enc in encodings_to_try:
            try:
                text = raw.decode(enc, errors="ignore")
                chinese = chinese_ratio(text)
                candidates.append((chinese, enc, text, chinese))
            except Exception:
                continue

    if not candidates:
        return raw.decode("utf-8", errors="ignore")

    best = max(candidates, key=lambda x: x[0])
    print(f"  → Selected: {best[1]} (chinese_ratio={best[3]:.2f})")
    return best[2]

def process_files():
    for filename in os.listdir(input_dir):
        if not filename.lower().endswith(".txt"):
            continue

        input_path = os.path.join(input_dir, filename)
        output_path = os.path.join(output_dir, filename)

        if not os.path.isfile(input_path):
            continue

        try:
            content = decode_file(input_path)

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Converted: {filename}")
        except Exception as e:
            print(f"Failed: {filename} | Error: {e}")


if __name__ == "__main__":
    print(f"Input Dir : {input_dir}")
    print(f"Output Dir: {output_dir}")
    process_files()
    print("All files processed.")