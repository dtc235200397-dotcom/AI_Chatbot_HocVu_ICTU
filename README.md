
# Hệ thống AI hỗ trợ giải đáp thắc mắc về quy chế đào tạo và học vụ cho sinh viên ICTU

## 1. Giới thiệu

Đây là đồ án tốt nghiệp xây dựng hệ thống AI hỗ trợ sinh viên tra cứu và giải đáp các thắc mắc liên quan đến quy chế đào tạo và học vụ tại Trường Đại học Công nghệ Thông tin và Truyền thông - Đại học Thái Nguyên (ICTU).

Hệ thống hướng tới việc cung cấp câu trả lời dựa trên tài liệu quy định, kèm thông tin nguồn tham khảo để người dùng có thể kiểm chứng.

## 2. Công nghệ sử dụng

- Python
- Sentence Transformers
- multilingual-e5-small
- Gemini API
- Retrieval-Augmented Generation (RAG)

## 3. Phương pháp thực hiện

Hệ thống sử dụng phương pháp RAG:

1. Thu thập và xử lý tài liệu quy chế đào tạo.
2. Chia tài liệu thành các đoạn dữ liệu (chunks).
3. Sử dụng mô hình Embedding để biểu diễn dữ liệu thành vector.
4. Tìm kiếm các đoạn tài liệu liên quan đến câu hỏi.
5. Sử dụng Gemini để tạo câu trả lời dựa trên nội dung truy xuất.
6. Hiển thị câu trả lời và nguồn tham khảo.

## 4. Cấu trúc dự án

- `src/`: Mã nguồn xử lý dữ liệu, tìm kiếm và chatbot.
- `data/`: Dữ liệu phục vụ hệ thống (được lưu cục bộ, chưa công khai trên GitHub).
- `docs/`: Tài liệu và đề cương đồ án.
- `main.py`: Chương trình chính.
- `.gitignore`: Quy định các file không đưa lên GitHub.

## 5. Tình trạng thực hiện

- [x] Thu thập tài liệu quy chế đào tạo ICTU.
- [x] Trích xuất và xử lý nội dung tài liệu.
- [x] Xây dựng dữ liệu chunks và metadata.
- [x] Tạo Embedding cho dữ liệu.
- [x] Xây dựng tìm kiếm kết hợp ngữ nghĩa và từ khóa.
- [x] Tích hợp Gemini API theo phương pháp RAG.
- [x] Kiểm tra chatbot trên giao diện Terminal.
- [ ] Xây dựng giao diện Web.
- [ ] Xây dựng bộ câu hỏi kiểm thử và đánh giá hệ thống.
- [ ] Hoàn thiện báo cáo đồ án.

## 6. Lưu ý

- Không công khai API key hoặc file `.env`.
- Không đưa môi trường ảo `.venv` lên GitHub.
- Dữ liệu tài liệu gốc và dữ liệu xử lý được lưu cục bộ cho đến khi xác nhận quyền chia sẻ.

## 7. Trạng thái

Dự án đang trong quá trình phát triển và hoàn thiện theo đề cương đồ án tốt nghiệp.
