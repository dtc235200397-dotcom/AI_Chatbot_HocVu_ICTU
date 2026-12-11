
import json
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer


# 1. Khai báo đường dẫn
input_path = Path("data/processed/chunks_rag.json")
output_path = Path("data/processed/embeddings.npy")
metadata_path = Path("data/processed/embeddings_metadata.json")


# 2. Đọc dữ liệu
with open(input_path, "r", encoding="utf-8") as file:
    chunks = json.load(file)

print("Số chunks cần Embedding:", len(chunks))


# 3. Tải mô hình Embedding
model_name = "intfloat/multilingual-e5-small"

print("\nĐang tải mô hình:", model_name)

model = SentenceTransformer(
    model_name,
    device="cpu"
)


# 4. Chuẩn bị văn bản
texts = [
    "passage: " + chunk["content"]
    for chunk in chunks
]


# 5. Chuyển văn bản thành vector
print("\nĐang tạo Embedding...")

embeddings = model.encode(
    texts,
    batch_size=16,
    show_progress_bar=True,
    normalize_embeddings=True
)


# 6. Lưu vector
np.save(output_path, embeddings)


# 7. Lưu metadata tương ứng với vector
with open(metadata_path, "w", encoding="utf-8") as file:
    json.dump(
        chunks,
        file,
        ensure_ascii=False,
        indent=2
    )


# 8. Kiểm tra kết quả
print("\n" + "=" * 55)
print("HOÀN THÀNH TẠO EMBEDDING")
print("=" * 55)

print("Số vector:", embeddings.shape[0])
print("Số chiều mỗi vector:", embeddings.shape[1])
print("Kích thước ma trận:", embeddings.shape)

print("\nĐã lưu:")
print(output_path)
print(metadata_path)

print("=" * 55)
