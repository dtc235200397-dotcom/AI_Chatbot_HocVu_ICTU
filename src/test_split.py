
import re

# ==========================================
# 1. ĐỌC FILE VĂN BẢN ĐÃ LÀM SẠCH
# ==========================================

input_path = "data/processed/so_tay_sinh_vien_2026_2027_clean.txt"

with open(input_path, "r", encoding="utf-8") as file:
    text = file.read()


# ==========================================
# 2. TÁCH VĂN BẢN THÀNH TỪNG TRANG
# ==========================================

pattern = r"===== TRANG (\d+) =====\s*(.*?)(?====== TRANG \d+ =====|$)"

matches = re.findall(pattern, text, re.DOTALL)

pages = []

for page_number, content in matches:
    page = {
        "page": int(page_number),
        "content": content.strip()
    }

    pages.append(page)

print("Tổng số trang:", len(pages))

if not pages:
    raise ValueError("Không tìm thấy trang nào trong file văn bản!")

print("Số trang đầu tiên:", pages[0]["page"])

print("\nNỘI DUNG TRANG ĐẦU TIÊN:")
print(pages[0]["content"][:500])


# ==========================================
# 3. KIỂM TRA CẤU TRÚC TOÀN BỘ TÀI LIỆU
# ==========================================

print("\n===== KIỂM TRA CẤU TRÚC =====")

for page in pages:
    lines = page["content"].split("\n")

    for line in lines:
        line = line.strip()

        if line.startswith("CHƯƠNG"):
            print(f"Trang {page['page']}: {line}")

        elif re.match(r"^Điều\s+\d+", line, re.IGNORECASE):
            print(f"Trang {page['page']}: {line}")


# ==========================================
# 4. KIỂM TRA PHẦN QUY CHẾ ĐÀO TẠO
# ==========================================

print("\n===== KIỂM TRA QUY CHẾ ĐÀO TẠO =====")

for page in pages:
    if 116 <= page["page"] <= 142:
        print(f"\n--- TRANG {page['page']} ---")
        print(page["content"][:1000])


# ==========================================
# 5. TÁCH NỘI DUNG THEO TỪNG ĐIỀU
# ==========================================

articles = []

current_article = None
current_chapter = ""

for page in pages:

    # Chỉ xử lý phần Quy chế đào tạo
    if not (116 <= page["page"] <= 142):
        continue

    lines = page["content"].split("\n")

    for line in lines:

        line = line.strip()

        # Bỏ qua dòng trống
        if not line:
            continue

        # Bỏ số trang PDF khỏi nội dung
        if line == str(page["page"]):
            continue

        # ----------------------------------
        # Nhận diện tên chương
        # ----------------------------------

        chapter_match = re.match(
            r"^Chương\s+(I|II|III|IV|V)\s*$",
            line,
            re.IGNORECASE
        )

        if chapter_match:
            current_chapter = line
            continue

        # ----------------------------------
        # Nhận diện tiêu đề Điều
        # ----------------------------------

        article_match = re.match(
            r"^Điều\s+(\d+)\.\s*(.*)$",
            line,
            re.IGNORECASE
        )

        if article_match:

            # Lưu Điều trước đó
            if current_article is not None:
                articles.append(current_article)

            # Tạo Điều mới
            current_article = {
                "number": int(article_match.group(1)),
                "title": article_match.group(2).strip(),
                "chapter": current_chapter,
                "pages": set(),
                "content": []
            }

            current_article["content"].append(line)
            current_article["pages"].add(page["page"])

        # ----------------------------------
        # Lưu nội dung thuộc Điều hiện tại
        # ----------------------------------

        elif current_article is not None:

            current_article["content"].append(line)
            current_article["pages"].add(page["page"])


# Lưu Điều cuối cùng
if current_article is not None:
    articles.append(current_article)



# ==========================================
# 6. HOÀN THIỆN TIÊU ĐỀ ĐIỀU BỊ XUỐNG DÒNG
# ==========================================

for article in articles:

    content = article["content"]

    # Kiểm tra xem Điều có đủ dòng để xử lý không
    if len(content) >= 3:

        # Lấy dòng thứ hai và dòng thứ ba
        next_line = content[1].strip()
        following_line = content[2].strip()

        # Chỉ ghép tiêu đề khi:
        # Dòng thứ hai là phần tiếp nối tiêu đề
        # Dòng thứ ba bắt đầu bằng số thứ tự khoản

        if (
            not re.match(r"^\d+\.", next_line)
            and re.match(r"^\d+\.", following_line)
        ):

            article["title"] = (
                article["title"] + " " + next_line
            ).strip()

# ==========================================
# 7. KIỂM TRA KẾT QUẢ TÁCH ĐIỀU
# ==========================================

print("\n===== KẾT QUẢ TÁCH ĐIỀU =====")

print("Tổng số Điều tìm được:", len(articles))

print("\nDanh sách Điều:")

for article in articles:
    print(
        f"Điều {article['number']}: "
        f"{article['title']}"
    )

    print("Chương:", article["chapter"])
    print("Trang:", sorted(article["pages"]))
    print("Số ký tự:", len("\n".join(article["content"])))
    print("----------------------------------")


# ==========================================
# 8. KIỂM TRA CHI TIẾT ĐIỀU 21
# ==========================================

print("\n===== KIỂM TRA CHI TIẾT ĐIỀU 21 =====")

for article in articles:

    if article["number"] == 21:

        print("Tên Điều:", article["title"])
        print("Chương:", article["chapter"])
        print("Trang:", sorted(article["pages"]))

        print("\nNỘI DUNG ĐẦY ĐỦ:")
        print("\n".join(article["content"]))


# ==========================================
# 9. KIỂM TRA CHI TIẾT ĐIỀU 13
# ==========================================

print("\n===== KIỂM TRA CHI TIẾT ĐIỀU 13 =====")

for article in articles:

    if article["number"] == 13:

        print("Tên Điều:", article["title"])
        print("Chương:", article["chapter"])
        print("Trang:", sorted(article["pages"]))

        print("\nNỘI DUNG ĐẦU TIÊN:")
        print("\n".join(article["content"])[:2000])
