import json
from collections import Counter

input_path = "data/processed/chunks_v2.json"

with open(input_path, "r", encoding="utf-8") as file:
    chunks = json.load(file)

article_counts = Counter(
    chunk["article_number"] for chunk in chunks
)

print("===== THỐNG KÊ CHUNK THEO ĐIỀU =====")

for article_number in range(1, 34):
    print(
        f"Điều {article_number}: "
        f"{article_counts.get(article_number, 0)} Chunk"
    )

missing_articles = [
    number for number in range(1, 34)
    if number not in article_counts
]

empty_chunks = [
    chunk["chunk_id"] for chunk in chunks
    if not chunk["content"].strip()
]

short_chunks = [
    chunk for chunk in chunks
    if len(chunk["content"].strip()) < 30
]

invalid_chunks = []

for chunk in chunks:
    if (
        not chunk["decision"]
        or not chunk["title"]
        or not chunk["pages"]
        or not chunk["content"]
    ):
        invalid_chunks.append(chunk["chunk_id"])

print("\nĐiều chưa có Chunk:", missing_articles)
print("Chunk rỗng:", empty_chunks)
print("Chunk ngắn dưới 30 ký tự:", len(short_chunks))

for chunk in short_chunks:
    print(
        chunk["chunk_id"],
        "| Điều:", chunk["article_number"],
        "| Nội dung:", chunk["content"]
    )

print("Chunk thiếu thông tin nguồn:", invalid_chunks)

print("\n===== TỔNG KẾT =====")
print("Tổng số Chunk:", len(chunks))
print("Số Điều:", len(article_counts))
print("Số Chunk rỗng:", len(empty_chunks))
print("Số Chunk thiếu nguồn:", len(invalid_chunks))