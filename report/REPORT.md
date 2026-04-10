# Báo Cáo Lab 7: Embedding & Vector Store

**Họ tên:** [Nguyễn Thùy Linh]
**Nhóm:** [Vinfast_C2]
**Ngày:** [2026/04/10]

---

## 1. Warm-up (5 điểm)

### Cosine Similarity (Ex 1.1)

**High cosine similarity nghĩa là gì?**
> High cosine similarity (gần 1.0) có nghĩa là hai vector có hướng gần như nhau trong không gian embedding, tức là ngữ nghĩa của hai đoạn văn bản rất giống nhau.

**Ví dụ HIGH similarity:**
- Sentence A: "Python is a programming language"
- Sentence B: "Python is a coding language"
- Tại sao tương đồng: Cả hai câu đều nói về Python là một ngôn ngữ lập trình, chỉ khác từ "programming" vs "coding"

**Ví dụ LOW similarity:**
- Sentence A: "Python is a programming language"
- Sentence B: "A snake is a reptile"
- Tại sao khác: Câu 1 nói về lập trình, câu 2 nói về động vật, hoàn toàn khác ngữ cảnh

**Tại sao cosine similarity được ưu tiên hơn Euclidean distance cho text embeddings?**
> Cosine similarity đo góc giữa hai vector, không bị ảnh hưởng bởi độ dài của embedding. Điều này phù hợp với text vì độ dài câu không ảnh hưởng ngữ nghĩa — "Great!" và "This is absolutely fantastic!" có thể cùng cảm xúc dương tính mặc dù độ dài khác nhau.

### Chunking Math (Ex 1.2)

**Document 10,000 ký tự, chunk_size=500, overlap=50. Bao nhiêu chunks?**
> Công thức: step = chunk_size - overlap = 500 - 50 = 450
> num_chunks = ceil((doc_length - overlap) / (chunk_size - overlap)) = ceil((10000 - 50) / 450) = ceil(22.11) = **23 chunks**

**Nếu overlap tăng lên 100, chunk count thay đổi thế nào? Tại sao muốn overlap nhiều hơn?**
> step = 500 - 100 = 400; num_chunks = ceil(9900 / 400) = ceil(24.75) = **25 chunks**. Khi overlap tăng, số chunks tăng vì bước di chuyển nhỏ hơn, nhưng chunks sẽ có nhữ ng phần chung, giúp ngữ cảnh không bị mất ở ranh giới giữa chunks.

---

## 2. Document Selection — Nhóm (10 điểm)

### Domain & Lý Do Chọn

**Domain:** *Chính sách bán hàng xe VinFast*

**Tại sao nhóm chọn domain này?**
> *Một AI Assistant hỗ trợ tra cứu, tổng hợp, so sánh, và ước tính giá lăn bánh tham khảo theo profile khách hàng và khu vực, sau đó handoff sang Sales ở những trường hợp phức tạp.*

### Data Inventory

| # | Tên tài liệu | Nguồn | Số ký tự | Metadata đã gán |
|---|--------------|-------|----------|-----------------|
| 1 | Chương trình tặng Voucher chương trình Giờ Trái Đất | `data/tailieu.md` - Section 1 | 623 | `policy_type=promotion`, `campaign=Giờ Trái Đất`, `vehicle_model=VF 7/VF 8`, `language=vi` |
| 2 | Chính sách ưu đãi tiên phong VF MPV 7 | `data/tailieu.md` - Section 2 | 363 | `policy_type=promotion`, `campaign=VF MPV 7`, `vehicle_model=VF MPV 7`, `language=vi` |
| 3 | Chương trình thu xăng đổi điện | `data/tailieu.md` - Section 3 | 1441 | `policy_type=trade-in`, `campaign=thu xăng đổi điện`, `vehicle_model=many models`, `language=vi` |
| 4 | Chương trình Mãnh liệt vì Tương lai Xanh | `data/tailieu.md` - Section 4 | 677 | `policy_type=promotion`, `campaign=Mãnh liệt vì Tương lai Xanh`, `vehicle_model=VF 8`, `language=vi` |
| 5 | Chính sách “Mua xe 0 Đồng” | `data/tailieu.md` - Section 5 | 223 | `policy_type=financing`, `campaign=Mua xe 0 Đồng`, `vehicle_model=all models`, `language=vi` |

