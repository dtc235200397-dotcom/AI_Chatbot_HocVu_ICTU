
import src.search_chunks as sc

question = "Điểm trung bình tích lũy tối thiểu để được tốt nghiệp là bao nhiêu?"

question_words = set(sc.normalize_text(question).split())
important_words = question_words - sc.stop_words

print("\nPHÂN TÍCH TỪ KHÓA")
print("=" * 60)
print("Từ trong câu hỏi:", sorted(question_words))
print("Từ quan trọng:", sorted(important_words))

for chunk_id in ["chunk_0127", "chunk_0072"]:

    chunk = next(
        item for item in sc.chunks
        if item["chunk_id"] == chunk_id
    )

    content_words = set(
        sc.normalize_text(chunk["content"]).split()
    )

    matched = important_words & content_words
    missing = important_words - content_words

    print("\n", chunk_id)
    print("-" * 60)
    print("Từ trùng:", sorted(matched))
    print("Từ không trùng:", sorted(missing))
    print(
        "Điểm Keyword:",
        sc.keyword_score(question, chunk["content"])
    )
