# Kiến thức dự án — Conveyor Object Counter

## Nguồn và phạm vi

Tài liệu này được đồng bộ ngày 17/11/2026 từ [`.agents/HANDOFF.md`](../.agents/HANDOFF.md) (bản audit bàn giao cho Member 2 ngày 17/11/2026) và các tài liệu repository hiện có: [README](../README.md), [architecture](architecture.md), [algorithms](algorithms.md), [development plan](development_plan.md), [team responsibilities](team_responsibilities.md), cùng danh sách file trong checkout lúc đồng bộ.

`HANDOFF.md` là tài liệu audit/handoff, không phải transcript đầy đủ của chat Codex. Lần đồng bộ này dùng handoff mà người dùng đưa vào `.agents`; không tra cứu trực tiếp chat GPT. Vì vậy các nhận định bên dưới được gắn với handoff hoặc repository cụ thể; không coi chúng là bằng chứng rằng đã đọc toàn bộ lịch sử chat. Các trạng thái, SHA và kết quả benchmark có ngày audit là dữ liệu lịch sử, cần xác nhận lại trước khi triển khai hoặc báo cáo.

## Mục tiêu và phạm vi

- Làm MVP đếm carton đi qua vạch ảo bằng xử lý ảnh cổ điển, với camera Logitech Brio 105 cố định hoặc video đã quay.
- Stack theo README: Python 3.11+, OpenCV, NumPy, PyYAML và pytest.
- Pipeline dự kiến: camera/video → tiền xử lý → foreground mask → phân đoạn → detection → tracking → đếm có hướng → hiển thị và đánh giá.
- YOLO, ROS 2 và tích hợp AGV nằm ngoài phạm vi ban đầu theo README.
- README tại checkout này tự mô tả repository là scaffold; tài liệu architecture cũng nói API còn là placeholder. Không suy ra rằng prototype lịch sử đã được tích hợp vào revision hiện tại.

## Phân công và hợp đồng tích hợp

| Phần | Chủ sở hữu theo handoff | Trách nhiệm |
| --- | --- | --- |
| Camera và detection | Member 1 | Lấy frame, tiền xử lý, foreground, phân đoạn và trả một `Detection` cho mỗi kiện tách biệt. |
| Tracking và counting | Member 2 | ID ổn định, đếm một lần theo hướng, overlay, event CSV, benchmark và demo. |
| Tích hợp | Cả nhóm | Cùng duyệt `models.py`/`pipeline.py`, thống nhất ground truth và tích hợp sau khi module độc lập được kiểm tra. |

Handoff mô tả `ParcelDetector.process(frame)` trả `(detections, mask)`. `detections` là `list[Detection]`; mỗi detection có `bbox=(x,y,w,h)`, `centroid=(x,y)` và `area` theo tọa độ toàn frame, trong khi mask chỉ có kích thước ROI. Nhánh Member 1 được nói là có test cho ROI lệch gốc. Lấy `detections` từ tuple và giữ đúng tọa độ toàn frame là điều kiện cần khi nối tracker.

## Quyết định và điểm cần xác nhận

