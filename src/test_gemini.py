
import os
from dotenv import load_dotenv
from google import genai


# 1. Đọc API Key từ file .env ở thư mục gốc dự án
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# 2. Kiểm tra API Key
if not api_key:
    print("LỖI: Không tìm thấy GEMINI_API_KEY trong file .env")
    raise SystemExit(1)

try:
    # 3. Khởi tạo kết nối Gemini
    client = genai.Client(api_key=api_key)

    print("Đang gửi câu hỏi đến Gemini...")

    # 4. Gửi câu hỏi để kiểm tra
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents="Hãy giới thiệu ngắn gọn về trí tuệ nhân tạo bằng tiếng Việt."
    )

    # 5. Hiển thị câu trả lời
    print("\n========== GEMINI TRẢ LỜI ==========")
    print(response.text)
    print("====================================")

    print("\nKẾT NỐI GEMINI THÀNH CÔNG!")

except Exception as e:
    print("\nKẾT NỐI GEMINI THẤT BẠI!")
    print("Loại lỗi:", type(e).__name__)
    print("Chi tiết:", e)
