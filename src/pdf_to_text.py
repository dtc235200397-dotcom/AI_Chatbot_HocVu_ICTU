import pymupdf

pdf_path = "data/raw/so_tay_sinh_vien_2026_2027.pdf"

doc = pymupdf.open(pdf_path)

all_text = ""

for page_number, page in enumerate(doc, start=1):
    text = page.get_text()

    all_text += f"\n===== TRANG {page_number} =====\n"
    all_text += text

output_path = "data/processed/so_tay_sinh_vien_2026_2027.txt"

with open(output_path, "w", encoding="utf-8") as file:
    file.write(all_text)

print("Đã trích xuất nội dung PDF thành công!")