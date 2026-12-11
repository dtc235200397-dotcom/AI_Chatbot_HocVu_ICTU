import json
from collections import defaultdict

# Đọc dữ liệu gốc
with open(
    "data/processed/quy_che_dao_tao_515.json",
    "r",
    encoding="utf-8"
) as file:
    articles = json.load(file)

# Đọc dữ liệu Chunk
with open(
    "data/processed/chunks_v2.json",
    "r",
    encoding="utf-8"
) as file:
    chunks = json.load(file)

# Gom Chunk theo từng Điều
chunks_by_article = defaultdict(list)

for chunk in chunks:
    chunks_by_article[chunk["article_number"]].append(chunk)

print("===== KIỂM TRA NỘI DUNG THEO ĐIỀU =====")

for article in articles:
    number = article["article_number"]

    original_lines = [
        item["text"].strip()
        for item in article["content_lines"]
        if not item["text"].strip().startswith("Điều ")
    ]

    chunk_lines = []

for chunk in chunks_by_article[number]:

    # Thêm tiêu đề vào dữ liệu kiểm tra
    chunk_lines.append(chunk["title"].strip())

    # Thêm nội dung Chunk
    chunk_lines.extend(
        line.strip()
        for line in chunk["content"].split("\n")
    )

    missing_lines = [
        line for line in original_lines
        if line not in chunk_lines
    ]

    print(
        f"Điều {number}:",
        "ĐẠT" if not missing_lines else "CẦN KIỂM TRA"
    )

    if missing_lines:
        for line in missing_lines:
            print("  Nội dung chưa tìm thấy:", line)

print("\n===== HOÀN THÀNH KIỂM TRA =====")
