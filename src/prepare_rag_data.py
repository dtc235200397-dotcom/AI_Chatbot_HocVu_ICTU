
import json
from pathlib import Path


# 1. Xác định đường dẫn dữ liệu
input_path = Path("data/processed/chunks_v5.json")
output_path = Path("data/processed/chunks_rag.json")


# 2. Đọc dữ liệu chunks_v5.json
with open(input_path, "r", encoding="utf-8") as file:
    chunks = json.load(file)


# 3. Những chunk chưa đủ tin cậy để đưa vào chatbot
excluded_chunk_ids = {
    "chunk_0079"
}


# 4. Lọc dữ liệu
valid_chunks = []
excluded_chunks = []

for chunk in chunks:
    if chunk["chunk_id"] in excluded_chunk_ids:
        excluded_chunks.append(chunk)
    else:
        valid_chunks.append(chunk)


# 5. Lưu dữ liệu đã lọc
with open(output_path, "w", encoding="utf-8") as file:
    json.dump(
        valid_chunks,
        file,
        ensure_ascii=False,
        indent=2
    )


# 6. In kết quả kiểm tra
print("=" * 55)
print("KẾT QUẢ CHUẨN BỊ DỮ LIỆU CHO RAG")
print("=" * 55)

print("Tổng số chunks ban đầu:", len(chunks))
print("Số chunks được giữ lại:", len(valid_chunks))
print("Số chunks tạm loại:", len(excluded_chunks))

print("\nCác chunk tạm loại:")
for chunk in excluded_chunks:
    print(
        chunk["chunk_id"],
        "- Điều",
        chunk["article_number"],
        "-",
        chunk["title"]
    )

print("\nĐã lưu dữ liệu tại:", output_path)
print("=" * 55)
