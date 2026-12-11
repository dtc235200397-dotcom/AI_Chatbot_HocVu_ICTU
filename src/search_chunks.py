
import json
import re
import unicodedata
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


# =====================================================
# 1. ĐỌC DỮ LIỆU
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

embedding_path = PROJECT_ROOT / "data/processed/embeddings.npy"
metadata_path = PROJECT_ROOT / "data/processed/embeddings_metadata.json"

embeddings = np.load(embedding_path)

with open(metadata_path, "r", encoding="utf-8") as file:
    chunks = json.load(file)

model_name = "intfloat/multilingual-e5-small"

print("Đang tải mô hình Embedding...")
model = SentenceTransformer(model_name, device="cpu")


# =====================================================
# 2. CHUẨN HÓA VĂN BẢN
# =====================================================

def normalize_text(text):

    text = str(text).lower().strip()

    text = unicodedata.normalize("NFD", text)

    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Mn"
    )

    text = text.replace("đ", "d")

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    text = " ".join(text.split())

    return text


# =====================================================
# 3. KIỂM TRA PHẠM VI CÂU HỎI
# =====================================================

domain_keywords = {
    "hoc", "hoc tap", "sinh vien", "tin chi",
    "hoc phi", "hoc phan", "diem", "thi",
    "tot nghiep", "bao luu", "nghi hoc",
    "nghi", "thoi hoc", "canh bao",
    "buoc thoi hoc", "dang ky", "mon hoc",
    "hoc lai", "ren luyen", "ky luat",
    "mien giam", "tro cap", "hoc bong",
    "xep loai", "bang diem", "chuyen truong",
    "chuyen nganh", "quy che", "dao tao",
    "hoc ky", "nam hoc", "khoa hoc"
}


def is_in_domain(question):

    normalized_question = normalize_text(question)
    words = set(normalized_question.split())

    for keyword in domain_keywords:

        normalized_keyword = normalize_text(keyword)

        if normalized_keyword in normalized_question:
            return True

        if normalized_keyword in words:
            return True

    return False


# =====================================================
# 4. TỪ KHÓA VÀ CỤM TỪ QUAN TRỌNG
# =====================================================

stop_words = {
    "la", "gi", "the", "nao", "nhu", "sao",
    "em", "ban", "cho", "co",
    "duoc", "can", "phai", "lam", "de",
    "mot", "nhung", "cac", "va", "ve",
    "trong", "cua", "khi", "thi", "hay",
    "bao", "nhieu"
}


important_phrases = {
    "toi thieu",
    "toi da",
    "diem trung binh",
    "diem trung binh hoc ky",
    "diem trung binh nam hoc",
    "diem trung binh tich luy",
    "tin chi",
    "tin chi tich luy",
    "hoc phi",
    "tot nghiep",
    "bao luu",
    "bao luu ket qua hoc tap",
    "hoc bong",
    "hoc phan",
    "ren luyen",
    "nghi hoc tam thoi",
    "buoc thoi hoc",
    "ly do ca nhan",
    "thi ho",
    "quay tro lai hoc"
}


topic_phrases = {
    "diem trung binh hoc ky",
    "diem trung binh nam hoc",
    "diem trung binh tich luy",
    "diem trung binh",
    "tin chi tich luy",
    "tin chi",
    "hoc phi",
    "tot nghiep",
    "bao luu ket qua hoc tap",
    "bao luu",
    "hoc bong",
    "hoc phan",
    "ren luyen",
    "nghi hoc tam thoi",
    "buoc thoi hoc"
}


def get_detected_phrases(question, phrase_list):

    normalized_question = normalize_text(question)

    sorted_phrases = sorted(
        phrase_list,
        key=len,
        reverse=True
    )

    detected = []

    for phrase in sorted_phrases:

        if phrase in normalized_question:

            if not any(
                phrase in existing
                for existing in detected
            ):
                detected.append(phrase)

    return detected


