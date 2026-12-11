import json

input_path = "data/processed/chunks_v2.json"

with open(input_path, "r", encoding="utf-8") as file:
    chunks = json.load(file)

# Chọn một số Điều để kiểm tra chi tiết
articles_to_check = [13, 21, 26]

for article_number in articles_to_check:
    print("\n" + "=" * 70)
    print("ĐIỀU:", article_number)
    print("=" * 70)

    article_chunks = [
        chunk for chunk in chunks
        if chunk["article_number"] == article_number
    ]

    for chunk in article_chunks:
        print("\n------------------------------")
        print("Chunk:", chunk["chunk_id"])
        print("Tiêu đề:", chunk["title"])
        print("Khoản:", chunk["paragraph_number"])
        print("Trang:", chunk["pages"])
        print("Nội dung:")
        print(chunk["content"])