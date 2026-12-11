
import re

input_path = "data/processed/so_tay_sinh_vien_2026_2027.txt"

output_path = "data/processed/so_tay_sinh_vien_2026_2027_clean.txt"

# Đọc dữ liệu ban đầu
with open(input_path, "r", encoding="utf-8") as file:
    text = file.read()

# Chuẩn hóa ký tự xuống dòng
text = text.replace("\r\n", "\n")
text = text.replace("\r", "\n")

# Xóa khoảng trắng ở đầu và cuối mỗi dòng
lines = text.split("\n")
cleaned_lines = [line.strip() for line in lines]

# Ghép các dòng thành văn bản
cleaned_text = "\n".join(cleaned_lines)

# Giảm nhiều dòng trống liên tiếp xuống còn một dòng trống
cleaned_text = re.sub(r"\n{3,}", "\n\n", cleaned_text)

# Lưu dữ liệu sau khi làm sạch
with open(output_path, "w", encoding="utf-8") as file:
    file.write(cleaned_text)

print("Đã làm sạch dữ liệu thành công!")
