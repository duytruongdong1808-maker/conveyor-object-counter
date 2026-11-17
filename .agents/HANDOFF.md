# Bàn giao Conveyor Object Counter cho Người 2

Audit ngày 17/11/2026. Người nhận là Member 2. Tại thời điểm audit, Member 2 vừa pull repo và chưa bắt đầu phần triển khai của mình. Xác nhận lại branch, SHA, working tree và dữ liệu trước khi dùng các mốc dưới đây.

## Repo và tài liệu

- Repo Windows `C:\Projects\Assignment Com-Vision\conveyor-object-counter`. [GitHub](https://github.com/duytruongdong1808-maker/conveyor-object-counter)
- [Task Tracker](https://docs.google.com/spreadsheets/d/1YjWrF7fCVfgK75XMIzy0ed0rayZ5-AJH5Z46qGVrZZY/edit?gid=211001), [Test Log](https://docs.google.com/spreadsheets/d/1YjWrF7fCVfgK75XMIzy0ed0rayZ5-AJH5Z46qGVrZZY/edit?gid=211002), [Project Guide](https://docs.google.com/spreadsheets/d/1YjWrF7fCVfgK75XMIzy0ed0rayZ5-AJH5Z46qGVrZZY/edit?gid=211003).
- MVP dùng Python, OpenCV, NumPy và camera Logitech Brio 105 hoặc file video. Mục tiêu là phát hiện, theo dõi và đếm carton qua vạch ảo bằng xử lý ảnh cổ điển. Member 1 phụ trách camera/detection. Member 2 phụ trách tracking/counting, overlay, CSV, benchmark và demo.

## Trạng thái Git đã kiểm tra

| Mốc | Trạng thái | Kết quả pytest trong audit |
| --- | --- | --- |
| `main`, `origin/main` tại `b563f3b` | Checkout local ở scaffold. Có `Detection`, `Track`, config mẫu, CLI đọc tham số. Camera, detector, tracker, counter và pipeline là stub. So sánh 30 file với snapshot không thấy khác biệt nội dung sau chuẩn hóa xuống dòng. | 5 pass. Có test xác nhận tracker/counter ném `NotImplementedError`. |
| `origin/feat/member1-camera-detection` tại `cc5d300` | Đi trước main 18 commit. Có detector, cấu hình clip, evaluation và nhãn CSV. Tracker, counter, pipeline, overlay và CLI đếm đã được đưa về stub trong commit bàn giao. | 68 pass trên snapshot. |
| `0ca09e3` | Prototype trước khi gỡ, tích hợp detector → tracker → counter → overlay, sự kiện CSV và CLI. | 125 pass trên snapshot, có test pipeline bằng video tổng hợp. |

Git history để tham khảo khi được giao triển khai

- [`a087e68`](https://github.com/duytruongdong1808-maker/conveyor-object-counter/commit/a087e68) có greedy centroid matching, ID, ngưỡng khoảng cách, missing frames và test.
- [`7de4c5c`](https://github.com/duytruongdong1808-maker/conveyor-object-counter/commit/7de4c5c) có đếm qua vạch có hướng, vạch dọc/ngang, hysteresis, dedupe và reset.
- [`c6bf24d`](https://github.com/duytruongdong1808-maker/conveyor-object-counter/commit/c6bf24d) có tích hợp detector, overlay, CLI, CSV và xuất video tùy chọn.
- [`7850649`](https://github.com/duytruongdong1808-maker/conveyor-object-counter/commit/7850649) có công cụ đánh nhãn, chấm đếm, so sánh detector, xuất hình và test evaluation. Phần này vẫn còn tại đầu nhánh bàn giao.
- [`cc5d300`](https://github.com/duytruongdong1808-maker/conveyor-object-counter/commit/cc5d300) mô tả việc chủ động trả scope tracking/counting về Member 2. Base đề xuất khi triển khai là nhánh Member 1 đã xác minh, ưu tiên đọc và đối chiếu từng phần của prototype trước khi dùng lại.

## Contract tích hợp và dữ liệu

- `ParcelDetector.process(frame)` trả `(detections, mask)`. `detections` là `list[Detection]` với `bbox=(x,y,w,h)`, `centroid=(x,y)` và `area`. Bbox và centroid theo tọa độ toàn frame. Mask có kích thước ROI. Nhánh Member 1 có test cho ROI lệch gốc.
- Hai clip `1920×1080` chạy trái → phải. Nhãn dùng vạch dọc `x=960` trong tọa độ toàn frame. `config/clip1.yaml` và `config/clip2.yaml` tại `cc5d300` còn `line_y: 360`, `direction: down` sau revert. Prototype dùng `line_position: 960`, `direction: right` cho hai clip.
- Hai CSV `data/labels/clip1.csv` và `data/labels/clip2.csv` có sáu lượt mỗi clip, schema `time_s,note`. `scripts/evaluate_counts.py` nhận CSV sự kiện `frame,time_s,track_id`, ghép một-một theo thời gian và tính TP/FP/FN, precision, recall, F1, sai số đếm. Dung sai từng dùng là 0,5 giây.
- Chưa thấy `data/raw_videos/clip1.mp4`, `data/raw_videos/clip2.mp4` hoặc kết quả video trong checkout lúc audit. Clip gốc được Git bỏ qua. Chưa tái chạy benchmark clip thật hoặc đo webcam trong audit.
- Số lịch sử ở [`0ca09e3`](https://github.com/duytruongdong1808-maker/conveyor-object-counter/commit/0ca09e3) là clip1 `4/6`, clip2 `6/6`, tổng 10 TP, 0 FP và 2 FN. Hai lượt hụt clip1 ở khoảng 0,6 s và 4,4 s, trong warm-up 150 frame. Clip2 warm-up 45 frame. Dùng số lịch sử để đối chiếu, rồi chạy lại pipeline sẽ bàn giao trước khi ghi Test Log.

## 15 task của Member 2

Sheet tại thời điểm audit ghi `W1-04` In Review (85%) và 14 mục còn lại Not Started (0%). Các bản cũ dưới đây cho biết phần nào có thể tham khảo hoặc kiểm thử lại.

| Task | Bằng chứng và việc cần làm |
| --- | --- |
| W1-04 | Contract đã có ở model và detector. Xác nhận cách lấy `detections` từ tuple và tọa độ toàn frame khi nối tracker. |
| W1-05 | Prototype có mock detections và test harness chạy độc lập với detector. |
| W2-03 | Prototype ghép greedy theo khoảng cách centroid và giữ ID trên chuỗi tổng hợp. |
| W2-04 | Prototype có ngưỡng khoảng cách. Kiểm thử `940 → 975 → 945` cho thấy tracker vẫn ghép chuyển động ngược vào cùng ID. Kiểm tra hướng hiện ở counter. Chốt hành vi ghép khi đảo chiều theo yêu cầu task. |
| W2-05 | Prototype có unit test track mới, duy trì ID, track mất và loại track quá hạn. |
| W3-04 | Prototype giữ track qua số frame mất detection cho phép. Kiểm lại trường hợp mất rồi thấy lại, đặc biệt quanh vạch. |
| W3-05 | Prototype hỗ trợ đếm qua vạch theo hướng, có hysteresis và test ngược chiều. Tích hợp vạch dọc tại `x=960` cho baseline. |
| W4-03 | Prototype đếm tối đa một lần mỗi ID trước reset. Xác định phạm vi reset của tổng, ID và CSV trong phiên live. |
| W4-04 | Prototype vẽ bbox, ID, ROI, vạch, tổng và FPS. Kiểm thử overlay ở pipeline sẽ bàn giao. |
| W4-05 | Prototype xuất `frame,time_s,track_id`. Giữ schema tương thích với công cụ đã có. |
| W5-04 | Công cụ chấm và labels vẫn có trên nhánh bàn giao. Cần chạy pipeline sẽ giao với clip gốc để lấy CSV và chấm lại. |
| W5-05 | Prototype có tính FPS và test reverse tổng hợp. Test Log T-04 tốc độ cao, T-06 dừng/chạy lại và T-07 đảo chiều đều ở Planned. |
| W6-03 | `docs/algorithms.md` có dàn ý tracking/counting. Còn flowchart, phương pháp và kết quả của bản bàn giao. |
| W6-04 | Prototype có CLI và tùy chọn xuất video. Cần xác nhận one-command run và quay demo. |
| W6-05 | Chưa thấy slide cuối và bằng chứng final QA hoặc rehearsal trong phạm vi audit. |

## Điểm lệch phía Member 1 và tracker

- `W1-01`, `W2-01` đến `W3-03` có code camera, grayscale/Gaussian, trừ nền median/MOG2, lọc vạch tối, morphology, 8-connected components và bbox/centroid trên nhánh Member 1. `W6-01` và `W6-02` có tài liệu detection và script tái tạo hình. Hình kết quả thuộc `results/`, cần clip để tạo lại. Detector có preview độc lập.
- `W1-02` có ROI theo clip và hướng đếm được ghi trong tài liệu. Áp đúng cấu hình ROI từng clip vì camera đã xê dịch giữa hai lần quay. `W1-03` ghi Done theo quyết định nhóm dùng hai clip thay cho ba. Cả hai dùng cùng một carton.
- `W4-01` integration ở Blocked, phù hợp với đầu nhánh bàn giao. `W4-02` ghi Done và có kết quả tuning ngưỡng/vạch tối, còn trường hợp hai kiện sát nhau chưa thử. `W5-02` Blocked do thiếu clip thay đổi ánh sáng/kích cỡ. Với `W5-03`, bảng định lượng so sánh median và MOG2 dùng clip2, còn clip1 có nhận xét định tính.
- `W5-01` ghi In Progress. Ground truth hiện có là sự kiện qua vạch. Nếu tiêu chí là precision/recall detection theo frame thì cần nhãn bbox thích hợp. T-01 trong Test Log vẫn Planned.
- Tracker dẫn các SHA camera/detection/labels `2e6458f`, `fdddce5`, `2064336`, không resolve trong Git local lúc audit. Các commit tương ứng tìm được là `8be3fa4`, `6219b17`, `0ca09e3`. Tracker cũng dẫn `a4b522c`, `24d9f1c` cho foreground, không resolve trong Git local lúc audit. Tìm bằng lịch sử và nội dung commit.

## Tiếp tục công việc

1. Chạy kiểm tra read-only để xác nhận repo, branch, trạng thái Git, dữ liệu và các SHA. Đọc `AGENTS.md` và skill `karpathy-guidelines`.
2. Khi triển khai được giao, bắt đầu với contract và chuỗi detections giả, sau đó tracker và line counter. Dùng test New/Persistent/Lost, ghép vượt ngưỡng, kiểm tra hướng, reverse crossing, dedupe và reset để xác nhận hành vi.
3. Nối detector, overlay và CSV. Kiểm thử pipeline bằng video tổng hợp trước, rồi kiểm tra hai clip gốc ở đúng config, vạch và hướng khi có dữ liệu. Một lượt chạy cần ghi rõ nguồn video, cấu hình, commit và bộ metric lấy được.