| Chủ đề | Ghi nhận | Trạng thái / nguồn |
| --- | --- | --- |
| Bộ dữ liệu clip | Nhóm dùng hai clip thay cho ba; cả hai dùng cùng một carton. | Handoff ghi `W1-03` Done tại ngày audit; kiểm tra lại tracker nếu cần trạng thái hiện tại. |
| ROI | Dùng cấu hình ROI riêng theo clip vì camera đã xê dịch giữa hai lần quay. | Handoff; chưa xác nhận lại trên video trong checkout này. |
| Vạch đếm | Handoff nói hai clip 1920×1080 chạy trái sang phải, nhãn dùng vạch dọc `x=960` theo tọa độ toàn frame; prototype dùng `line_position: 960`, `direction: right`. | Mốc baseline trong handoff. Cần đối chiếu config và ground truth trước khi chốt. |
| Mâu thuẫn vạch | Architecture hiện mô tả đếm qua vạch ngang, còn handoff ghi config ở `cc5d300` vẫn có `line_y: 360`, `direction: down` sau revert. | Chưa thống nhất giữa scaffold, cấu hình bàn giao và nhãn; xác nhận trước khi tích hợp counter. |
| Ghép track | Prototype dùng greedy centroid matching, ngưỡng khoảng cách, giữ ID qua frame thiếu. | Mốc tham khảo, không phải quyết định đã xác nhận cho code hiện tại. Kiểm thử chuỗi `940 → 975 → 945` để chốt hành vi khi vật thể đảo chiều. |
| Đếm lặp và reset | Prototype đếm tối đa một lần trên mỗi ID trước reset. | Handoff nêu phạm vi reset của tổng, ID và CSV trong phiên live còn cần xác định. |
| Ground truth | Hai file nhãn lịch sử có sáu sự kiện mỗi clip, schema `time_s,note`; evaluator nhận `frame,time_s,track_id` và ghép sự kiện một-một với dung sai từng dùng 0,5 giây. | Cần xác nhận file/evaluator có trong branch triển khai và giữ schema tương thích. Ground truth hiện là sự kiện qua vạch; metric detection theo frame cần nhãn bbox riêng. |
| Base triển khai | Handoff đề xuất bắt đầu từ nhánh Member 1 đã xác minh, đọc và so từng phần prototype trước khi dùng lại. | Đề xuất trong handoff; chưa phải lệnh checkout/cherry-pick. Xác nhận branch và SHA được giao trước khi làm. |

## Snapshot Git và benchmark trong handoff

Các số sau là kết quả được ghi trong audit ngày 17/11/2026, không phải kết quả chạy trong lần đồng bộ tài liệu này:

| Mốc trong handoff | Mô tả | Pytest được ghi trong audit |
| --- | --- | --- |
| `main` / `origin/main` tại `b563f3b` | Scaffold: model `Detection`/`Track`, config mẫu và CLI đọc tham số; camera, detector, tracker, counter, pipeline là stub. | 5 pass; có test xác nhận tracker/counter ném `NotImplementedError`. |
| `origin/feat/member1-camera-detection` tại `cc5d300` | Đi trước main 18 commit; có detector, config clip, evaluation và labels; tracker/counter/pipeline/overlay/CLI đếm được đưa về stub khi bàn giao. | 68 pass trên snapshot. |
| Prototype tại `0ca09e3` | Tích hợp detector → tracker → counter → overlay, CSV event và CLI; có test pipeline với video tổng hợp. | 125 pass trên snapshot. |

Handoff ghi kết quả lịch sử của `0ca09e3`: clip 1 là 4/6, clip 2 là 6/6, tổng 10 TP, 0 FP, 2 FN. Hai miss của clip 1 ở khoảng 0,6 s và 4,4 s; warm-up lần lượt là 150 frame cho clip 1 và 45 frame cho clip 2. Dùng các số này làm mốc đối chiếu; chạy lại pipeline và ghi nguồn video, cấu hình, commit cùng metric trước khi cập nhật Test Log.

Checkout được kiểm kê khi đồng bộ chỉ liệt kê `data/raw_videos/.gitkeep` và `data/test_videos/.gitkeep`; không thấy video gốc hoặc thư mục labels trong danh sách file. Vì vậy không thể tái chạy benchmark clip thật từ dữ liệu đang có trong checkout này. Handoff cũng cảnh báo clip gốc bị Git bỏ qua.

### Cập nhật triển khai TCA-7 — 18/11/2026

Nhánh Người 1 tại `cc5d300` đã được tích hợp có chọn lọc: detector, camera, evaluator, hai file nhãn `time_s,note`, config theo clip và regression tests. Tracker, line counter, overlay, pipeline, CLI, event CSV và kiểm thử video tổng hợp đã được triển khai từ contract đã duyệt và prototype được đọc đối chiếu. Full test suite hiện có **129 passed** trên Python 3.14.3; Python 3.11 không có trong runtime này.

Ngày 18/11, Chí Ân cung cấp vị trí của hai video gốc ở thư mục project resource; chúng được mở trực tiếp read-only, không chép vào Git. Trên code SHA `d250b50`, mỗi clip được chạy headless ba lần với config/line hiện tại và nhãn được so theo dung sai 0,5 giây. Clip1: **4 TP, 0 FP, 2 FN** ở cả ba lần; clip2: **6 TP, 0 FP, 0 FN** ở cả ba lần. ROI, vạch dọc x=960, hướng phải, bbox/ID và tổng trên annotated video được kiểm tra trực quan ở video native-size.

