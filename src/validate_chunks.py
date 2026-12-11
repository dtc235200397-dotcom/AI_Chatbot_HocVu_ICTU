
import json
from pathlib import Path
from collections import defaultdict


# ==================================================
# 1. ĐỌC DỮ LIỆU CHUNK
# ==================================================

input_path = Path("data/processed/chunks_v5.json")

with open(input_path, "r", encoding="utf-8") as file:
    chunks = json.load(file)

print("=" * 55)
print("KIỂM TRA CHẤT LƯỢNG DỮ LIỆU CHUNK")
print("=" * 55)

print("Tổng số Chunk:", len(chunks))


# ==================================================
# 2. KHỞI TẠO CÁC DANH SÁCH KIỂM TRA
# ==================================================

chunk_ids = []
article_chunks = defaultdict(list)

empty_chunks = []
short_chunks = []
missing_metadata = []
invalid_pages = []
suspicious_content = []
long_chunks = []


# Các trường bắt buộc phải có
required_fields = [
    "chunk_id",
    "document",
    "article_number",
    "title",
    "pages",
    "original_content",
    "content",
    "source_file"
]


# ==================================================
# 3. KIỂM TRA TỪNG CHUNK
# ==================================================

for chunk in chunks:

    chunk_id = chunk.get("chunk_id", "UNKNOWN")

    # Kiểm tra ID
    chunk_ids.append(chunk_id)

    # Kiểm tra metadata
    missing = [
        field for field in required_fields
        if field not in chunk or chunk[field] is None
    ]

    if missing:
        missing_metadata.append((chunk_id, missing))

    # Kiểm tra nội dung
    content = chunk.get("content", "")
    original_content = chunk.get("original_content", "")

    if not isinstance(content, str) or not content.strip():
        empty_chunks.append(chunk_id)
        continue

    if not isinstance(original_content, str) or not original_content.strip():
        empty_chunks.append(chunk_id)

    # Kiểm tra Chunk quá ngắn
    if len(content.strip()) < 30:
        short_chunks.append((chunk_id, len(content)))

    # Kiểm tra Chunk quá dài để xem xét thủ công
    if len(content) > 3000:
        long_chunks.append((chunk_id, len(content)))

    # Kiểm tra trang nguồn
    pages = chunk.get("pages")

    if (
        not isinstance(pages, list)
        or not pages
        or any(not isinstance(page, int) or page < 1 for page in pages)
    ):
        invalid_pages.append(chunk_id)

    # Gom Chunk theo Điều
    article_number = chunk.get("article_number")

    if article_number is not None:
        article_chunks[str(article_number)].append(chunk_id)

    # Tìm dấu hiệu lỗi ký tự
    if "\ufffd" in content:
        suspicious_content.append(
            (chunk_id, "Có ký tự lỗi �")
        )

    # Tìm dấu hiệu nội dung có thể bị cắt
    if content.rstrip().endswith(("...", "…")):
        suspicious_content.append(
            (chunk_id, "Nội dung kết thúc bằng dấu ba chấm")
        )


# ==================================================
# 4. KIỂM TRA ID TRÙNG LẶP
# ==================================================

duplicate_ids = []

for chunk_id in set(chunk_ids):
    if chunk_ids.count(chunk_id) > 1:
        duplicate_ids.append(chunk_id)


# ==================================================
# 5. KIỂM TRA SỐ ĐIỀU
# ==================================================

expected_articles = {str(i) for i in range(1, 34)}

actual_articles = set(article_chunks.keys())

missing_articles = sorted(
    expected_articles - actual_articles,
    key=int
)


# ==================================================
# 6. IN KẾT QUẢ KIỂM TRA
# ==================================================

def print_section(title, data):
    print("\n" + "-" * 55)
    print(title)
    print("-" * 55)

    if not data:
        print("Không phát hiện vấn đề.")
    else:
        for item in data:
            print(item)


print_section("1. ID BỊ TRÙNG", duplicate_ids)

print_section("2. CHUNK RỖNG", empty_chunks)

print_section("3. CHUNK NGẮN DƯỚI 30 KÝ TỰ", short_chunks)

print_section("4. THIẾU METADATA", missing_metadata)

print_section("5. TRANG NGUỒN KHÔNG HỢP LỆ", invalid_pages)

print_section("6. NỘI DUNG CÓ DẤU HIỆU BẤT THƯỜNG", suspicious_content)

print_section("7. CHUNK DÀI TRÊN 3000 KÝ TỰ - CẦN XEM XÉT", long_chunks)

print_section("8. ĐIỀU KHÔNG CÓ CHUNK", missing_articles)


# ==================================================
# 7. THỐNG KÊ SỐ CHUNK THEO ĐIỀU
# ==================================================

print("\n" + "=" * 55)
print("THỐNG KÊ CHUNK THEO ĐIỀU")
print("=" * 55)

for article in sorted(article_chunks.keys(), key=int):
    print(
        f"Điều {article}: "
        f"{len(article_chunks[article])} Chunk"
    )


# ==================================================
# 8. TỔNG KẾT
# ==================================================

print("\n" + "=" * 55)
print("TỔNG KẾT")
print("=" * 55)

print("Tổng số Chunk:", len(chunks))
print("Số Điều có Chunk:", len(actual_articles))
print("Số ID trùng:", len(duplicate_ids))
print("Số Chunk rỗng:", len(empty_chunks))
print("Số Chunk ngắn:", len(short_chunks))
print("Số Chunk thiếu metadata:", len(missing_metadata))
print("Số Chunk có trang không hợp lệ:", len(invalid_pages))
print("Số Chunk cần xem xét nội dung:", len(suspicious_content))
print("Số Chunk dài:", len(long_chunks))
print("Số Điều chưa có Chunk:", len(missing_articles))

print("\nĐÃ HOÀN THÀNH KIỂM TRA!")
