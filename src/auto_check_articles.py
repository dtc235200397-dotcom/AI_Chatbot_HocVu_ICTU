
import json
import re
from pathlib import Path
from collections import defaultdict


# ==========================================
# 1. ĐỌC DỮ LIỆU
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

source_path = DATA_DIR / "quy_che_dao_tao_515.json"
chunks_path = DATA_DIR / "chunks_v5.json"

with open(source_path, "r", encoding="utf-8") as file:
    articles = json.load(file)

with open(chunks_path, "r", encoding="utf-8") as file:
    chunks = json.load(file)


# ==========================================
# 2. CHIA CHUNK THEO TỪNG ĐIỀU
# ==========================================

chunks_by_article = defaultdict(list)

for chunk in chunks:
    chunks_by_article[chunk["article_number"]].append(chunk)


# ==========================================
# 3. CÁC HÀM KIỂM TRA
# ==========================================

def get_source_paragraphs(article):
    """Lấy số khoản từ văn bản đã cấu trúc."""

    paragraphs = set()

    for line in article.get("content_lines", []):
        text = line.get("text", "").strip()

        match = re.match(r"^(\d+)\.\s+", text)

        if match:
            paragraphs.add(int(match.group(1)))

    return paragraphs


def get_chunk_paragraphs(article_chunks):
    """Lấy số khoản từ danh sách chunk."""

    paragraphs = set()

    for chunk in article_chunks:
        number = chunk.get("paragraph_number")

        if number is not None:
            try:
                paragraphs.add(int(number))
            except (ValueError, TypeError):
                pass

    return paragraphs


# ==========================================
# 4. KIỂM TRA TỔNG QUAN
# ==========================================

errors = []
warnings = []

print("=" * 60)
print("BÁO CÁO KIỂM TRA CHUNK QUY CHẾ ĐÀO TẠO")
print("=" * 60)

print("Tổng số Điều:", len(articles))
print("Tổng số Chunk:", len(chunks))


# Kiểm tra số lượng Điều

article_numbers = {
    article["article_number"]
    for article in articles
}

expected_articles = set(range(1, 34))

missing_articles = expected_articles - article_numbers

if missing_articles:
    errors.append(
        f"Thiếu Điều: {sorted(missing_articles)}"
    )


# Kiểm tra chunk ID trùng

chunk_ids = [chunk.get("chunk_id") for chunk in chunks]

if len(chunk_ids) != len(set(chunk_ids)):
    errors.append("Có chunk_id bị trùng.")


# ==========================================
# 5. KIỂM TRA TỪNG CHUNK
# ==========================================

required_fields = [
    "chunk_id",
    "article_number",
    "paragraph_number",
    "pages",
    "original_content",
    "content",
    "source_file"
]

for chunk in chunks:

    chunk_id = chunk.get("chunk_id")

    # Kiểm tra metadata

    for field in required_fields:
        if field not in chunk:
            errors.append(
                f"{chunk_id}: Thiếu trường {field}"
            )

    # Kiểm tra nội dung rỗng

    if not chunk.get("content", "").strip():
        errors.append(
            f"{chunk_id}: Nội dung rỗng"
        )

    # Kiểm tra trang

    pages = chunk.get("pages", [])

    if not isinstance(pages, list) or not pages:
        errors.append(
            f"{chunk_id}: Metadata trang không hợp lệ"
        )

    # Kiểm tra nội dung bất thường

    content = chunk.get("content", "")

    if "\ufffd" in content:
        warnings.append(
            f"{chunk_id}: Có ký tự thay thế bất thường"
        )

    if content.rstrip().endswith(("...", "…")):
        warnings.append(
            f"{chunk_id}: Nội dung kết thúc bằng dấu ba chấm"
        )

    if len(content) > 3000:
        warnings.append(
            f"{chunk_id}: Chunk dài hơn 3000 ký tự"
        )

    # Kiểm tra nội dung đã bị thay đổi

    if chunk.get("original_content") != content:
        warnings.append(
            f"{chunk_id}: Nội dung đã được chuẩn hóa hoặc thay đổi"
        )


# ==========================================
# 6. ĐỐI CHIẾU SỐ KHOẢN TỪNG ĐIỀU
# ==========================================

print("\n" + "=" * 60)
print("ĐỐI CHIẾU SỐ KHOẢN")
print("=" * 60)

for article in articles:

    article_number = article["article_number"]

    article_chunks = chunks_by_article.get(
        article_number, []
    )

    source_paragraphs = get_source_paragraphs(article)

    chunk_paragraphs = get_chunk_paragraphs(
        article_chunks
    )

    missing_paragraphs = (
        source_paragraphs - chunk_paragraphs
    )

    extra_paragraphs = (
        chunk_paragraphs - source_paragraphs
    )

    if missing_paragraphs or extra_paragraphs:

        warnings.append(
            f"Điều {article_number}: "
            f"Khoản thiếu {sorted(missing_paragraphs)}, "
            f"Khoản thừa {sorted(extra_paragraphs)}"
        )

        print(
            f"Điều {article_number}: CẦN KIỂM TRA"
        )

        if missing_paragraphs:
            print(
                "  Thiếu khoản:",
                sorted(missing_paragraphs)
            )

        if extra_paragraphs:
            print(
                "  Khoản không có trong nguồn:",
                sorted(extra_paragraphs)
            )

    else:
        print(
            f"Điều {article_number}: Khớp số khoản"
        )


# ==========================================
# 7. THỐNG KÊ CHUNK THEO ĐIỀU
# ==========================================

print("\n" + "=" * 60)
print("THỐNG KÊ CHUNK THEO ĐIỀU")
print("=" * 60)

for article in articles:

    number = article["article_number"]

    count = len(chunks_by_article.get(number, []))

    print(f"Điều {number}: {count} chunk")


# ==========================================
# 8. XUẤT KẾT QUẢ
# ==========================================

print("\n" + "=" * 60)
print("TỔNG KẾT")
print("=" * 60)

print("Số lỗi:", len(errors))
print("Số cảnh báo:", len(warnings))

if errors:
    print("\nDANH SÁCH LỖI:")

    for error in errors:
        print("-", error)

if warnings:
    print("\nDANH SÁCH CẢNH BÁO:")

    for warning in warnings:
        print("-", warning)

if not errors and not warnings:
    print("Không phát hiện lỗi hoặc cảnh báo.")

# Lưu báo cáo

report = {
    "total_articles": len(articles),
    "total_chunks": len(chunks),
    "total_errors": len(errors),
    "total_warnings": len(warnings),
    "errors": errors,
    "warnings": warnings
}

report_path = DATA_DIR / "validation_report.json"

with open(report_path, "w", encoding="utf-8") as file:
    json.dump(
        report,
        file,
        ensure_ascii=False,
        indent=4
    )

print("\nĐã lưu báo cáo tại:", report_path)
