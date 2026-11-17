# Kế hoạch hoàn thành phần Người 2 và bàn giao project

Ngày lập: 17/11/2026. Issue: TCA-6. Trạng thái: **đã được Chí Ân Trần duyệt ngày 17/11/2026** qua bình luận `01a1e9af-d2fb-7b91-b224-d935a2099cd4`: “T duyệt qua plan trên”. Phạm vi, trình tự và tiêu chí đề xuất bên dưới đã được duyệt; Leader được phép giao Worker triển khai, Reviewer review cuối.

Mục tiêu là hoàn thành tracking/counting, tích hợp detector của Người 1 và có bộ kết quả, báo cáo, slide, demo chạy lại được. Lần lập kế hoạch này chỉ khảo sát và viết tài liệu; chưa triển khai thuật toán, chưa giao Worker/Reviewer và chưa cập nhật Google Sheets.

## 1. Căn cứ đã kiểm tra

| Hạng mục | Bằng chứng ngày 17/11/2026 | Ý nghĩa với kế hoạch |
| --- | --- | --- |
| Checkout được giao | `agent/leader/tca-6`, điểm bắt đầu `a42bae0`; tracker, counter, pipeline, overlay và camera/detection còn stub | Không coi checkout này là bản MVP đã chạy được |
| Kiểm tra hiện tại | `python -m pytest -q`: **5 passed**, Python **3.14.3** | Chỉ xác minh smoke/contract của scaffold; chưa xác minh runtime OpenCV hoặc Python 3.11 |
| Nhánh Người 1 trong Git local | `origin/feat/member1-camera-detection` tại `cc5d300`; có `detector.py`, config hai clip, labels, evaluator và test detection | Tái sử dụng phần Người 1 sau khi kiểm tra baseline; không viết lại detector từ đầu |
| Contract detector | Đã đọc `ParcelDetector.process(frame)` tại `cc5d300`: trả `(detections, mask)`; detections theo tọa độ toàn frame, mask theo ROI | Tracker/counter/overlay phải dùng cùng hệ tọa độ; tránh cộng offset hai lần |
| Config và labels | Đã đọc `config/clip1.yaml`, `clip2.yaml` và hai CSV tại `cc5d300`; mỗi CSV có 6 sự kiện `time_s,note`; config còn `line_y: 360`, `direction: down` | Cần sửa lệch cấu hình trước khi chấm đếm |
| Dữ liệu gốc | `data/raw_videos/` và `data/test_videos/` trong worktree và thư mục nguồn của project chỉ thấy `.gitkeep` | Chưa thể benchmark clip thật; cần cung cấp clip qua kênh nhóm được phép truy cập |
| Bàn giao và knowledge | Đã đọc `.agents/HANDOFF.md` và `docs/project_knowledge.md` trên `agent/leader/tca-2` tại `09b2a43` | Knowledge chưa có trong checkout này; đưa tài liệu đã duyệt vào bản tích hợp để tránh mất ngữ cảnh |
| Nhóm thực thi | GG Last Year có Leader, Worker, Reviewer và Assistant theo roster Multica đã đọc | Dùng đúng vai trò người dùng yêu cầu; chưa kích hoạt agent nào |

Handoff mô tả clip 1920×1080, chuyển động trái → phải qua vạch dọc `x=960`. Đây là căn cứ đề xuất cho cấu hình, cần đối chiếu trực tiếp video khi có. CSV thời gian tự nó không xác minh được vị trí vạch hay hướng chuyển động.

Các số **68 test** trên nhánh Người 1, **125 test** và kết quả prototype `0ca09e3` (**clip1 4/6, clip2 6/6; 10 TP, 0 FP, 2 FN**) là số lịch sử trong handoff, chưa chạy lại ở TCA-6. Không dùng chúng làm kết quả nghiệm thu mới. Chưa mở lại Task Tracker/Test Log/Project Guide trên Google Sheets; mã task và trạng thái trong kế hoạch xuất phát từ handoff.

## 2. Phạm vi và quyết định đề xuất để duyệt

