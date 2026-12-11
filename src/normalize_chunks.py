
import json
from pathlib import Path


# 1. Đọc dữ liệu gốc từ phiên bản 3
input_path = Path("data/processed/chunks_v3.json")

with open(input_path, "r", encoding="utf-8") as file:
    chunks = json.load(file)


def replace_section(content, start_marker, replacement):
    """
    Thay thế nội dung từ vị trí start_marker đến hết Chunk.
    """
    start = content.find(start_marker)

    if start == -1:
        raise ValueError(
            f"Không tìm thấy nội dung cần thay thế: {start_marker}"
        )

    return content[:start] + replacement


# 2. Nội dung chuẩn hóa cho chunk_0048
table_0048 = """a) Loại đạt:
- Từ 8,5 đến 10 điểm hệ 10 tương ứng điểm chữ A, điểm hệ 4 là 4.
- Từ 7,0 đến 8,4 điểm hệ 10 tương ứng điểm chữ B, điểm hệ 4 là 3.
- Từ 5,5 đến 6,9 điểm hệ 10 tương ứng điểm chữ C, điểm hệ 4 là 2.
- Từ 4,0 đến 5,4 điểm hệ 10 tương ứng điểm chữ D, điểm hệ 4 là 1.

b) Loại không đạt:
- Dưới 4,0 điểm hệ 10 tương ứng điểm chữ F, điểm hệ 4 là 0.
"""


# 3. Nội dung chuẩn hóa cho chunk_0079
table_0079 = """Bảng xếp loại học lực theo thang điểm 4:
- Từ 3,60 đến 4,00: Xuất sắc.
- Từ 3,20 đến 3,59: Giỏi.
- Từ 2,50 đến 3,19: Khá.
- Từ 2,00 đến 2,: Trung bình (khoảng điểm được ghi như trong PDF gốc).
- Từ 1,00 đến 1,99: Yếu.
- Dưới 1,0: Kém.
"""


# 4. Nội dung chuẩn hóa cho chunk_0080
table_0080 = """Phân loại trình độ năm học theo số tín chỉ tích lũy:
- Năm thứ nhất: Nhỏ hơn 31 tín chỉ.
- Năm thứ hai: Từ 31 đến 60 tín chỉ.
- Năm thứ ba: Từ 61 đến 90 tín chỉ.
- Năm thứ tư: Từ 91 đến 120 tín chỉ.
- Năm thứ năm: Trên 120 tín chỉ.
"""


# 5. Xử lý từng Chunk
for chunk in chunks:

    chunk_id = chunk["chunk_id"]
    original = chunk["original_content"]

    if chunk_id == "chunk_0048":

        start = original.find("a) Loại đạt")
        end = original.find("c) Đối với những học phần")

        if start == -1 or end == -1:
            raise ValueError("Không tìm thấy bảng điểm trong chunk_0048")

        chunk["content"] = (
            original[:start]
            + table_0048
            + original[end:]
        )

    elif chunk_id == "chunk_0078":

        old_text = "trong đó:\nTrong đó:"

        new_text = (
            "trong đó:\n"
            "A = [a1*n1 + a2*n2 + ... + an*nn] "
            "/ [n1 + n2 + ... + nn]\n"
            "Trong đó:"
        )

        if old_text not in original:
            raise ValueError("Không tìm thấy vị trí công thức trong chunk_0078")

        chunk["content"] = original.replace(old_text, new_text, 1)

    elif chunk_id == "chunk_0079":

        marker = (
            "Điểm trung bình học kỳ, điểm trung bình\n"
            "năm học hoặc điểm trung bình tích lũy"
        )

        chunk["content"] = replace_section(
            original,
            marker,
            table_0079
        )

    elif chunk_id == "chunk_0080":

        marker = "Trình độ năm học\nSố tín chỉ tích lũy"

        chunk["content"] = replace_section(
            original,
            marker,
            table_0080
        )


# 6. Lưu thành phiên bản 5
output_path = Path("data/processed/chunks_v5.json")

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(chunks, file, ensure_ascii=False, indent=4)


print("Đã tạo Chunk phiên bản 5!")
print("Tổng số Chunk:", len(chunks))
print("Các Chunk đã xử lý: 0048, 0078, 0079, 0080")
print("File đầu ra:", output_path)