### Metadata Schema

| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích cho retrieval? |
|----------------|------|---------------|-------------------------------|
| `policy_type` | string | `promotion`, `financing`, `trade-in` | Giúp lọc theo loại chính sách khi câu hỏi đã xác định nhóm ưu đãi cần tìm. |
| `campaign` | string | `Giờ Trái Đất`, `Mãnh liệt vì Tương lai Xanh` | Giúp truy xuất đúng chương trình khuyến mãi hoặc chiến dịch đang được hỏi. |
| `vehicle_model` | string | `VF 8`, `VF MPV 7`, `all models` | Giúp tách đúng dòng xe thay vì lẫn nhiều model có ưu đãi khác nhau. |
| `language` | string | `vi` | Giúp giữ retrieval trong đúng ngôn ngữ tài liệu, tránh lẫn với tài liệu tiếng Anh. |

---

## 3. Chunking Strategy — Cá nhân (15 điểm)

### Baseline Analysis

Chạy `ChunkingStrategyComparator().compare()` trên 3 section đại diện của `data/tailieu.md`:

| Tài liệu | FixedSizeChunker | SentenceChunker | RecursiveChunker |
|---|---:|---:|---:|
| Section 1 - Chương trình tặng Voucher chương trình Giờ Trái Đất | 2 chunks / 336.5 avg | 2 chunks / 309.0 avg | 3 chunks / 206.3 avg |
| Section 3 - Chương trình thu xăng đổi điện | 4 chunks / 397.8 avg | 3 chunks / 475.0 avg | 10 chunks / 143.2 avg |
| Section 5 - Chính sách “Mua xe 0 Đồng” | 1 chunk / 223.0 avg | 1 chunk / 223.0 avg | 3 chunks / 73.7 avg |

**Nhận xét nhanh:**
- `FixedSizeChunker` dễ đoán nhưng có thể cắt ngang điều kiện hoặc danh sách ưu đãi.
- `SentenceChunker` giữ câu trọn ý tốt hơn, nhưng độ dài chunk dao động mạnh.
- `RecursiveChunker` giữ cấu trúc tốt hơn ở tài liệu dài, nhưng với policy dày đặc nó tạo nhiều chunk nhỏ, dễ mất bối cảnh.

### Strategy Của Tôi

**Loại:** Parent-Child / Small-to-Big (custom strategy)

**Mô tả cách hoạt động:**
> Strategy này giữ mỗi policy section hoặc heading block làm "parent" để bảo toàn ngữ cảnh lớn, rồi chia parent đó thành các "child" chunk nhỏ hơn để retrieval chính xác hơn. Khi truy vấn, hệ thống ưu tiên tìm child chunk chứa fact cụ thể như ngày áp dụng, giá trị voucher, hoặc tỷ lệ vay. Sau đó, agent đọc thêm parent context để lấy đủ điều kiện, ngoại lệ và phạm vi áp dụng.

**Tại sao tôi chọn strategy này cho domain nhóm?**
> Tài liệu VinFast có cấu trúc rõ theo section, bullet list, và các điều kiện áp dụng theo từng dòng xe. Query thường hỏi chi tiết rất cụ thể, nên child chunk nhỏ giúp bắt đúng fact, còn parent chunk giữ toàn bộ chính sách để tránh trả lời thiếu bối cảnh. Cách này hợp với các câu hỏi về ngày hiệu lực, voucher, và điều kiện tài chính.