1. **MVP:** Python/OpenCV/NumPy; video có sẵn và đường vào webcam Logitech Brio 105. Hoàn thành tracking, đếm có hướng, overlay, CSV, đánh giá, hướng dẫn, báo cáo, slide và demo. Giữ YOLO, ROS 2, AGV và giao diện web ngoài phạm vi.
2. **Tái sử dụng:** đưa phần Người 1 tại SHA đã xác minh vào branch triển khai bằng commit tích hợp có review, giữ `AGENTS.md`, skill và lịch sử của branch được giao. Tham khảo riêng các prototype `a087e68`, `7de4c5c`, `c6bf24d`; đọc và kiểm thử từng phần trước khi dùng lại. Không xem việc khôi phục prototype là đã hoàn thành bài.
3. **Vạch/hướng:** mặc định cho hai clip là vạch dọc ở tọa độ toàn frame `x=960`, hướng `right`, theo handoff. Chốt schema tối thiểu, ví dụ `line_position`, `direction`, `hysteresis_px`; suy trục x/y từ hướng. Đồng bộ counter, config, overlay, tài liệu và test; không để `line_y/down` cũ áp nhầm vào clip. Nếu video không khớp handoff, sửa cấu hình và ghi lại căn cứ trước benchmark.
4. **Tracker:** greedy centroid matching một-một, ngưỡng khoảng cách, giới hạn frame mất, thứ tự xử lý xác định. Cho phép giữ cùng ID khi đảo chiều; counter chịu trách nhiệm lọc hướng. Chưa thêm bộ dự đoán phức tạp khi chưa có bằng chứng cần thiết.
5. **Đếm/reset:** chỉ đếm khi có hai quan sát hợp lệ ở hai phía ổn định của vạch, đúng hướng; dead band dùng hysteresis chống rung. Một ID được đếm tối đa một lần trong một phiên. Track chỉ còn trạng thái mất không tự phát sinh sự kiện. Bắt đầu run mới tạo tracker/counter và CSV mới; nếu có reset live, đóng phiên cũ rồi tạo phiên mới để không lẫn ID/tổng/log.
6. **Chất lượng đề xuất:** trên hai clip gốc đầy đủ, mục tiêu mỗi clip **6 TP, 0 FP, 0 FN**, tổng **12/12**, dung sai ghép sự kiện **0,5 giây**. Đây là tiêu chí cần duyệt, chưa phải cam kết đã đạt. Nếu sau sửa lỗi có bằng chứng vẫn hụt, báo cáo từng lỗi và xin quyết định chấp nhận giới hạn hoặc bổ sung phạm vi; không tự hạ tiêu chí.
7. **Thời gian thực:** mục tiêu FPS xử lý headless trung bình ≥ FPS nguồn tại độ phân giải/ROI nghiệm thu trên máy demo. Báo riêng thời gian khởi tạo, FPS xử lý, FPS toàn pipeline và cấu hình máy; chế độ hiển thị/xuất video đo riêng. Nếu máy chưa đạt, báo khoảng thiếu và phương án có số đo trước khi đổi độ phân giải hoặc tiêu chí.

Phạm vi bảo đảm chống đếm trùng là theo ID/phiên. Vật thể mất quá hạn rồi nhận ID mới vẫn có nguy cơ bị đếm lại; cần kiểm thử và mô tả giới hạn. Bộ dữ liệu hai clip cùng một carton chỉ xác minh điều kiện đó, chưa đủ chứng minh tổng quát với nhiều loại kiện hoặc che khuất nặng.

## 3. Trình tự thực thi sau khi được duyệt

Các chặng dưới đây là mốc trong **một luồng triển khai tích hợp**, không tách tracker, counter và pipeline thành các PR song song phụ thuộc nhau. Worker phụ trách một issue triển khai với các commit dễ review; Reviewer nhận một nhiệm vụ riêng khi có bản bàn giao đầy đủ.