# =====================================================
# 5. TÍNH ĐIỂM TỪ KHÓA
# =====================================================

def keyword_score(question, content):

    normalized_question = normalize_text(question)
    normalized_content = normalize_text(content)

    question_words = set(normalized_question.split())
    content_words = set(normalized_content.split())

    important_words = question_words - stop_words

    if important_words:

        matched_words = important_words & content_words

        word_score = (
            len(matched_words) / len(important_words)
        )

    else:
        word_score = 0.0

    detected_phrases = get_detected_phrases(
        question,
        important_phrases
    )

    matched_phrases = [
        phrase
        for phrase in detected_phrases
        if phrase in normalized_content
    ]

    if detected_phrases:

        phrase_score = (
            len(matched_phrases) / len(detected_phrases)
        )

    else:
        phrase_score = 0.0

    final_keyword_score = (
        0.5 * word_score
        + 0.5 * phrase_score
    )

    return final_keyword_score


# =====================================================
# 6. NHẬN DIỆN LOẠI CÂU HỎI
# =====================================================

def detect_question_type(question):

    q = normalize_text(question)

    numeric_keywords = [
        "bao nhieu",
        "toi thieu",
        "toi da",
        "it nhat",
        "nhieu nhat",
        "khong qua",
        "bao lau",
        "muc diem",
        "so tin chi"
    ]

    formula_keywords = [
        "cong thuc",
        "tinh nhu the nao",
        "cach tinh",
        "tinh theo"
    ]

    procedure_keywords = [
        "quay tro lai",
        "tro lai hoc",
        "muon tro lai hoc",
        "thu tuc",
        "phai lam gi",
        "can lam gi",
        "nop don",
        "gui don",
        "can nop gi"
    ]

    violation_keywords = [
        "xu ly nhu the nao",
        "bi xu ly",
        "xu ly ra sao",
        "hinh thuc xu ly",
        "vi pham",
        "thi ho",
        "nhac thi ho",
        "lan thu hai",
        "lan thu nhat"
    ]

    condition_keywords = [
        "dieu kien",
        "can dieu kien",
        "duoc xet",
        "duoc cong nhan",
        "can phai",
        "truong hop nao",
        "nhung truong hop",
        "khi nao",
        "can dap ung",
        "dap ung dieu kien"
    ]

    # Ưu tiên nhận diện câu hỏi số lượng.
    if any(word in q for word in numeric_keywords):
        return "numeric"

    # Nhận diện câu hỏi về công thức.
    if any(word in q for word in formula_keywords):
        return "formula"

    # Nhận diện câu hỏi về xử lý vi phạm.
    if any(word in q for word in violation_keywords):
        return "violation"

    # Nhận diện câu hỏi về thủ tục.
    if any(word in q for word in procedure_keywords):
        return "procedure"

    # Nhận diện câu hỏi về điều kiện.
    if any(word in q for word in condition_keywords):
        return "condition"

    return "general"


# =====================================================
# 7. TÍNH ANSWER SIGNAL
# =====================================================

