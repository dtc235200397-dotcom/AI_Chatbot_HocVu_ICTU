
from src.search_chunks import keyword_score, important_phrases, normalize_text

question = "Điểm trung bình tích lũy tối thiểu để được tốt nghiệp là bao nhiêu?"

test_contents = {
    "chunk_0126": "Điểm trung bình toàn khóa là điểm trung bình tích lũy của cả giai đoạn đào tạo.",
    "chunk_0083": "Hạng tốt nghiệp được xác định căn cứ vào điểm trung bình tích lũy của toàn khóa học.",
    "chunk_0078": "Điểm trung bình học kỳ, điểm trung bình năm học, điểm trung bình tích lũy được tính theo công thức.",
    "chunk_0069": "Điểm khóa luận tốt nghiệp được tính vào điểm trung bình tích lũy của toàn khóa học.",
    "chunk_0072": "Điểm trung bình tích lũy của toàn khóa học đạt từ 2,00 trở lên."
}

normalized_question = normalize_text(question)

print("CỤM TỪ TRONG CÂU HỎI:")
for phrase in important_phrases:
    if phrase in normalized_question:
        print("-", phrase)

print("\nĐIỂM TỪNG CHUNK:")

for chunk_id, content in test_contents.items():
    score = keyword_score(question, content)

    print(chunk_id, ":", round(score, 4))
