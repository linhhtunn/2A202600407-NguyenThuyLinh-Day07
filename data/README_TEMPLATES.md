# Hướng Dẫn Chuẩn Bị Tài Liệu - Exercise 3.0

Thư mục `data/` chứa tất cả tài liệu cho lab. Có 5 template files sẵn để bạn fill nội dung.

## Cách Sử Dụng Templates

### 1. Chọn Domain Nhóm
Trước tiên, nhóm chọn một domain (chủ đề):
- **FAQ** (Frequently Asked Questions): Q&A về sản phẩm, dịch vụ
- **SOP** (Standard Operating Procedure): Quy trình công việc, hướng dẫn
- **Tutorial**: Hướng dẫn từng bước, học lập trình, sử dụng tools
- **Policy**: Chính sách, quy tắc, điều lệ
- **Legal**: Tài liệu pháp lý, hợp đồng, điều khoản
- **Medical/Health**: Y tế, sức khỏe, tư vấn
- **Recipes/Cooking**: Công thức nấu ăn, hướng dẫn nấu
- **Technical Docs**: Tài liệu kỹ thuật, API docs

### 2. Fill Nội Dung Vào Templates

Mỗi template có:
- **[Your Title Here]**: Thay thế bằng tên tài liệu thực tế
- **metadata**: Điền 5 metadata fields:
  - `source`: Tên file (tự động, nhưng có thể đổi)
  - `category`: Loại (FAQ, SOP, etc.)
  - `language`: Ngôn ngữ (vi, en)
  - `date`: Ngày tạo/cập nhật
  - `difficulty`: Mức độ khó (beginner, intermediate, advanced)
- **Content**: Paste nội dung tài liệu của bạn

Ví dụ fill:
```txt
# Document 1: Python Variable Declaration

## Metadata
- source: python_variables.txt
- category: Tutorial
- language: vi
- date: 2026-04-10
- difficulty: beginner

## Content

Variables trong Python được sử dụng để lưu trữ dữ liệu...

[tiếp tục với nội dung tài liệu]
```

### 3. Lấy Nội Dung Từ Nguồn Khác

**Từ PDF:**
```bash
pip install marker-pdf
marker_single input.pdf output/
# hoặc
pip install pymupdf4llm
python -c "import pymupdf4llm; print(pymupdf4llm.to_markdown('input.pdf'))"
```

**Từ Website:**
- Copy-paste nội dung từ trang web vào template

**Tự viết:**
- Viết nội dung gốc dựa trên domain nhóm chọn

### 4. Ghi Thông Tin Vào REPORT.md

Sau khi hoàn thành 5 tài liệu, điền vào **Section 2: Document Selection** trong `report/REPORT.md`:

```markdown
| # | Tên tài liệu | Nguồn | Số ký tự | Metadata đã gán |
|---|--------------|-------|----------|-----------------|
| 1 | [Tên từ template] | website/PDF/original | ~1500 | category, lang, date, difficulty |
| 2 | ... | ... | ... | ... |
| ... | ... | ... | ... | ... |
```

Và điền metadata schema:

```markdown
| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích? |
|----------------|------|---------------|-----------------|
| category | string | "Tutorial" | Lọc tài liệu theo loại |
| language | string | "vi" | Hỗ trợ multi-language retrieval |
```

---

## Danh Sách Templates Sẵn Có

✅ document_1_template.txt  
✅ document_2_template.txt  
✅ document_3_template.txt  
✅ document_4_template.txt  
✅ document_5_template.txt  

## Tài Liệu Mẫu Sẵn Có (cho reference)

Thư mục data/ cũng có tài liệu mẫu sẵn từ gv:
- chunking_experiment_report.md
- customer_support_playbook.txt
- python_intro.txt
- rag_system_design.md
- vector_store_notes.md
- vi_retrieval_notes.md

Bạn có thể dùng chúng để hiểu cấu trúc, nhưng **khuyến nghị tìm/tạo domain riêng** cho nhóm để bài học có ý nghĩa hơn.

---

**Bước tiếp theo:** 
1. Nhóm chọn domain
2. Fill nội dung vào 5 templates
3. Đảm bảo metadata schema nhất quán
4. Điền Section 2 & 3 trong REPORT.md
5. Làm Exercise 3.2 (tạo 5 benchmark queries)