def answer_signal(question, content):

    question_type = detect_question_type(question)

    q = normalize_text(question)
    text = normalize_text(content)

    raw_content = str(content)

    # -------------------------------------------------
    # 7.1. CÂU HỎI VỀ SỐ LƯỢNG, MỨC ĐIỂM, THỜI HẠN
    # -------------------------------------------------

    if question_type == "numeric":

        asks_minimum = any(word in q for word in [
            "toi thieu",
            "it nhat"
        ])

        asks_maximum = any(word in q for word in [
            "toi da",
            "nhieu nhat",
            "khong qua"
        ])

        detected_topics = get_detected_phrases(
            question,
            topic_phrases
        )

        if detected_topics:

            topic_matches = [
                phrase
                for phrase in detected_topics
                if phrase in text
            ]

            if len(topic_matches) != len(detected_topics):
                return 0.0

        minimum_patterns = [
            r"\b(?:dat\s+)?tu\s+\d+(?:\s+\d+)?\s+tro\s+len\b",
            r"\bkhong\s+duoi\s+\d+(?:\s+\d+)?\b",
            r"\bit\s+nhat\s+\d+(?:\s+\d+)?\b",
            r"\btoi\s+thieu\s+\d+(?:\s+\d+)?\b"
        ]

        maximum_patterns = [
            r"\bkhong\s+qua\s+\d+(?:\s+\d+)?\b",
            r"\bkhong\s+vuot\s+qua\s+\d+(?:\s+\d+)?\b",
            r"\btoi\s+da\s+\d+(?:\s+\d+)?\b",
            r"\bnhieu\s+nhat\s+\d+(?:\s+\d+)?\b"
        ]

        if asks_minimum:

            if any(
                re.search(pattern, text)
                for pattern in minimum_patterns
            ):
                return 1.0

            return 0.0

        if asks_maximum:

            if any(
                re.search(pattern, text)
                for pattern in maximum_patterns
            ):
                return 1.0

            return 0.0

        if re.search(r"\d", text):
            return 0.5

        return 0.0

    # -------------------------------------------------
    # 7.2. CÂU HỎI VỀ ĐIỀU KIỆN
    # -------------------------------------------------

    elif question_type == "condition":

        detected_topics = get_detected_phrases(
            question,
            topic_phrases
        )

        if detected_topics:

            topic_matches = [
                phrase
                for phrase in detected_topics
                if phrase in text
            ]

            if len(topic_matches) != len(detected_topics):
                return 0.0

        # Câu hỏi yêu cầu liệt kê các trường hợp.
        asks_cases = any(
            phrase in q
            for phrase in [
                "truong hop nao",
                "nhung truong hop"
            ]
        )

        if asks_cases:

            case_markers = [
                "cac truong hop sau day",
                "trong cac truong hop sau day",
                "mot trong cac truong hop",
                "mot trong nhung truong hop",
                "thuoc mot trong cac truong hop",
                "thuoc mot trong nhung truong hop"
            ]

            has_case_marker = any(
                marker in text
                for marker in case_markers
            )

            if not has_case_marker:
                return 0.0

            # Câu hỏi về các trường hợp buộc thôi học.
            if "buoc thoi hoc" in q:

                expulsion_markers = [
                    "sinh vien bi buoc thoi hoc neu",
                    "bi buoc thoi hoc neu thuoc",
                    "buoc thoi hoc neu thuoc"
                ]

                if any(
                    marker in text
                    for marker in expulsion_markers
                ):
                    return 1.0

                return 0.0

            # Câu hỏi về các trường hợp nghỉ học tạm thời.
            if "nghi hoc tam thoi" in q:

                temporary_leave_markers = [
                    "sinh vien duoc xin nghi hoc tam thoi",
                    "duoc xin nghi hoc tam thoi va bao luu"
                ]

                if any(
                    marker in text
                    for marker in temporary_leave_markers
                ):
                    return 1.0

                return 0.0

            if not detected_topics:
                return 0.0

            return 1.0

        # Câu hỏi về điều kiện nghỉ học vì lý do cá nhân.
        if (
            "nghi hoc tam thoi" in q
            and "ly do ca nhan" in q
        ):

            personal_leave_markers = [
                "vi ly do ca nhan khac",
                "hoc toi thieu 01 hoc ky",
                "khong duoi 2 0",
                "khong thuoc cac truong hop bi xem xet buoc thoi hoc",
                "khong thuoc cac truong hop bi xem xet ky luat"
            ]

            has_personal_reason = (
                "vi ly do ca nhan khac" in text
            )

            has_study_condition = (
                "hoc toi thieu 01 hoc ky" in text
            )

            has_gpa_condition = (
                "khong duoi 2 0" in text
            )

            has_discipline_condition = (
                "khong thuoc cac truong hop bi xem xet buoc thoi hoc"
                in text
                or
                "khong thuoc cac truong hop bi xem xet ky luat"
                in text
            )

            if (
                has_personal_reason
                and has_study_condition
                and has_gpa_condition
                and has_discipline_condition
            ):
                return 1.0

            return 0.0

        # Các câu hỏi điều kiện thông thường.
        condition_markers = [
            "dieu kien",
            "duoc xet",
            "duoc cong nhan",
            "phai co",
            "can co",
            "khi co",
            "chi khi",
            "toi thieu",
            "khong duoi",
            "khong thuoc cac truong hop",
            "khong bi xem xet"
        ]

        if any(
            marker in text
            for marker in condition_markers
        ):
            return 1.0

        return 0.0

    # -------------------------------------------------
    # 7.3. CÂU HỎI VỀ CÔNG THỨC, CÁCH TÍNH
    # -------------------------------------------------

    elif question_type == "formula":

        detected_topics = get_detected_phrases(
            question,
            topic_phrases
        )

        if detected_topics:

            topic_matches = [
                phrase
                for phrase in detected_topics
                if phrase in text
            ]

            if len(topic_matches) != len(detected_topics):
                return 0.0

        has_formula_phrase = (
            "cong thuc" in text
        )

        has_math_expression = bool(
            re.search(
                r"=\s*[\[\(]?\s*[a-zA-Z0-9]",
                raw_content
            )
        )

        if has_formula_phrase or has_math_expression:
            return 1.0

        return 0.0

    # -------------------------------------------------
    # 7.4. CÂU HỎI VỀ THỦ TỤC
    # -------------------------------------------------

    elif question_type == "procedure":

        # Câu hỏi về quay trở lại học sau nghỉ tạm thời.
        asks_return_to_school = (
            "quay tro lai" in q
            or "tro lai hoc" in q
        )

        if asks_return_to_school:

            return_markers = [
                "don xin quay tro lai hoc",
                "gui hieu truong",
                "it nhat 01 tuan truoc khi bat dau hoc ky moi"
            ]

            has_return_application = (
                "don xin quay tro lai hoc" in text
            )

            has_recipient = (
                "gui hieu truong" in text
            )

            has_deadline = (
                "it nhat 01 tuan" in text
            )

            if (
                has_return_application
                and has_recipient
                and has_deadline
            ):
                return 1.0

            return 0.0

        # Các câu hỏi thủ tục khác:
        # cần có dấu hiệu hành động cụ thể trong nội dung.
        procedure_markers = [
            "nop don",
            "gui don",
            "don de nghi",
            "don xin",
            "bao cao",
            "gui hieu truong",
            "truoc khi bat dau"
        ]

        if any(
            marker in text
            for marker in procedure_markers
        ):
            return 1.0

        return 0.0

    # -------------------------------------------------
    # 7.5. CÂU HỎI VỀ XỬ LÝ VI PHẠM
    # -------------------------------------------------

    elif question_type == "violation":

        # Câu hỏi về hành vi đi thi hộ.
        if "thi ho" in q:

            has_exam_proxy = (
                "di thi ho" in text
                or "thi ho" in text
                or "nho nguoi khac thi ho" in text
            )

            asks_second_time = (
                "lan thu hai" in q
                or "lan 2" in q
            )

            has_second_violation = (
                "lan thu hai" in text
                or "vi pham lan thu hai" in text
            )

            has_expulsion = (
                "buoc thoi hoc" in text
            )

            if (
                has_exam_proxy
                and asks_second_time
                and has_second_violation
                and has_expulsion
            ):
                return 1.0

            # Nếu câu hỏi không chỉ rõ lần vi phạm.
            if (
                has_exam_proxy
                and not asks_second_time
            ):
                return 0.5

            return 0.0

        # Các hành vi vi phạm khác.
        violation_markers = [
            "bi ky luat",
            "xu ly ky luat",
            "buoc thoi hoc",
            "dinh chi hoc tap",
            "xoa ten khoi danh sach sinh vien"
        ]

        if any(
            marker in text
            for marker in violation_markers
        ):
            return 1.0

        return 0.0

    # -------------------------------------------------
    # 7.6. CÂU HỎI CHUNG
    # -------------------------------------------------

    return 0.0