Median headless rate là **9.23 FPS** cho clip1 (source 29.93 FPS) và **10.13 FPS** cho clip2 (source 29.94 FPS), đều dưới mục tiêu. Ảnh mask tại clip1 0.60 s/frame 18 và 4.44 s/frame 133 trống trong warm-up 150 frame, phù hợp với hai miss. Thử giảm warm-up xuống 1 frame tạo ba false positive và vẫn hụt hai nhãn; thử này không được đưa vào config. Chi tiết SHA/checksum, lệnh, event CSV, video và metric nằm trong [báo cáo benchmark](../experiments/real-footage-results-2026-11-18.md) và attachment của TCA-7. Brio 105 chưa được kiểm tra; Python 3.11 không có trong runtime. Benchmark lịch sử tại `0ca09e3` vẫn chỉ là mốc lịch sử.

## Việc của Member 2 theo snapshot task tracker

Handoff ghi `W1-04` In Review (85%) và 14 mục còn lại Not Started tại thời điểm audit. Đây là snapshot ngày 17/11, không phải trạng thái tracker đã xác minh lại.

| Task | Bằng chứng / bước tiếp theo ghi trong handoff |
| --- | --- |
| W1-04 | Contract đã có ở model/detector; xác nhận lấy `detections` từ tuple và tọa độ toàn frame khi nối tracker. |
| W1-05 | Prototype có mock detections và test harness độc lập với detector. |
| W2-03 | Prototype ghép greedy theo khoảng cách centroid và giữ ID trên chuỗi tổng hợp. |
| W2-04 | Prototype có ngưỡng khoảng cách; kiểm thử đảo chiều `940 → 975 → 945` cho thấy ghép vào cùng ID; chốt hành vi theo yêu cầu task và kiểm tra counter xử lý hướng. |
| W2-05 | Có unit test cho track mới, giữ ID, track mất và loại track quá hạn. |
| W3-04 | Kiểm tra giữ track qua số frame thiếu detection cho phép, nhất là khi mất rồi xuất hiện lại gần vạch. |
| W3-05 | Tích hợp đếm qua vạch có hướng, hysteresis và test ngược chiều; xác nhận cấu hình vạch dọc `x=960` nếu phù hợp ground truth. |
| W4-03 | Chốt phạm vi reset của tổng, ID và CSV; prototype đếm tối đa một lần mỗi ID trước reset. |
| W4-04 | Kiểm thử overlay bbox, ID, ROI, vạch, tổng và FPS trong pipeline. |
| W4-05 | Giữ schema event `frame,time_s,track_id` để tương thích evaluator. |
| W5-04 | Chạy pipeline bàn giao với clip gốc, tạo CSV sự kiện và chấm lại. |
| W5-05 | Đo FPS; Test Log T-04 (tốc độ cao), T-06 (dừng/chạy lại), T-07 (đảo chiều) còn Planned trong audit. |
| W6-03 | Bổ sung flowchart, phương pháp và kết quả vào `docs/algorithms.md`. |
| W6-04 | Xác nhận chạy một lệnh và quay demo; prototype có CLI và tùy chọn xuất video. |
| W6-05 | Handoff chưa thấy slide cuối, bằng chứng final QA hoặc rehearsal. |

## Điểm lệch và rủi ro kỹ thuật trong audit

- Nhánh Member 1 được handoff mô tả có camera, grayscale/Gaussian, nền median/MOG2, lọc vạch tối, morphology, connected components 8 hướng, bbox/centroid, preview và công cụ tái tạo hình. Ảnh trong `results/` cần clip để tạo lại.
- Handoff nói `W1-02` có ROI/hướng theo clip; cần dùng config riêng vì camera xê dịch. `W4-01` integration đang Blocked; `W4-02` Done nhưng chưa thử hai kiện sát nhau; `W5-02` Blocked vì thiếu clip thay đổi ánh sáng/kích cỡ.
- `W5-03` có so sánh định lượng median/MOG2 trên clip 2 và nhận xét định tính trên clip 1. `W5-01` In Progress; nếu yêu cầu precision/recall detection theo frame thì event labels hiện có chưa đủ, cần bbox labels. T-01 trong Test Log còn Planned.
- Một số SHA được tham chiếu tracker/foreground không resolve trong local Git của lần audit; handoff gợi ý tìm theo lịch sử và nội dung commit. Xác minh từng SHA trong repository/remote hiện hành trước khi dựa vào chúng.
- Prototype có thể tham khảo, nhưng handoff yêu cầu đối chiếu từng phần với nhánh bàn giao đã xác minh. Không chép kết quả lịch sử vào Test Log như thể đã chạy lại.