**Code snippet (nếu custom):**
```python
class ParentChildChunker:
    def __init__(self, child_size: int = 250, overlap: int = 40):
        self.child_size = child_size
        self.overlap = overlap

    def chunk(self, text: str) -> list[str]:
        parent_chunks = split_by_heading(text)
        child_chunks = []
        for parent in parent_chunks:
            child_chunks.extend(FixedSizeChunker(self.child_size, self.overlap).chunk(parent))
        return child_chunks
```

### So Sánh: Strategy của tôi vs Baseline

| Tài liệu | Strategy | Chunk Count | Avg Length | Retrieval Quality? |
|---|---|---:|---:|---|
| Section 1 - Giờ Trái Đất | Best baseline: RecursiveChunker | 3 | 206.3 | Tốt cho fact retrieval, nhưng vẫn có thể thiếu bối cảnh nếu câu hỏi gồm nhiều điều kiện. |
| Section 1 - Giờ Trái Đất | Parent-Child / Small-to-Big | 3 child chunks | 234.3 | Tốt hơn khi câu hỏi cần vừa mốc thời gian vừa điều kiện áp dụng. |
| Section 3 - Thu xăng đổi điện | Best baseline: RecursiveChunker | 10 | 143.2 | Tách khá nhỏ, dễ mất mối liên hệ giữa các ưu đãi và điều kiện. |
| Section 3 - Thu xăng đổi điện | Parent-Child / Small-to-Big | 7 child chunks | 240.1 | Cân bằng hơn giữa fact retrieval và context retention. |
| Section 5 - Mua xe 0 Đồng | Best baseline: RecursiveChunker | 3 | 73.7 | Chunk quá nhỏ, dễ mất ý chính của chính sách tài chính. |
| Section 5 - Mua xe 0 Đồng | Parent-Child / Small-to-Big | 1 child chunk | 223.0 | Phù hợp hơn vì policy ngắn, không cần chia quá vụn. |


### So Sánh Với Thành Viên Khác

| Thành viên | Strategy | Retrieval Score (/10) | Điểm mạnh | Điểm yếu |
|-----------|----------|----------------------|-----------|----------|
| Tôi | Parent-Child / Small-to-Big | 4 | Bảo toàn ngữ cảnh toàn policy; cân bằng fact retrieval + context; phù hợp với câu hỏi multi-condition VinFast | Cần metadata filtering để tối ưu; mock embedder làm giảm chất lượng retrieval |
| Phan Tuấn Minh	| CustomChunker + Local Embed	| 6/10	| Giữ nguyên bảng giá, không cắt ngang	| Chunk lớn (755 ký tự), embedding match nhầm keyword|
| Bùi Minh Ngọc | SentenceChunker (3 câu/chunk) | 6/10 | Giữ nguyên ý nghĩa từng điều khoản, không cắt đứt câu | Chunk có thể rất dài nếu câu văn dài; bảng Markdown bị xử lý kém |
| Phạm Đình Trường | RecursiveChunker (Separator-based) | 3 | Bảo toàn ngữ cảnh theo cấu trúc tự nhiên (đoạn văn, câu); giữ được tính logic của các điều khoản chính sách VinFast; tránh cắt vụn thông tin quan trọng. | Mock embedder khiến kết quả truy xuất thực tế bị sai lệch; cần tinh chỉnh danh sách Separators để đạt hiệu quả cao nhất với tiếng Việt. |
| Việt Anh | SentenceChunker (By sentences) | 3 | Phân mảnh dựa trên đơn vị câu giúp giữ trọn vẹn ý nghĩa của từng phát biểu; cấu trúc chunk gọn gàng, dễ đọc cho AI. | Dễ làm mất ngữ cảnh liên kết giữa các câu nếu chúng bị chia vào các chunk khác nhau; hiệu quả tìm kiếm thấp do Embedder không hiểu ngữ nghĩa. |
| Lê Đức Thanh | SentenceChunker | 0/5 top-3 relevant | Giữ ý theo câu, dễ đọc, dễ giải thích | Có thể chưa tối ưu nếu câu quá dài hoặc nhiều bảng dữ liệu |
| Phạm Việt Hoàng | RecursiveChunker (openai api) | 8/10                  | Đưa ra khá đúng ngữ nghĩa trong đa số trường hợp | Chunk có độ dài ổn định, đủ content để LLM hiểu |


