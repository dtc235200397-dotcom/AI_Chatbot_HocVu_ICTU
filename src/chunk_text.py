
import json
import re


# 1. Đọc dữ liệu có cấu trúc
input_path = "data/processed/quy_che_dao_tao_515.json"

with open(input_path, "r", encoding="utf-8") as file:
    articles = json.load(file)


# 2. Khởi tạo danh sách Chunk
chunks = []


# 3. Hàm tạo Chunk từ một khoản
def create_chunk(article, paragraph_number, paragraph_lines):

    if not paragraph_lines:
        return

    # Ghép nội dung gốc
    original_content = "\n".join(
        item["text"] for item in paragraph_lines
    )

    # Lấy danh sách trang không trùng lặp
    pages = sorted(set(
        item["page"] for item in paragraph_lines
    ))

    # Tạo Chunk
    chunk = {
        "document": article["document"],
        "decision": article["decision"],
        "date": article["date"],
        "source_file": article.get("source_file", ""),
        "chapter": article["chapter"],
        "article_number": article["article_number"],
        "title": article["title"],
        "paragraph_number": paragraph_number,
        "pages": pages,

        # Nội dung gốc, không chỉnh sửa
        "original_content": original_content,

        # Nội dung hiện tại dùng cho xử lý tiếp theo
        "content": original_content
    }

    chunks.append(chunk)


# 4. Duyệt từng Điều
for article in articles:

    current_paragraph = []
    paragraph_number = None

    for item in article["content_lines"]:

        line = item["text"].strip()

        if not line:
            continue

        # Bỏ qua dòng tiêu đề Điều
        if re.match(r"^Điều\s+\d+\.", line, re.IGNORECASE):
            continue

        # Nhận diện khoản mới
        paragraph_match = re.match(r"^(\d+)\.\s*(.*)$", line)

        if paragraph_match:

            # Lưu khoản trước đó
            if current_paragraph:
                create_chunk(
                    article,
                    paragraph_number,
                    current_paragraph
                )

            # Bắt đầu khoản mới
            paragraph_number = int(paragraph_match.group(1))
            current_paragraph = [item]

        else:

            # Dòng tiếp theo thuộc khoản hiện tại
            if current_paragraph:
                current_paragraph.append(item)

    # Lưu khoản cuối cùng
    if current_paragraph:
        create_chunk(
            article,
            paragraph_number,
            current_paragraph
        )


# 5. Xử lý Điều không có khoản đánh số
for article in articles:

    article_chunks = [
        chunk for chunk in chunks
        if chunk["article_number"] == article["article_number"]
    ]

    if not article_chunks:

        content_lines = [
            item for item in article["content_lines"]
            if not re.match(
                r"^Điều\s+\d+\.",
                item["text"].strip(),
                re.IGNORECASE
            )
        ]

        if content_lines:
            create_chunk(
                article,
                None,
                content_lines
            )


# 6. Gán ID cho từng Chunk
for index, chunk in enumerate(chunks, start=1):
    chunk["chunk_id"] = f"chunk_{index:04d}"


# 7. Xuất file mới, giữ nguyên các phiên bản cũ
output_path = "data/processed/chunks_v3.json"

with open(output_path, "w", encoding="utf-8") as file:

    json.dump(
        chunks,
        file,
        ensure_ascii=False,
        indent=4
    )


# 8. Thống kê kết quả
print("Đã tạo Chunk phiên bản 3!")

print("Tổng số Điều:", len(articles))
print("Tổng số Chunk:", len(chunks))
print("File đầu ra:", output_path)


# 9. Kiểm tra Chunk Điều 13
print("\nKiểm tra Chunk của Điều 13:")

for chunk in chunks:

    if chunk["article_number"] == 13:

        print("\n--------------------")
        print("Chunk:", chunk["chunk_id"])
        print("Khoản:", chunk["paragraph_number"])
        print("Trang:", chunk["pages"])
        print("Nguồn:", chunk["source_file"])
        print("Nội dung:", chunk["content"][:200])