## Cách tiếp tục và cập nhật knowledge

1. Trước khi code, kiểm tra branch/SHA, working tree, tài liệu, config, labels và dữ liệu video; đọc `AGENTS.md` cùng skill `karpathy-guidelines`.
2. Bắt đầu bằng contract và chuỗi detection tổng hợp; kiểm tra New/Persistent/Lost, ngưỡng ghép, mất detection, hướng/reverse crossing, dedupe và reset.
3. Nối detector, overlay và CSV; dùng video tổng hợp trước, rồi clip gốc khi có. Ghi nguồn, config, commit và metric cho từng lần chạy.
4. Khi có dữ liệu hoặc quyết định mới, cập nhật mục liên quan và ghi ngày/revision/nguồn. Giữ riêng trạng thái đã xác minh, mốc lịch sử và câu hỏi đang mở.

## Tài liệu tham chiếu

- [Handoff audit trong repository](../.agents/HANDOFF.md) — nguồn chính cho trạng thái Git, task, contract và mốc benchmark lịch sử của tài liệu này.
- [Bản handoff người dùng đính kèm tại TCA-3](https://multica.ai/api/attachments/01a1e97c-2022-72c2-8a96-3e5e8900d9f1/download) — nguồn đối chiếu khi checkout không có `.agents/HANDOFF.md`; truy cập theo quyền Multica hiện có.
- [Task Tracker](https://docs.google.com/spreadsheets/d/1YjWrF7fCVfgK75XMIzy0ed0rayZ5-AJH5Z46qGVrZZY/edit?gid=211001), [Test Log](https://docs.google.com/spreadsheets/d/1YjWrF7fCVfgK75XMIzy0ed0rayZ5-AJH5Z46qGVrZZY/edit?gid=211002), [Project Guide](https://docs.google.com/spreadsheets/d/1YjWrF7fCVfgK75XMIzy0ed0rayZ5-AJH5Z46qGVrZZY/edit?gid=211003) — các liên kết do handoff cung cấp; chưa được mở/đối chiếu trong lần đồng bộ này.


## TCA-7 verification update — 2026-11-20

Current code SHA 0ff67b3c6c88799e39c16e1ca9b232fa39613a3c is on the managed TCA-7 worker branch. The original clips are readable at the authorized project resource. Clip1 and clip2 use their own ROI at native 1920x1080, a vertical line at x=960, direction right and 10 px hysteresis. Source checksums and config checksums are in the current acceptance report.

Three complete headless runs per clip each returned 6 TP, 0 FP, 0 FN at 0.5-second one-to-one event tolerance. Median throughput was 42.43 FPS on clip1 and 35.51 FPS on clip2, compared with source rates near 29.93 and 29.94 FPS. The previous 150-frame clip1 warm-up suppressed detections at labelled times 0.601 s and 4.444 s; the current one-frame causal seed and disabled global mask-fraction reset detect both. Current headless, profile, MP4 render, session, test and event-time evidence is recorded in the linked report. The 2026-11-18 d250b50 results remain the historical baseline.

Track IDs represent track instances. Distance-gate or missing-frame expiry can create a new ID when a carton is repositioned; a new rightward crossing may then create another event in the same session. Each new process initializes a fresh tracker, counter and CSV. Two sequential clip2 processes each returned six events and produced separate CSVs with identical content hashes. Physical carton re-identification is outside the accepted per-track, per-session scope.

Full suite: 133 passed on Python 3.14.3; focused tracker/counter/pipeline tests: 54 passed. Python 3.11 is unavailable locally, the Brio 105 hardware rehearsal remains unverified, the editable slide could not be authored because the Spaces and Artifact Tool runtimes are unavailable, and Git push authentication failed with SEC_E_NO_CREDENTIALS. Current task mapping is in the Member 2 handoff.