# =====================================================
# 8. TÌM KIẾM VÀ TRẢ VỀ CÁC CHUNKS
# =====================================================

def search_chunks(question, top_k=5):

    if not is_in_domain(question):

        print(
            "\nCâu hỏi nằm ngoài phạm vi "
            "quy chế đào tạo và học vụ."
        )

        return []

    # Tạo vector cho câu hỏi.
    query_embedding = model.encode(
        ["query: " + question],
        normalize_embeddings=True
    )[0]

    # Tính độ tương đồng ngữ nghĩa.
    semantic_scores = embeddings @ query_embedding

    results = []

    for index, chunk in enumerate(chunks):

        content = chunk.get("content", "")

        # Điểm từ khóa.
        lexical_score = keyword_score(
            question,
            content
        )

        # Điểm Answer Signal.
        answer_score = answer_signal(
            question,
            content
        )

        # Kết hợp ba thành phần.
        final_score = (
            0.75 * float(semantic_scores[index])
            + 0.15 * lexical_score
            + 0.10 * answer_score
        )

        # Lấy thông tin trang từ metadata.
        pages = chunk.get(
            "pages",
            chunk.get(
                "page",
                chunk.get("page_number")
            )
        )

        results.append({

            "chunk_id": chunk.get("chunk_id", ""),

            "article_number": chunk.get(
                "article_number"
            ),

            "article_title": chunk.get(
                "article_title",
                chunk.get("title", "")
            ),

            "content": content,

            "pages": pages,

            "semantic_score": float(
                semantic_scores[index]
            ),

            "keyword_score": lexical_score,

            "answer_score": answer_score,

            "final_score": final_score
        })

    # Sắp xếp theo điểm xếp hạng.
    results.sort(
        key=lambda item: item["final_score"],
        reverse=True
    )

    return results[:top_k]


