# 🧩 README — Ứng dụng Smart Search cho Website khoa CNTT (https://fit.neu.edu.vn) sử dụng RAG LLM

## 🚀 Giới thiệu

Dự án này triển khai một hệ thống **Search thông minh dựa trên mô hình RAG (Retrieval-Augmented Generation)**.  
Mục tiêu là cho phép người dùng **đặt câu hỏi** và nhận được câu trả lời chính xác **dựa trên dữ liệu nội bộ** (ví dụ: nội dung từ website, file CSV, hoặc tài liệu công ty).

RAG hoạt động theo hai bước chính:
1. **Retrieval (Tìm kiếm)** — lấy ra các đoạn văn bản liên quan nhất từ cơ sở dữ liệu vector (ChromaDB).
2. **Generation (Sinh câu trả lời)** — dùng mô hình ngôn ngữ lớn (LLM) như GPT-4 để tổng hợp câu trả lời dựa trên ngữ cảnh đã truy xuất.

---

## 🧱 Cấu trúc thư mục

```
project/
│
├── data/
│   └── output.csv             # File dữ liệu đầu vào chứa cột "Text" để xây vector store
│
├── rag_vector_store.py        # Tạo và cập nhật vector store từ file CSV
├── rag_query.py               # Truy vấn câu hỏi và sinh câu trả lời qua LLM
├── rag_db/                    # Thư mục lưu trữ ChromaDB (tự động tạo)
└── README.md                  # Tài liệu hướng dẫn (file này)
```

---

## ⚙️ 1. rag_vector_store.py — Xây dựng Vector Store

### 🎯 Mục đích
File này chịu trách nhiệm **chuyển dữ liệu văn bản thành vector embeddings** và **lưu vào cơ sở dữ liệu ChromaDB**.  
Đây là “bộ nhớ” của hệ thống, dùng để tìm kiếm ngữ cảnh liên quan khi người dùng đặt câu hỏi.

### 🔍 Cách hoạt động
1. Đọc file CSV từ đường dẫn `data/output.csv` (mặc định).
2. Cắt mỗi tài liệu dài thành các đoạn nhỏ (`chunk`) để cải thiện độ chính xác khi tìm kiếm.
3. Gọi API OpenAI để sinh vector embedding cho từng đoạn.
4. Lưu trữ embedding và văn bản gốc vào ChromaDB (thư mục `rag_db`).
5. (Tùy chọn) Lặp lại mỗi giờ để cập nhật dữ liệu mới tự động.

### 🧩 Các hàm chính
- `chunk_text(text, chunk_size=500)`  
  → Chia văn bản thành các đoạn nhỏ 500 từ để tối ưu độ chính xác của RAG.
- `build_vector_store(csv_path="data/output.csv")`  
  → Đọc file CSV, tạo embedding, và lưu vào ChromaDB.
- Vòng lặp `while True` (trong `__main__`)  
  → Cho phép tự động cập nhật lại vector store mỗi 1 giờ.

### ▶️ Cách chạy
```bash
python rag_vector_store.py
```

Ứng dụng sẽ:
- Tạo thư mục `rag_db/` (nếu chưa có)
- Đọc dữ liệu từ `data/output.csv`
- Sinh embedding và lưu vào ChromaDB
- In ra số lượng chunk đã lưu  
- Lặp lại sau mỗi 1 giờ (nếu không muốn lặp, có thể bỏ đoạn `while True`)

---

## 💬 2. rag_query.py — Truy vấn & Sinh câu trả lời

### 🎯 Mục đích
File này dùng để **đặt câu hỏi** và **nhận câu trả lời** từ mô hình GPT dựa trên dữ liệu đã lưu trong vector store.

### 🔍 Cách hoạt động
1. Khi người dùng nhập câu hỏi:
   - Sinh embedding của câu hỏi bằng `text-embedding-3-small`.
   - So khớp với các vector trong ChromaDB để tìm ra những đoạn văn bản liên quan nhất.
