
import re

input_path = "data/processed/so_tay_sinh_vien_2026_2027_clean.txt"
output_path = "data/processed/nghi_dinh_238_raw.txt"

with open(input_path, "r", encoding="utf-8") as file:
    text = file.read()

pattern = r"===== TRANG (\d+) =====\s*(.*?)(?====== TRANG \d+ =====|$)"
matches = re.findall(pattern, text, re.DOTALL)

all_content = []

for page_number, content in matches:
    page_number = int(page_number)

    if 62 <= page_number <= 86:
        all_content.append(
            f"\n========== TRANG {page_number} ==========\n"
        )
        all_content.append(content.strip())

result = "\n".join(all_content)

with open(output_path, "w", encoding="utf-8") as file:
    file.write(result)

print("Đã xuất nội dung thành công!")
print("Số trang:", sum(
    1 for page_number, _ in matches
    if 62 <= int(page_number) <= 86
))
print("File:", output_path)
print("Tổng số ký tự:", len(result))