# =====================================================
# 9. HIỂN THỊ KẾT QUẢ TÌM KIẾM
# =====================================================

def display_results(question, results):

    print("\n" + "=" * 65)
    print("CÂU HỎI:", question)
    print("=" * 65)

    if not results:

        print("Không tìm thấy kết quả phù hợp.")
        return

    for rank, result in enumerate(results, start=1):

        print(f"\nKẾT QUẢ {rank}")
        print("-" * 65)

        print("Chunk ID:", result["chunk_id"])

        print("Điều:", result["article_number"])

        print("Tên điều:", result["article_title"])

        print("Trang:", result["pages"])

        print(
            "Điểm ngữ nghĩa:",
            round(result["semantic_score"], 4)
        )

        print(
            "Điểm từ khóa:",
            round(result["keyword_score"], 4)
        )

        print(
            "Answer Signal:",
            round(result["answer_score"], 4)
        )

        print(
            "Điểm xếp hạng:",
            round(result["final_score"], 4)
        )

        print("\nNỘI DUNG:")
        print(result["content"])

    print("\n" + "=" * 65)


# =====================================================
# 10. CHẠY ĐỘC LẬP ĐỂ KIỂM TRA
# =====================================================

if __name__ == "__main__":

    print("\nHỆ THỐNG TÌM KIẾM QUY CHẾ HỌC VỤ")
    print("Nhập 'exit' để thoát.")

    while True:

        question = input("\nNhập câu hỏi: ").strip()

        if question.lower() == "exit":

            print("Đã kết thúc chương trình.")
            break

        if not question:

            print("Bạn chưa nhập câu hỏi.")
            continue

        results = search_chunks(
            question,
            top_k=5
        )

        display_results(question, results)