| Chặng | Công việc và sản phẩm | Điều kiện qua chặng | Chủ trì / ước lượng |
| --- | --- | --- | --- |
| P0 — Xác minh base và đầu vào | Ghi branch/SHA, working tree, skill; tích hợp có kiểm soát detector/config/labels/evaluator từ `cc5d300` và knowledge đã duyệt; kiểm tra hai clip, FPS, kích thước, ROI, thời lượng, checksum và quyền dùng dữ liệu | Có baseline test mới; có danh sách dữ liệu thiếu; mọi thay đổi nằm trên branch được giao và giữ ancestry bắt buộc | Worker; Leader kiểm tra phạm vi. 0,5 ngày |
| P1 — Contract và harness | Chốt vạch/hướng, hệ tọa độ, output track hiện hữu/mất, quy tắc timestamp/frame, reset; tạo chuỗi `Detection` tổng hợp và fixture cho test | Có contract ngắn và test đầu vào xác định, gồm ROI lệch gốc; không cần camera để chạy CI | Worker. 0,5 ngày |
| P2 — Tracking và đếm | Hoàn thành matching, vòng đời ID, mất/tìm lại track, hysteresis, đếm đúng hướng, dedupe/reset; thay test mong `NotImplementedError` bằng kiểm tra hành vi | Bộ ca ở mục 5 đạt, chạy độc lập detector; không đếm từ track chưa được quan sát lại | Worker. 1–1,5 ngày |
| P3 — Pipeline sử dụng được | Nối nguồn hình → detector → tracker → counter → overlay/CSV; CLI đọc config và nguồn; headless, xuất video tùy chọn; quản lý capture/writer/file khi EOF, thoát hoặc lỗi | Video tổng hợp chạy end-to-end cho số sự kiện đúng; CSV và video mở được; không cần webcam/GUI trong CI | Worker. 1 ngày |
| P4 — Benchmark và sửa lỗi có căn cứ | Chạy hai clip đầy đủ, đối chiếu labels và config, xuất event CSV/metrics/video; điều tra warm-up và các FN; đo FPS, kiểm tra tình huống khó | Có bằng chứng tái lập theo mục 4; đạt mục tiêu đã duyệt hoặc nêu rõ phần chưa đạt để quyết định | Worker; Leader theo dõi blocker. 1–1,5 ngày sau khi có clip |
| P5 — Bộ bàn giao học phần | Cập nhật README/architecture/algorithms/experiments; viết phần phương pháp, kết quả, giới hạn của Người 2; kết hợp phần Người 1; chuẩn bị slide và demo, script thuyết trình, checklist chạy lại | Người mới làm theo hướng dẫn chạy được; mọi số liệu truy về run có SHA/config/video; có file slide và demo thực tế | Worker; Assistant hỗ trợ giải thích khi được hỏi. 1 ngày |
| P6 — Review cuối và chốt | Reviewer đọc diff và chạy lại các kiểm tra liên quan trên SHA bàn giao; Worker sửa finding; Reviewer kiểm lại phần sửa; Leader tổng hợp kết quả/giới hạn | Không còn finding nghiêm trọng chưa xử lý; có kết luận review gắn SHA và bộ artifact cuối; chuyển chờ người dùng nghiệm thu | Reviewer → Worker khi cần → Leader. 0,5–1 ngày |

Ước lượng **5,5–7 ngày công**, phụ thuộc chất lượng phần tái sử dụng và vòng sửa review; không bao gồm thời gian chờ clip, phần cứng hay phản hồi duyệt. Đây là ước lượng khối lượng, không phải thời điểm hoàn thành đã đặt lịch. Có thể làm P0–P3 và phần phương pháp của P5 bằng dữ liệu tổng hợp khi thiếu video; P4, kết quả cuối và demo thật vẫn cần clip.

## 4. Đánh giá, bằng chứng và giới hạn dữ liệu

### Chạy hai clip và kiểm tra warm-up

- Giữ nguyên video gốc và nhãn 6 sự kiện/clip. Xác nhận trực quan vạch, hướng và timestamp; nếu nhãn sai, ghi lý do sửa và lưu dấu vết trước khi chấm lại.
- Dùng config riêng cho từng clip. Tránh resize ngầm vì ROI đang theo frame 1920×1080 trong khi mục width/height của config mẫu là 1280×720. Nếu resize, phải biến đổi đồng bộ ROI, vạch, bbox và ngưỡng có liên quan.
- Handoff ghi clip1 bỏ lỡ sự kiện khoảng **0,60 s** và **4,44 s**, với warm-up **150 frame**; clip2 dùng **45 frame**. Kiểm tra mask/detections/tracks từng đoạn để phân biệt lỗi nền, mất ID hay crossing. Các mốc và nguyên nhân này vẫn là giả thuyết cần xác minh trên lần chạy mới.
- Nếu cần nền ban đầu sạch, chốt cách thu/cung cấp nền phù hợp cả video và camera. Không dùng thông tin tương lai để tuyên bố thuật toán live, không bỏ đầu clip hay loại sự kiện trong warm-up để nâng recall.
- Dùng evaluator có sẵn: event CSV `frame,time_s,track_id`, truth CSV `time_s,note`, matching một-một với tolerance 0,5 s. Chốt rõ chỉ số frame bắt đầu từ đâu; timestamp video theo thời gian nguồn, giữ mốc gốc kể cả warm-up, không lấy thời gian xử lý làm thời gian sự kiện.
- Báo từng clip: GT count, predicted count, TP/FP/FN, precision/recall/F1, sai số đếm và danh sách sự kiện sai. Khớp tổng đếm chưa đủ vì FP có thể bù FN.