2. Lấy ra top 3 đoạn phù hợp nhất làm **ngữ cảnh (context)**.
3. Gửi ngữ cảnh và câu hỏi đến mô hình **GPT-4.1-mini**.
4. GPT trả lời dựa **chỉ trên dữ liệu được cung cấp** (grounded generation).

### 🧩 Các hàm chính
- `retrieve_context(query, n_results=3)`  
  → Tìm kiếm trong ChromaDB và trả về các đoạn văn bản liên quan.
- `ask_rag(question)`  
  → Gửi câu hỏi + ngữ cảnh cho LLM để sinh câu trả lời.

### ▶️ Cách chạy
```bash
python rag_query.py
```

Ứng dụng sẽ chạy vòng lặp liên tục:
- Nhập câu hỏi:  
  ```
  💬 Nhập câu hỏi của bạn:
  ```
- Nhận câu trả lời:  
  ```
  🧠 Trả lời:
  ...
  ```

Ví dụ:
```
💬 Nhập câu hỏi của bạn: Website này nói về công nghệ gì?
🧠 Trả lời:
Website tập trung vào các công nghệ học máy và ứng dụng AI trong giáo dục.
```

---

## 🧩 Mô hình và công nghệ sử dụng

| Thành phần | Công nghệ | Mô tả |
|-------------|------------|-------|
| Embedding Model | `text-embedding-3-small` | Dùng để chuyển văn bản thành vector số học |
| LLM Model | `gpt-4.1-mini` | Mô hình sinh câu trả lời có tính logic và “grounded” |
| Vector DB | `ChromaDB` | Cơ sở dữ liệu lưu vector embeddings, có thể truy xuất nhanh |
| Dữ liệu nguồn | `CSV (output.csv)` | Chứa các văn bản hoặc nội dung website đã crawl |
| Ngôn ngữ | Python 3.10+ | Dễ triển khai và tích hợp |

---

## 🧠 Kiến trúc tổng quan

```
                ┌────────────────────────┐
                │   data/output.csv       │
                │ (Nguồn dữ liệu văn bản) │
                └──────────┬─────────────┘
                           │
                ┌──────────▼────────────┐
                │ rag_vector_store.py   │
                │  → Tạo embedding      │
                │  → Lưu vào ChromaDB   │
                └──────────┬────────────┘
                           │
                ┌──────────▼────────────┐
                │     ChromaDB          │
                │ (rag_db vector store) │
                └──────────┬────────────┘
                           │
                ┌──────────▼────────────┐
                │     rag_query.py      │
                │  → Nhập câu hỏi       │
                │  → Tìm context        │
                │  → GPT-4 trả lời      │
                └───────────────────────┘
```

---

## 🔒 Lưu ý bảo mật

- Không commit **API key** trực tiếp vào mã nguồn (hãy dùng biến môi trường).  
  Ví dụ trong `.env`:
  ```bash
  OPENAI_API_KEY=your_key_here
  ```
  Và trong code:
  ```python
  import os
  client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
  ```

- Nếu triển khai trên server, cần hạn chế quyền truy cập thư mục `rag_db/`.

---

## 🧩 Hướng phát triển tiếp theo
- Tích hợp giao diện web (Flask hoặc Streamlit) để hỏi – đáp trực quan.
- Thêm cơ chế tự động crawl và cập nhật dữ liệu từ website.
- Nâng cấp mô hình LLM lên `gpt-4-turbo` để có câu trả lời chi tiết hơn.
- Tối ưu hóa chunking và metadata để tăng độ chính xác truy vấn.

---

## ✅ Tổng kết

| File | Chức năng chính |
|------|------------------|
| **rag_vector_store.py** | Tạo và cập nhật cơ sở dữ liệu vector từ dữ liệu văn bản. |
| **rag_query.py** | Truy vấn và sinh câu trả lời dựa trên cơ sở dữ liệu vector đã lưu. |

Cả hai file kết hợp với nhau tạo thành **một ứng dụng RAG LLM hoàn chỉnh**, có thể tìm kiếm và trả lời câu hỏi thông minh dựa trên dữ liệu riêng của bạn.
