import os
from charset_normalizer import from_bytes

# 调试脚本：分析文件的编码
def debug_file(file_path):
    with open(file_path, "rb") as f:
        raw = f.read()

    print(f"File: {file_path}")
    print(f"File size: {len(raw)} bytes")
    print(f"First 100 bytes (hex): {raw[:100].hex()}")
    print()

    # 用 charset_normalizer 检测
    results = from_bytes(raw)
    print("Charset_normalizer results:")
    for result in results:
        print(f"  {result.encoding}: confidence={result.encoding_confidence:.2f}")
    print()

    # 手动尝试每个编码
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

    print("Manual decode attempts:")
    for enc in encodings_to_try:
        try:
            text = raw.decode(enc)
            # 显示前50个字符
            preview = text[:50].replace('\n', '\\n')
            print(f"  {enc:12} -> {preview}")
        except Exception as e:
            print(f"  {enc:12} -> ERROR: {type(e).__name__}")

if __name__ == "__main__":
    # 使用要检查的文件路径
    import sys
    if len(sys.argv) > 1:
        debug_file(sys.argv[1])
    else:
        print("Usage: python debug.py <file_path>")