### Tái lập kết quả

Mỗi lần benchmark lưu: mã run, commit SHA, phiên bản Python/OpenCV, thông số máy, checksum/tên clip, FPS/kích thước nguồn, config thực dùng, lệnh chạy, event CSV, metric và đoạn/hình minh họa lỗi. Tách thư mục output theo clip/run để không ghi đè. Đo ít nhất 3 lần cùng cấu hình, công bố trung vị và khoảng FPS; không trì hoãn xử lý video để giả lập FPS cao.

`results/` và video đang bị Git ignore. Bản bàn giao cần đính kèm hoặc đưa vào kho nhóm được phép truy cập các CSV, metric, video/demo; ghi rõ cách lấy dữ liệu gốc. Chỉ có đường dẫn local hay screenshot terminal không đủ để người nhận tái lập. Không commit raw video lớn vào Git mặc định.

### Những kiểm tra phụ thuộc đầu vào bổ sung

- T-04 tốc độ cao, T-06 dừng/chạy lại, T-07 đảo chiều: bắt buộc có test detections/video tổng hợp; ghi riêng kết quả thực nghiệm thật nếu có footage tương ứng.
- Hai kiện sát nhau, thay đổi ánh sáng/kích thước và che khuất: kiểm thử trong dữ liệu có sẵn; nếu chưa có footage thì đánh dấu chưa đánh giá thực tế, không suy rộng từ hai clip hiện tại.
- Precision/recall **detection theo frame** cần bbox labels thích hợp. Event labels chỉ đủ cho đánh giá **counting**. Nếu rubric bắt buộc metric detection, Người 1 cần cung cấp/gán bbox labels theo protocol thống nhất; đó là phụ thuộc bổ sung, không thay bằng counting precision/recall.
- Kiểm tra webcam thật cần máy có Brio 105 và người vận hành. Nếu không có trong runtime, bàn giao hướng dẫn smoke test để người dùng chạy, ghi trạng thái chưa xác minh phần cứng; không báo đã pass.
- Thiếu rubric chính thức: kế hoạch mặc định README và handoff. Nếu yêu cầu nộp có định dạng/ngưỡng khác, đối chiếu trước khi chốt report/slide.

## 5. Ma trận kiểm thử và nghiệm thu

| Nhóm | Tình huống bắt buộc | Kết quả mong đợi |
| --- | --- | --- |
| Contract/ROI | Lấy tuple detector đúng; ROI lệch gốc; giữ frame native hoặc transform nhất quán | Track, vạch và overlay cùng tọa độ toàn frame; không lệch hai lần offset |
| Tracker cơ bản | Rỗng, tạo mới, cùng vật qua nhiều frame, nhiều detection cạnh tranh một track, khoảng cách vượt ngưỡng, trường hợp hòa | ID ổn định trong khả năng centroid matching; liên kết một-một và xác định; tạo track mới đúng lúc |
| Vòng đời | Mất trong ngưỡng rồi thấy lại; vượt ngưỡng; mất gần vạch; đối tượng ra/vào khung | Giữ/xóa ID đúng quy tắc; track mất không tự tạo event; ghi giới hạn tái nhận dạng |
| Hướng/chuyển động | Phải/trái/lên/xuống theo config được hỗ trợ; chuỗi `940 → 975 → 945`; đứng im; đảo chiều | Tracker có thể giữ cùng ID; counter chỉ đếm hướng cấu hình và không đếm lặp ID |
| Hysteresis | Rung sát vạch; đúng trên vạch; bước nhảy qua hai phía; lần đầu nhìn thấy ở phía sau vạch | Không đếm do rung hoặc thiếu lịch sử phía trước; crossing hợp lệ đúng một lần |
| Phiên/reset | Hai lần chạy, hoặc reset nếu có giao diện live | Tổng/ID/log không lẫn phiên; không reset nền giữa chừng mà giữ dữ liệu đếm cũ ngoài quy tắc |
| Pipeline/CLI | Video tổng hợp có GT; EOF; thoát người dùng; nguồn/config sai; headless; save video | Đếm và log đúng; báo lỗi có ích và exit code phù hợp; giải phóng tài nguyên; output đọc được |
| Evaluation | Ghép một-một, event trùng, event thiếu/thừa, mốc sát dung sai và trường hợp rỗng | TP/FP/FN và metric đúng; không ghép hai event cho một GT |
| Clip thật | Hai clip đầy đủ, mỗi clip 6 GT; warm-up không bị loại khỏi chấm | Đạt mục tiêu 6 TP/0 FP/0 FN mỗi clip hoặc báo bằng chứng chưa đạt để xin quyết định |
| Hiệu năng | Cùng máy/config; 3 lần; headless và chế độ demo | Có số đo tái lập; đánh giá mục tiêu FPS theo mục 2, không dùng thời gian phát video thay thời gian xử lý |
| Bàn giao/review | Cài môi trường sạch Python 3.11+; lệnh README; bộ test phù hợp; chạy lại demo; review cuối | Không phụ thuộc webcam/GUI trong CI; hướng dẫn và artifact khớp SHA Reviewer duyệt |

