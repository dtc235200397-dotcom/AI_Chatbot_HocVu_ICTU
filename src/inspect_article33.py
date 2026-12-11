import json

# Đọc dữ liệu gốc
with open(
    "data/processed/quy_che_dao_tao_515.json",
    "r",
    encoding="utf-8"
) as file:
    articles = json.load(file)

# Đọc dữ liệu Chunk
with open(
    "data/processed/chunks_v2.json",
    "r",
    encoding="utf-8"
) as file:
    chunks = json.load(file)

# Tìm Điều 33 trong dữ liệu gốc
article = next(
    item for item in articles
    if item["article_number"] == 33
)

print("=" * 60)
print("NỘI DUNG GỐC - ĐIỀU 33")
print("=" * 60)

for item in article["content_lines"]:
    print(f"Trang {item['page']}: {item['text']}")

print("\n" + "=" * 60)
print("CÁC CHUNK CỦA ĐIỀU 33")
print("=" * 60)

article_chunks = [
    chunk for chunk in chunks
    if chunk["article_number"] == 33
]

for chunk in article_chunks:
    print("\nChunk:", chunk["chunk_id"])
    print("Tiêu đề:", chunk["title"])
    print("Khoản:", chunk["paragraph_number"])
    print("Trang:", chunk["pages"])
    print("Nội dung:")
    print(chunk["content"])