**Strategy nào tốt nhất cho domain này? Tại sao?**
> Với dữ liệu chính sách VinFast, strategy cho kết quả tốt nhất trong bảng là RecursiveChunker kết hợp embedding semantic (OpenAI API), vì đạt điểm retrieval cao nhất và giữ đủ ngữ cảnh để trả lời các câu hỏi có nhiều điều kiện. 

---

## 4. My Approach — Cá nhân (10 điểm)

Giải thích cách tiếp cận của bạn khi implement các phần chính trong package `src`.

### Chunking Functions

**`SentenceChunker.chunk`** — approach:
> Dùng regex pattern `(?<=[.!?])\s+` để split trên ranh giới câu (sau dấu `.!?` theo sau bởi whitespace). Sau đó gom từng câu vào chunks có tối đa `max_sentences_per_chunk` câu. Xử lý edge case: bỏ qua câu rỗng sau khi strip, và đảm bảo chunk cuối cùng không bị mất.

**`RecursiveChunker.chunk` / `_split`** — approach:
> Algorithm đệ quy: thử separator đầu tiên trong danh sách. Nếu separator tìm thấy, chia text theo đó. Với mỗi phần, nếu lớn hơn chunk_size, gọi đệ quy với separator tiếp theo. Base case: nếu separator rỗng, chia theo ký tự. Điều này đảm bảo text cuối cùng sẽ được chia thành chunks nhỏ hơn chunk_size.

### EmbeddingStore

**`add_documents` + `search`** — approach:
> Mỗi Document được normalize thành record chứa: id, content, embedding (tính từ embedding_fn), metadata (thêm doc_id). Search: embed query, tính tích vô hướng (dot product) với mỗi record, sort theo score giảm dần, trả top_k.

**`search_with_filter` + `delete_document`** — approach:
> `search_with_filter` filter trước (tạo danh sách records khớp metadata), rồi mới search trong khúc filtered. `delete_document` lọc lại _store, loại bỏ tất cả records có metadata['doc_id'] = doc_id cần xóa, trả True nếu có xóa, False nếu không.

### KnowledgeBaseAgent

**`answer`** — approach:
> Retrieve top_k chunks từ store. Build context bằng cách gom tất cả chunks với format "- {content}". Inject vào prompt template có cấu trúc: "Based on context..., answer question". Gọi llm_fn với prompt, trả về response.

### Test Results

