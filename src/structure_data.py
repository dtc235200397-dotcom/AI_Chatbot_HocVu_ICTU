
import re
import json


# 1. Đọc văn bản đã làm sạch
input_path = "data/processed/so_tay_sinh_vien_2026_2027_clean.txt"

with open(input_path, "r", encoding="utf-8") as file:
    text = file.read()


# 2. Tách văn bản thành từng trang
pattern = r"===== TRANG (\d+) =====\s*(.*?)(?====== TRANG \d+ =====|$)"

matches = re.findall(pattern, text, re.DOTALL)

pages = []

for page_number, content in matches:
    pages.append({
        "page": int(page_number),
        "content": content
    })


# 3. Khởi tạo dữ liệu
articles = []

current_article = None
current_chapter = ""


# 4. Duyệt từng trang
for page in pages:

    if not (116 <= page["page"] <= 142):
        continue

    lines = page["content"].split("\n")

    for line in lines:

        line = line.strip()

        if not line:
            continue

        if line == str(page["page"]):
            continue

        # Nhận diện chương
        chapter_match = re.match(
            r"^Chương\s+(I|II|III|IV|V)\s*$",
            line,
            re.IGNORECASE
        )

        if chapter_match:
            current_chapter = line
            continue

        # Nhận diện Điều
        article_match = re.match(
            r"^Điều\s+(\d+)\.\s*(.*)$",
            line,
            re.IGNORECASE
        )

        if article_match:

            if current_article is not None:
                articles.append(current_article)

            current_article = {
                "number": int(article_match.group(1)),
                "title": article_match.group(2).strip(),
                "chapter": current_chapter,
                "content_lines": [
                    {
                        "page": page["page"],
                        "text": line
                    }
                ]
            }

        elif current_article is not None:

            current_article["content_lines"].append({
                "page": page["page"],
                "text": line
            })


# 5. Lưu Điều cuối cùng
if current_article is not None:
    articles.append(current_article)


# 6. Ghép tiêu đề bị xuống dòng
for article in articles:

    content_lines = article["content_lines"]

    if len(content_lines) >= 3:

        next_line = content_lines[1]["text"].strip()
        following_line = content_lines[2]["text"].strip()

        if (
            not re.match(r"^\d+\.", next_line)
            and re.match(r"^\d+\.", following_line)
        ):

            article["title"] = (
                article["title"] + " " + next_line
            ).strip()


# 7. Tạo dữ liệu JSON có cấu trúc
structured_data = []

for article in articles:

    # Lấy danh sách trang không trùng lặp
    article_pages = sorted(set(
        item["page"] for item in article["content_lines"]
    ))

    # Ghép nội dung để thuận tiện đọc
    content = "\n".join(
        item["text"] for item in article["content_lines"]
    )

    structured_data.append({

        "document": "Quy định về đào tạo trình độ đại học theo hệ thống tín chỉ",

        "decision": "515/QĐ-ĐHCNTT&TT",

        "date": "2025-04-15",

        "source_file": "so_tay_sinh_vien_2026_2027.pdf",

        "chapter": article["chapter"],

        "article_number": article["number"],

        "title": article["title"],

        "pages": article_pages,

        "content": content,

        "content_lines": article["content_lines"]
    })


# 8. Xuất file JSON
output_path = "data/processed/quy_che_dao_tao_515.json"

with open(output_path, "w", encoding="utf-8") as file:

    json.dump(
        structured_data,
        file,
        ensure_ascii=False,
        indent=4
    )


# 9. Kiểm tra kết quả
print("Đã cập nhật dữ liệu có cấu trúc!")

print("Tổng số Điều:", len(structured_data))

print("File đầu ra:", output_path)


# Kiểm tra Điều 13
article_13 = next(
    article for article in structured_data
    if article["article_number"] == 13
)

print("\nKiểm tra Điều 13:")

for item in article_13["content_lines"]:

    if item["text"].startswith(("1.", "2.", "3.", "4.", "5.")):

        print(
            "Trang:",
            item["page"],
            "| Nội dung:",
            item["text"][:120]
        )
