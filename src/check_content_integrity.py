
import json
import re
from pathlib import Path
from collections import defaultdict


# =========================================================
# 1. ĐỌC DỮ LIỆU
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

with open(DATA_DIR / "quy_che_dao_tao_515.json", encoding="utf-8") as f:
    articles = json.load(f)

with open(DATA_DIR / "chunks_v5.json", encoding="utf-8") as f:
    chunks = json.load(f)


# =========================================================
# 2. CHUẨN HÓA VĂN BẢN
# =========================================================

def normalize_text(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# =========================================================
# 3. LOẠI BỎ TIÊU ĐỀ ĐIỀU
# =========================================================

def remove_article_title(text, article_number, title):
    """
    Loại bỏ tiêu đề Điều dựa trên số Điều và tiêu đề
    được lưu trong dữ liệu nguồn.

    Hỗ trợ tiêu đề bị xuống dòng.
    """

    title_words = title.split()

    flexible_title = r"\s+".join(
        re.escape(word) for word in title_words
    )

    pattern = (
        r"^\s*Điều\s+"
        + str(article_number)
        + r"\.\s*"
        + flexible_title
    )

    return re.sub(
        pattern,
        "",
        text,
        count=1,
        flags=re.IGNORECASE
    ).strip()


# =========================================================
# 4. TÁCH CÁC KHOẢN
# =========================================================

def split_paragraphs(text):
    return re.split(
        r"(?m)(?=^\s*\d+\.\s+)",
        text
    )


# =========================================================
# 5. GOM CHUNK THEO ĐIỀU
# =========================================================

chunks_by_article = defaultdict(list)

for chunk in chunks:
    chunks_by_article[chunk["article_number"]].append(chunk)


# =========================================================
# 6. KIỂM TRA NỘI DUNG TỪNG ĐIỀU
# =========================================================

results = []

print("=" * 65)
print("KIỂM TRA NỘI DUNG THEO TỪNG KHOẢN")
print("=" * 65)

for article in articles:

    number = article["article_number"]
    title = article["title"]
    source_text = article["content"]

    # Loại bỏ tiêu đề Điều
    source_body = remove_article_title(
        source_text,
        number,
        title
    )

    # Lấy các chunk thuộc Điều hiện tại
    article_chunks = sorted(
        chunks_by_article[number],
        key=lambda x: int(x["chunk_id"].split("_")[1])
    )

    # Ghép nội dung gốc của các chunk
    chunk_text = "\n".join(
        chunk["original_content"]
        for chunk in article_chunks
    )

    # Chuẩn hóa văn bản
    source_body = normalize_text(source_body)
    chunk_text = normalize_text(chunk_text)

    # Tách nội dung thành các khoản
    paragraphs = [
        normalize_text(p)
        for p in split_paragraphs(source_body)
        if normalize_text(p)
    ]

    missing = []

    # Kiểm tra Điều có khoản đánh số hay không
    has_numbered_paragraph = any(
        re.match(r"^\d+\.\s+", p)
        for p in paragraphs
    )

    if has_numbered_paragraph:

        # Trường hợp Điều có các khoản 1, 2, 3...
        for paragraph in paragraphs:

            if paragraph not in chunk_text:
                missing.append(paragraph[:120])

    else:

        # Trường hợp Điều không có khoản đánh số
        if source_body not in chunk_text:
            missing.append(source_body[:120])

    # Xác định kết quả
    status = (
        "CHƯA PHÁT HIỆN THIẾU"
        if not missing
        else "CẦN KIỂM TRA"
    )

    results.append({
        "article_number": number,
        "title": title,
        "status": status,
        "missing_parts": missing
    })

    print(f"\nĐiều {number}: {status}")

    for part in missing:
        print("  Đoạn cần kiểm tra:", part)


# =========================================================
# 7. TỔNG KẾT
# =========================================================

suspicious = [
    item for item in results
    if item["missing_parts"]
]

print("\n" + "=" * 65)
print("TỔNG KẾT")
print("=" * 65)

print("Tổng số Điều:", len(results))
print("Điều cần kiểm tra:", len(suspicious))
print("Điều chưa phát hiện thiếu:", len(results) - len(suspicious))


# =========================================================
# 8. LƯU BÁO CÁO
# =========================================================

report_path = DATA_DIR / "content_integrity_report.json"

with open(report_path, "w", encoding="utf-8") as f:
    json.dump(
        results,
        f,
        ensure_ascii=False,
        indent=4
    )

print("\nĐã lưu báo cáo:", report_path)
