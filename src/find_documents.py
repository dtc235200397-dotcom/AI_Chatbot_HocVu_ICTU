import re

input_path = "data/processed/so_tay_sinh_vien_2026_2027_clean.txt"

with open(input_path, "r", encoding="utf-8") as file:
    text = file.read()

pattern = r"===== TRANG (\d+) =====\s*(.*?)(?====== TRANG \d+ =====|$)"

pages = re.findall(pattern, text, re.DOTALL)

print("===== DANH SÁCH TRANG CÓ TỪ KHÓA =====")

keywords = [
    "QUYẾT ĐỊNH",
    "QUY ĐỊNH",
    "HƯỚNG DẪN",
    "THÔNG TƯ",
    "NGHỊ ĐỊNH"
]

for page_number, content in pages:
    lines = content.split("\n")

    for line in lines:
        line = line.strip()

        if any(keyword in line.upper() for keyword in keywords):
            print(f"Trang {page_number}: {line}")
            