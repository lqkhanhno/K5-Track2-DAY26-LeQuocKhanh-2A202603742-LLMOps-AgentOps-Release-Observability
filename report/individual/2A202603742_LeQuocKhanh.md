# Day26 · Release gate cho LogiX-VN

**Lê Quốc Khánh · 2A202603742** · [Repo cá nhân](https://github.com/lqkhanhno/K5-Track2-DAY26-LeQuocKhanh-2A202603742-LLMOps-AgentOps-Release-Observability) · 81365462+lqkhanhno@users.noreply.github.com (GitHub)

Windows · Python 3.12.7 · Google ADK 2.16.1 · Langfuse 4.18.0 · gate-v1

## 1. Phạm vi

MSSV chọn 20 ticket của bộ ds-c9892298b8 và một biến thể hotfix. Giữ cùng mã giúp so các phiên bản trên cùng đầu vào. Mock dùng giá trị cố định theo ticket và trường, nên chạy lại với cùng bundle sẽ tái tạo metric dù thời gian, run ID và trace ID thay đổi.

## 2. Quan sát agent ADK

[Log chạy Gemini](../../submission/evidence/cp1-adk.txt) và ảnh chụp từ project day 26

| Ví dụ | Trace ID và ảnh | Quan sát |
|---|---|---|
| 1 | [3fd508513929ec8b47fb02a27ff377c0](../../submission/evidence/cp1-tool.jpg) | Hai call_llm bao quanh say_hello, trả Hello Langfuse 👋 |
| 2 | [3b362c9499e1d42b094742b86ac84440](../../submission/evidence/cp1-named.jpg) | hello-agent-request, google-adk, cookbook, example=named-trace |
| 3 | [97bccb1ce568aa2e66b7debf46313cd0](../../submission/evidence/cp1-pipeline.jpg) | research-pipeline chạy researcher rồi writer. Writer lấy {facts} từ session để tóm tắt chức năng theo dõi, đánh giá và quản lý prompt |
| 4 | [2575c58fa7d7430c8449c6c5f131bd1b](../../submission/evidence/cp1-score.jpg) | adk-request được gắn user-feedback NUMERIC 1, “The answer was helpful.” |

Trong Example 2, vòng lặp async nằm trọn trong phạm vi propagate_attributes. Khi ADK tạo span cho mô hình và tool, OpenTelemetry đọc được tên hello-agent-request, hai tag google-adk và cookbook cùng metadata example=named-trace từ context đang hoạt động. Runner.run() dùng luồng phụ, nên nếu context không được chuyển sang thì span mất các thuộc tính này. Có một chi tiết phụ thuộc phiên bản. Trong ADK 2.16.1 cài tại máy, runners.py gọi contextvars.copy_context().run khi tạo luồng. Vì vậy không thể kết luận mọi phiên bản run() đều mất context. Dùng run_async() ở đây giữ nguyên phạm vi và tránh phụ thuộc cách chuyển context giữa các luồng.

## 3. Baseline và tính bất biến

[Baseline](../../submission/reports/eval-v1-417e8368.json) dùng v1 với digest `sha256:417e8368e80dc27a`. JSON chuẩn hóa sắp khóa cả ở cấp lồng, giữ nguyên thứ tự danh sách và chỉ băm model, params, prompt, tools nếu có. Bốn trường này điều khiển dự đoán hoặc giao tiếp với backend. Đổi tên, mô tả hay commit_message chỉ đổi thông tin quản lý.

Trong [thử nghiệm trên bản sao](../../submission/evidence/cp2-immutable.txt), đổi temperature từ 0,2 sang 0,3 tạo digest `sha256:f749318531a3be89`. CLI dừng trước eval. Nếu cho phép ghi đè thì cùng version có thể trỏ đến hai hành vi khác nhau, khiến rollback mất ý nghĩa.

Escalate chỉ đúng 10/20, thấp hơn category và priority cùng đúng 14/20. Hai chiều sai đều đáng lưu ý.

- T006 đã trả hàng và đang chờ hoàn tiền. V1 chuyển cấp thừa (true thay vì false), trace [109bb34234ef8f3417f2fc8b7cfc5496](../../submission/evidence/cp2-T006.jpg).
- T012 có màn hình hỏng mạch và khách yêu cầu xử lý gấp. V1 trả P3 và false thay vì P1 và true, trace [f1bdd8a04839637ffa805c83865af838](../../submission/evidence/cp2-T012.jpg).

## 4. Hai phép thử gate

Từ thư mục submission/reports, chạy các lệnh sau.

```powershell
python ../../src/run.py gate --baseline eval-v1-417e8368.json --candidate eval-short.json
python ../../src/run.py gate --baseline eval-v1-417e8368.json --candidate eval-v1-temp-b3397584.json
```

1. [INCONCLUSIVE](../../submission/evidence/cp3-gate-inconclusive.txt) do chỉ có 10/15 mẫu tối thiểu. Dù judge chấm đủ 10, kết quả thiếu bằng chứng để phát hành. Cần bổ sung mẫu trước khi kết luận chất lượng.
2. [FAIL](../../submission/evidence/cp3-gate-scratch.txt) khi tăng temperature lên 1,2 với đủ 20 mẫu. JSON hợp lệ 80% dưới 95%, score giảm 28,33 điểm phần trăm so với mức cho phép 2. Tool error vẫn bằng 0, hai tỷ lệ latency và cost đều bằng 1. Cần sửa cấu hình trước khi thử lại.

So với baseline giữ được chất lượng đang cung cấp. Ví dụ nếu v2 từ 83,33% tụt về 80%, bản đó vẫn đạt sàn giả định 80% nhưng vượt mức giảm cho phép 2 điểm.

## 5. Phát hành v2

[PR #1](https://github.com/lqkhanhno/K5-Track2-DAY26-LeQuocKhanh-2A202603742-LLMOps-AgentOps-Release-Observability/pull/1) · [Actions](https://github.com/lqkhanhno/K5-Track2-DAY26-LeQuocKhanh-2A202603742-LLMOps-AgentOps-Release-Observability/actions/runs/48974503106) · [Ảnh kết quả](../../submission/evidence/cp4-actions.jpg) · [CI local](../../submission/evidence/cp4-ci.txt)

Giữ logix-mini, temperature 0,2 và schema lookup_order. Prompt v2 nêu điều kiện chuyển cấp, mô tả riêng P1–P3 và thêm ví dụ khách VIP giao trễ. Với mock này, ví dụ còn tác động đến xác suất đúng của category. Không thể quy toàn bộ mức tăng cho riêng quy tắc P1.

| Chỉ số | v1 | v2 |
|---|---:|---:|
| Score | 63,33% | 83,33% |
| Category | 70% | 80% |
| Priority | 70% | 90% |
| Escalate | 50% | 80% |
| JSON hợp lệ | 95% | 95% |
| Tool error | 0% | 0% |
| p95 (ms) | 1.082,3 | 1.116,1 |
| USD/ticket | 0,000064 | 0,000075 |

Thêm 33,8 ms ở p95 (+3,12%, giới hạn +30%) và 0,000011 USD/ticket (+17,19%, giới hạn +100%) đổi lấy 6 quyết định chuyển cấp đúng thêm. JSON vừa chạm sàn nên vẫn phải theo dõi lỗi định dạng.

[Bộ lọc v1](../../submission/evidence/cp2-filter.jpg) cho phép tìm lại T006. So với trace v1 ở mục 3, [b963744e7efadbb0e3d0bdcaaf723f0f](../../submission/evidence/cp4-T006.jpg) của cand-95a322c5 giữ hoan_tien/P2 và sửa true thành false. T012 vẫn bị bỏ sót chuyển cấp dù priority đã về P1.

[rel-58fd28d09d](../../submission/reports/rel-58fd28d09d-gate.json) bị paused khi timeout 0,3 giây chỉ cho phép chấm 16/20 ở cả hai bản, dưới 90%. Bỏ timeout, [rel-e68cf3b6b0](../../submission/reports/rel-e68cf3b6b0-candidate.json) có đủ 20/20 và [đạt cả 5 check](../../submission/reports/rel-e68cf3b6b0-gate.json). Nhãn production chuyển sang v2, digest sha256:95a322c5853cf50f. [Ảnh PR đã merge](../../submission/evidence/cp4-pr-green.jpg).

## 6. Sự cố INC-260742

[PR #2](https://github.com/lqkhanhno/K5-Track2-DAY26-LeQuocKhanh-2A202603742-LLMOps-AgentOps-Release-Observability/pull/2) giữ ở draft · [Ảnh PR](../../submission/evidence/cp5-pr-red.jpg) · [Actions trên e9d6e98](https://github.com/lqkhanhno/K5-Track2-DAY26-LeQuocKhanh-2A202603742-LLMOps-AgentOps-Release-Observability/actions/runs/48974887428) · [Ảnh gate đỏ](../../submission/evidence/cp5-actions.jpg)

Ngày 12/12/2026, giờ Việt Nam theo [audit](../../release/audit_log.jsonl) và thời điểm tạo report.

| Giờ | Sự kiện | Production |
|---|---|---|
| Sau 19:34:27 | [make-fault](../../submission/evidence/cp5-fault.txt) sinh sha256:1f816dbf0e18217c | v2 |
| 19:35:17 | [rel-a62aa473ae](../../submission/reports/rel-a62aa473ae-gate.json) blocked | v2 |
| 19:35:25 | [rel-85f4dcd874](../../submission/evidence/cp5-override.txt) override-promoted | v3 |
| 19:35:30 | [eval-main-2b11a769](../../submission/reports/eval-v3-hotfix-1f816dbf.json) xác nhận 0/20 JSON hợp lệ | v3 |
| 19:35:34 | [rel-8cc04232fc](../../submission/evidence/cp5-rollback.txt) rolled-back | v2 |

[Diff](../../submission/evidence/cp5-diff.txt) chỉ ra max_tokens giảm 256 → 40. Mock cắt ở 120 ký tự khi vượt ngân sách. Trong [candidate](../../submission/reports/rel-a62aa473ae-candidate.json) lọc [cand-1f816dbf](../../submission/evidence/cp5-filter.jpg), T005 [8129e4336261f158fcc12cf496a0627f](../../submission/evidence/cp5-T005.jpg) dừng ở “tủ lạnh mi”, T006 [88231a175a55d86774ff4f2445161e5f](../../submission/evidence/cp5-T006.jpg) ở “thành cô”. Cả hai thiếu dấu đóng chuỗi summary và ngoặc cuối, finish_reason=length. Hệ thống phía sau không thể đọc kết quả phân loại.

Chỉ dùng ngưỡng tuyệt đối vẫn bắt được lỗi này vì JSON hợp lệ giảm từ 95% xuống 0%, dưới sàn 95%. Score giảm 83,33 điểm phần trăm, vượt mức 2. Tool error 0%, p95 còn 0,8816 lần và cost còn 0,8267 lần baseline. Chi phí thấp do cắt mất đầu ra.

Override mô phỏng yêu cầu Sales dùng emergency-promotion-v1 với reason Sales-request-controlled-simulation-token-cap và ticket INC-260742. Nên yêu cầu người duyệt độc lập, thời hạn ngắn, giới hạn lưu lượng và tự động rollback khi tỷ lệ JSON hỏng vượt 5%. Bổ sung kiểm thử parse JSON trên đầu ra dài và cảnh báo finish_reason=length trước khi giảm token.

```powershell
python src/run.py rollback --to-version 2 --reason Restore-valid-JSON-after-truncation --ticket INC-260742
```

Lệnh mất 3,950 giây gồm khởi động CLI và đồng bộ Langfuse. Hai mốc audit cách nhau 9 giây, bao gồm cả eval. Registry giữ sẵn v2 và digest nên chỉ cần dời nhãn, không phải build hay deploy lại. File hotfix được lưu làm đầu vào tái hiện theo SUBMISSION.md, không merge PR #2.

## 7. Canary và drift

[Hai test canary](../../tests/test_my_canary.py) chọn session có bucket từ 5 đến 24. Nếu chỉ băm lại, bucket 12 ở stable tại 5% sẽ chuyển sang canary tại 25%. Router lưu quyết định đầu tiên đến khi đóng ticket, kể cả khi tăng lên 50%. Test thứ hai kiểm tra abort trả đúng danh sách cần drain theo thứ tự, bỏ session đã đóng, giữ cohort cũ và đưa session mới về stable kể cả khi tăng lại tỷ lệ.

[PSI 0,3528](../../submission/evidence/drift.txt) vượt 0,2. Giao trễ tăng từ 40% lên 57,5%, hoàn tiền giảm từ 25% xuống 10%. [Peak ds-cc78a83744](../../submission/reports/eval-v2-peak.json) giữ nguyên v2. Score tăng từ 83,33% lên 86,67%, escalate tăng 80% lên 90%, category và priority giữ 80% và 90%. Tuy vậy JSON hợp lệ giảm từ 95% xuống 90%, dưới sàn. Chưa thể quy kết nguyên nhân cho riêng thay đổi tỷ trọng vì ticket trong hai tập khác nhau.

Theo dõi khi PSI từ 0,1. Khi vượt 0,2 hai cửa sổ liên tiếp có ít nhất 100 mẫu mỗi cửa sổ, đối chiếu với cùng mùa và đo score từng category. Chỉ đánh thức trực ca nếu kèm vi phạm gate hoặc SLO. Bộ 20 mẫu này đủ minh họa, dễ dao động nếu dùng để báo trực tiếp.

## 8. Khó khăn

GitHub không tự tạo lượt chạy khi mở PR #1. Đã dùng workflow_dispatch của chính eval-gate.yml trên codex/v2 tại commit 606aaba, truyền release/bundles/v2.yaml và kiểm tra kết quả trên SHA của PR. Báo cáo eval mặc định đặt tên theo digest, vì vậy phải dùng --out riêng cho mẫu 10 ticket và peak để tránh ghi đè.

## 9. Tự đánh giá dự kiến

Ước tính C1 10/10, C2 15/15, C3 25/25, C4 18/20, C5 18/20, C6 9/10, tổng 95/100. B1 và B2 dự kiến mỗi phần 5/5. Chưa có kết quả test ẩn. Cả hai lần chạy Actions được kích hoạt thủ công trên commit PR, ảnh kết quả tách riêng với ảnh PR. Việc nộp LMS do học viên thực hiện.

Điểm đáng chú ý là cùng một digest có thể bị tạm dừng rồi được phát hành khi thay đổi độ phủ của judge. Do đó cần lưu cả policy, dữ liệu và báo cáo của từng lần quyết định bên cạnh version.

## 10. Nguồn và công cụ

- [Đề và checkpoints](../../CHECKPOINTS.md), [policy](../../release/policy.yaml), [mock](../../src/lab/mock_llm.py), [audit](../../release/audit_log.jsonl).
- [Langfuse Cookbook cho Google ADK](https://colab.research.google.com/github/langfuse/langfuse-docs/blob/main/cookbook/integration_google_adk.ipynb) được dẫn trong mã mẫu.
- OpenAI Codex hỗ trợ triển khai code và test, thiết kế prompt, chạy CLI, thao tác GitHub và soạn báo cáo theo kết quả thực nghiệm.