Test phải kiểm tra hành vi có giá trị, không chỉ xác nhận implementation. Giữ kiểm tra Người 1 có liên quan, thay các scaffold test đã hết ý nghĩa; không giữ kỳ vọng `NotImplementedError` cho chức năng đã hoàn thành. CI hiện dùng Python 3.11, cần kiểm tra trên phiên bản đó trong giai đoạn triển khai.

## 6. Đối chiếu toàn bộ 15 task Người 2

Trạng thái gốc trong handoff: W1-04 In Review 85%, các mục còn lại Not Started. Bảng này phân bổ việc cần làm, không cập nhật trạng thái tracker.

| Task | Chặng | Bằng chứng đóng task dự kiến |
| --- | --- | --- |
| W1-04 | P0–P1 | Contract detector → tracker, full-frame/ROI và test tích hợp |
| W1-05 | P1 | Harness detections tổng hợp, chạy không cần camera/detector |
| W2-03 | P2 | Ghép centroid một-một, giữ ID và test |
| W2-04 | P2 | Gate khoảng cách, quy tắc đảo chiều và test `940 → 975 → 945` |
| W2-05 | P2 | Test New/Persistent/Lost, xung đột ghép và hết hạn |
| W3-04 | P2 | Test mất rồi thấy lại quanh vạch, vượt ngưỡng mất |
| W3-05 | P2–P3 | Crossing đúng hướng và hysteresis, config vạch dọc đúng labels |
| W4-03 | P2–P3 | Dedupe theo ID và test ranh giới phiên/reset |
| W4-04 | P3 | Overlay bbox/ID/ROI/vạch/tổng/FPS được kiểm tra trên output |
| W4-05 | P3 | CSV tương thích evaluator, timestamp/frame được quy định và kiểm thử |
| W5-04 | P4 | CSV, metric và video của cả hai clip tại SHA bàn giao |
| W5-05 | P4 | Số đo FPS; test nhanh, dừng/chạy lại, ngược chiều; phân biệt dữ liệu tổng hợp và footage thật |
| W6-03 | P5 | Mô tả thuật toán/flowchart, tham số, kết quả và giới hạn Người 2 |
| W6-04 | P3–P5 | Lệnh chạy một bước sau setup, demo và hướng dẫn xử lý lỗi thường gặp |
| W6-05 | P5–P6 | Slide cuối, script demo, rehearsal/checklist và kết luận review |

## 7. Phân công, theo dõi và điều kiện bàn giao cuối