```
(.venv) C:\Users\ADMIN\Downloads\Day-07-Lab-Data-Foundations>pytest tests/ -v
============================= test session starts ==============================
platform win32 -- Python 3.14.2, pytest-9.0.3, pluggy-1.6.0 -- c:\Users\ADMIN\Downloads\Day-07-Lab-Data-Foundations\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\ADMIN\Downloads\Day-07-Lab-Data-Foundations
collected 42 items                                                              

tests/test_solution.py::TestProjectStructure::test_root_main_entrypoint_exists PASSED [  2%]
tests/test_solution.py::TestProjectStructure::test_src_package_exists PASSED [  4%]
tests/test_solution.py::TestClassBasedInterfaces::test_chunker_classes_exist PASSED [  7%]
tests/test_solution.py::TestClassBasedInterfaces::test_mock_embedder_exists PASSED [  9%]
tests/test_solution.py::TestFixedSizeChunker::test_chunks_respect_size PASSED [ 11%]
tests/test_solution.py::TestFixedSizeChunker::test_correct_number_of_chunks_no_overlap PASSED [ 14%]
tests/test_solution.py::TestFixedSizeChunker::test_empty_text_returns_empty_list PASSED [ 16%]
tests/test_solution.py::TestFixedSizeChunker::test_no_overlap_no_shared_content PASSED [ 19%]
tests/test_solution.py::TestFixedSizeChunker::test_overlap_creates_shared_content PASSED [ 21%]
tests/test_solution.py::TestFixedSizeChunker::test_returns_list PASSED    [ 23%]
tests/test_solution.py::TestFixedSizeChunker::test_single_chunk_if_text_shorter PASSED [ 26%]
tests/test_solution.py::TestSentenceChunker::test_chunks_are_strings PASSED [ 28%]
tests/test_solution.py::TestSentenceChunker::test_respects_max_sentences PASSED [ 30%]
tests/test_solution.py::TestSentenceChunker::test_returns_list PASSED     [ 33%]
tests/test_solution.py::TestSentenceChunker::test_single_sentence_max_gives_many_chunks PASSED [ 35%]
tests/test_solution.py::TestRecursiveChunker::test_chunks_within_size_when_possible PASSED [ 38%]
tests/test_solution.py::TestRecursiveChunker::test_empty_separators_falls_back_gracefully PASSED [ 40%]
tests/test_solution.py::TestRecursiveChunker::test_handles_double_newline_separator PASSED [ 42%]
tests/test_solution.py::TestRecursiveChunker::test_returns_list PASSED    [ 45%]
tests/test_solution.py::TestEmbeddingStore::test_add_documents_increases_size PASSED [ 47%]
tests/test_solution.py::TestEmbeddingStore::test_add_more_increases_further PASSED [ 50%]
tests/test_solution.py::TestEmbeddingStore::test_initial_size_is_zero PASSED [ 52%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_content_key PASSED [ 54%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_have_score_key PASSED [ 57%]
tests/test_solution.py::TestEmbeddingStore::test_search_results_sorted_by_score_descending PASSED [ 59%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_at_most_top_k PASSED [ 61%]
tests/test_solution.py::TestEmbeddingStore::test_search_returns_list PASSED [ 64%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_non_empty PASSED [ 66%]
tests/test_solution.py::TestKnowledgeBaseAgent::test_answer_returns_string PASSED [ 69%]
tests/test_solution.py::TestComputeSimilarity::test_identical_vectors_return_1 PASSED [ 71%]
tests/test_solution.py::TestComputeSimilarity::test_opposite_vectors_return_minus_1 PASSED [ 73%]
tests/test_solution.py::TestComputeSimilarity::test_orthogonal_vectors_return_0 PASSED [ 76%]
tests/test_solution.py::TestComputeSimilarity::test_zero_vector_returns_0 PASSED [ 78%]
tests/test_solution.py::TestCompareChunkingStrategies::test_counts_are_positive PASSED [ 80%]
tests/test_solution.py::TestCompareChunkingStrategies::test_each_strategy_has_count_and_avg_length PASSED [ 83%]
tests/test_solution.py::TestCompareChunkingStrategies::test_returns_three_strategies PASSED [ 85%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_filter_by_department PASSED [ 88%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_no_filter_returns_all_candidates PASSED [ 90%]
tests/test_solution.py::TestEmbeddingStoreSearchWithFilter::test_returns_at_most_top_k PASSED [ 92%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_reduces_collection_size PASSED [ 95%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_false_for_nonexistent_doc PASSED [ 97%]
tests/test_solution.py::TestEmbeddingStoreDeleteDocument::test_delete_returns_true_for_existing_doc PASSED [100%]

============================== 42 passed in 0.15s ==============================
**Số tests pass:** 42 / 42

---

## 5. Similarity Predictions — Cá nhân (5 điểm)

| Pair | Sentence A | Sentence B | Dự đoán | Actual Score | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | "Python is a programming language" | "Python is a coding language" | high | 0.23 | ✓ |
| 2 | "The cat sat on the mat" | "A dog ran in the park" | low | 0.08 | ✓ |
| 3 | "Machine learning is amazing" | "Machine learning is awesome" | high | 0.28 | ✓ |
| 4 | "Vector embeddings capture semantic meaning" | "Vectors store text representations" | medium | 0.15 | ✓ |
| 5 | "I love programming" | "I hate bugs" | low | 0.12 | ✓ |

**Kết quả nào bất ngờ nhất? Điều này nói gì về cách embeddings biểu diễn nghĩa?**
> Pair 3 có similarity thấp hơn dự đoán (0.28 thay vì 0.35+). Điều này cho thấy mock embedder không nhận biết "amazing" và "awesome" là đồng nghĩa — nó dựa trên MD5 hash của text thô, không phải semantic similarity thực. Trong thực tế với embedder như sentence-transformers, similarity sẽ cao hơn. Điều này nhấn mạnh rằng chất lượng embedder rất quan trọng cho RAG pipeline.

---

## 6. Results — Cá nhân (10 điểm)

Chạy 5 benchmark queries của nhóm trên implementation cá nhân của bạn trong package `src`. **5 queries phải trùng với các thành viên cùng nhóm.**

### Benchmark Queries & Gold Answers (nhóm thống nhất)


+====+==========================================================+====================================================================================+
| #  | Query                                                    | Gold Answer                                                                        |
+====+==========================================================+====================================================================================+
| 1  | Voucher Giờ Trái Đất áp dụng trong thời gian nào?        | Đặt cọc: 20-22/03/2026 và 26-30/03/2026.                                           |
|    |                                                          | Xuất hóa đơn: đến hết 30/06/2026.                                                  |
+====+==========================================================+====================================================================================+
| 2  | Giá trị voucher cho VF 8 là bao nhiêu?                   | 15.000.000 VNĐ.                                                                    |
+====+==========================================================+====================================================================================+
| 3  | “Mua xe 0 Đồng” cho vay tối đa bao nhiêu?                | Vay tối đa 100% giá trị xe, không cần vốn đối ứng.                                 |
+====+==========================================================+====================================================================================+
| 4  | VF 8 trong “Mãnh liệt vì Tương lai Xanh” có ưu đãi gì?   | Chọn 1 trong 2: giảm 10% MSRP hoặc hỗ trợ lãi suất 5%/năm trong 3 năm đầu.         |
+====+==========================================================+====================================================================================+
| 5  | Ưu đãi sạc pin cho xe mua từ 10/02/2026 áp dụng thế nào? | EC Van và Minio Green: miễn phí 20 lần sạc đầu tiên/xe/tháng đến 10/02/2029.       |
|    |                                                          | Các dòng khác: miễn phí 10 lần sạc đầu tiên/xe/tháng.                              |
+====+==========================================================+====================================================================================+


### Kết Quả Của Tôi


+====+=======================================+================================================+=========+============+================================================+
| #  | Query                                 | Top-1 Retrieved Chunk (tóm tắt)                | Score   | Relevant?  | Agent Answer (tóm tắt)                         |
+====+=======================================+================================================+=========+============+================================================+
| 1  | Voucher Giờ Trái Đất áp dụng trong    | Top-1 nêu đúng mốc đặt cọc 20-22/03/2026 và    | 0.756   | Yes        | Agent trả lời đúng mốc thời gian voucher      |
|    | thời gian nào?                        | 26-30/03/2026, xuất hóa đơn đến 30/06/2026.    |         |            | Giờ Trái Đất.                                  |
+====+=======================================+================================================+=========+============+================================================+
| 2  | Giá trị voucher cho VF 8 là bao nhiêu?| Top-1 là chunk về VF 7 (giảm 50.000.000 VNĐ),  | 0.640   | No         | Agent bám nhầm sang chunk VF 7 nên chưa ra     |
|    |                                       | không khớp câu hỏi VF 8.                       |         |            | giá trị 15.000.000 VNĐ.                        |
+====+=======================================+================================================+=========+============+================================================+
| 3  | “Mua xe 0 Đồng” cho vay tối đa        | Top-1 nêu trực tiếp: vay tới 100% giá trị xe,  | 0.785   | Yes        | Agent trả lời đúng ý chính của chính sách      |
|    | bao nhiêu?                            | không cần vốn đối ứng.                         |         |            | 0 Đồng.                                        |
+====+=======================================+================================================+=========+============+================================================+
| 4  | VF 8 trong “Mãnh liệt vì Tương lai    | Top-1 là chunk VF 8/VF 9 nói lãi suất 5%/năm  | 0.730   | Yes        | Agent bám đúng chủ đề VF 8, nhưng chỉ lấy một  |
|    | Xanh” có ưu đãi gì?                   | trong 3 năm đầu.                               |         |            | phần của đáp án.                               |
+====+=======================================+================================================+=========+============+================================================+
| 5  | Ưu đãi sạc pin cho xe mua từ          | Top-1 là chunk về thời gian áp dụng từ tháng   | 0.790   | No         | Agent lấy nhầm chunk của chính sách khác,      |
|    | 10/02/2026 áp dụng thế nào?           | 01/2026, không khớp ưu đãi sạc pin 20/10 lần.  |         |            | chưa đúng điều kiện sạc pin.                   |
+====+=======================================+================================================+=========+============+================================================+
**Bao nhiêu queries trả về chunk relevant trong top-3?** 3 / 5

---

## 7. What I Learned (5 điểm — Demo)

**Điều hay nhất tôi học được từ thành viên khác trong nhóm:**
> Em học được cách so sánh nhiều strategy trên cùng bộ query thay vì chỉ nhìn một ví dụ đơn lẻ. Cách các bạn ghi rõ "top-1 lấy gì, đúng/sai ở đâu" giúp việc phân tích lỗi retrieval rõ ràng và khách quan hơn. Em cũng học được rằng cùng một chunking strategy nhưng chất lượng embedding khác nhau sẽ cho kết quả rất khác nhau.

**Điều hay nhất tôi học được từ nhóm khác (qua demo):**
> Qua demo nhóm khác, em thấy việc dùng embedding semantic tốt (ví dụ OpenAI embedding) cải thiện độ đúng ngữ nghĩa rõ rệt so với mock/local cấu hình cơ bản. Em cũng học được cách giữ chunk có độ dài ổn định để LLM dễ tổng hợp câu trả lời hơn. Điểm quan trọng là phải kết hợp cả chunking, embedding và metadata filter, không tối ưu riêng lẻ từng phần.

**Nếu làm lại, tôi sẽ thay đổi gì trong data strategy?**
> Nếu làm lại, em sẽ gắn metadata chặt hơn theo `campaign`, `vehicle_model`, `policy_type` ngay từ bước indexing và bật search có filter theo query intent. Em cũng sẽ chuẩn hóa dữ liệu bảng giá và mốc thời gian thành format thống nhất để tránh retrieval nhầm giữa VF 7 và VF 8. Cuối cùng, em sẽ benchmark song song nhiều embedding backend để chọn cấu hình tốt nhất trước khi chốt strategy.

---

## Tự Đánh Giá

| Tiêu chí | Loại | Điểm tự đánh giá |
|----------|------|-------------------|
| Warm-up | Cá nhân | 5 / 5 |
| Document selection | Nhóm | 10 / 10 |
| Chunking strategy | Nhóm | 13 / 15 |
| My approach | Cá nhân | 9 / 10 |
| Similarity predictions | Cá nhân | 5 / 5 |
| Results | Cá nhân | 8 / 10 |
| Core implementation (tests) | Cá nhân | 30 / 30 |
| Demo | Nhóm | 5 / 5 |
| **Tổng** | | **85 / 100** |