- **Leader:** tiếp nhận duyệt, giữ scope/tiêu chí, giao một issue triển khai cho Worker, kiểm tra các mốc P0–P5 và bằng chứng, chuyển Reviewer khi bản tích hợp sẵn sàng; sau review tổng hợp để người dùng nghiệm thu. Không tự đóng `done` thay người dùng.
- **Worker:** thực thi P0–P5 theo thứ tự phụ thuộc, commit code/test/docs thuộc phạm vi, báo thiếu dữ liệu sớm, bàn giao SHA cùng hướng dẫn và artifact; sửa finding của Reviewer.
- **Reviewer:** review cuối độc lập ở P6 trên SHA được chỉ định, kiểm tra code và bằng chứng thực nghiệm, nêu mức độ finding và xác nhận lại phần sửa. Không dispatch review trước khi có bản bàn giao cụ thể.
- **Assistant:** trả lời câu hỏi và tổng hợp tiến độ dựa trên issue, commit, kết quả thật khi được yêu cầu; không tự suy ra phần trăm hoàn thành hoặc chạy thêm luồng sửa cùng file. Chỉ gọi khi có yêu cầu cụ thể, không kích hoạt vòng phản hồi tự động không cần thiết.
- **Chí Ân Trần/nhóm:** duyệt kế hoạch, cung cấp hai clip gốc hoặc vị trí truy cập được và rubric nếu có; vận hành xác minh webcam khi cần; quyết định nghiệm thu cuối.

Mọi issue thực thi/review phải thuộc project **Com-Vision Assignment** (`0719f665-9d46-4091-9993-1cf6f25a66a5`), giữ context nhóm **GG Last Year** (`c7db5174-7012-4a1b-a5d7-b08130019f45`). Trước dispatch, kiểm tra assignee/lịch sử để tránh giao trùng và kiểm tra agent đọc được `.agents/skills/karpathy-guidelines/SKILL.md`. Agent mới phải được thêm workspace skill `8d4e7612-f836-46c9-94ce-02990ecaef6b` mà không thay các skill đang có.

Nếu agent đọc PDF/DOCX/PPTX/XLSX gốc trong quá trình làm báo cáo, đưa đầy đủ chính sách Microsoft MarkItDown của nhóm vào brief: kiểm tra công cụ, chuyển bản gốc sang Markdown riêng, xác minh nội dung rồi đọc; kiểm tra bản gốc/render khi hình, bảng, công thức hoặc layout quan trọng; báo giới hạn nếu không chuyển được. Không coi brief nhóm tự động đến mọi agent.

Mỗi mốc bàn giao ghi rõ: đã hoàn thành gì, bằng chứng ở SHA/run nào, còn thiếu gì và bước kế tiếp. Chỉ cập nhật Task Tracker/Test Log bằng kết quả thực tế và quyền chỉnh sửa phù hợp; nếu chưa có quyền/công cụ thì bàn giao bảng cập nhật cho người dùng. Không lấy trạng thái handoff làm trạng thái hiện tại.

Project sẵn sàng nghiệm thu khi: chức năng và test đã đạt; hai clip có kết quả theo tiêu chí đã duyệt; performance được đo; code/config/docs thống nhất; CSV/metric/video/slide/demo tới được người nhận; giới hạn và kiểm tra phần cứng chưa làm được đã được nêu rõ; Reviewer không còn finding nghiêm trọng; người dùng có bộ lệnh tái lập. Không tự tuyên bố hoàn tất benchmark hoặc demo thật khi chưa có video.

## 8. Nội dung cần duyệt và đầu vào cần bổ sung

Đề nghị duyệt phạm vi và thứ tự **P0 → P6**, việc tái sử dụng phần Người 1/prototype sau kiểm chứng, quy tắc vạch/hướng và đếm/reset ở mục 2, mục tiêu **12/12 với 0 FP** cùng tolerance 0,5 s, mục tiêu FPS tương đối với nguồn, và trình tự **Worker thực thi → Reviewer review cuối → Leader bàn giao**.

Hai đầu vào cần bổ sung cho nghiệm thu thật là **clip1/clip2 gốc** và **rubric/định dạng nộp nếu có**. Chưa có clip vẫn có thể bắt đầu P0–P3 sau khi duyệt; chỉ phần benchmark/demo thực tế bị phụ thuộc. Nếu rubric yêu cầu bbox metrics, footage tình huống khác hoặc webcam thực tế, bổ sung đầu vào tương ứng trước khi chốt nghiệm thu.

Yêu cầu duyệt này xuất phát trực tiếp từ mô tả TCA-6: **“Sau khi tôi duyệt plan, Leader gọi Worker để thực thi; Reviewer review cuối cùng.”** Cổng duyệt đã được đáp ứng bằng bình luận xác nhận trên. Worker triển khai P0–P5 theo các phụ thuộc dữ liệu; Reviewer nhận P6 sau khi có SHA và bộ bằng chứng bàn giao cụ thể. Những mô tả khảo sát trước duyệt ở mục 1 giữ nguyên mốc thời gian, không phải kết quả thực thi mới.
