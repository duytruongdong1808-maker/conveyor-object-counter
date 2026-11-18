# Slide outline and speaker script

This outline is the rehearsal script for the project presentation. It is not a rendered slide deck. The local presentation authoring runtime was unavailable in this run, so the editable PPTX remains pending.

## 1. Đếm kiện carton qua băng tải

**On slide:** Computer Vision project; Python, OpenCV and NumPy; GG Last Year.

**Speaker:** “Project này dùng xử lý ảnh cổ điển để phát hiện kiện carton, duy trì ID qua các frame và đếm khi kiện đi qua một vạch ảo. Phần trình bày tập trung vào pipeline, cách ghép track, quy tắc đếm và bằng chứng hiện có.”

## 2. Bài toán và phạm vi

**On slide:** Input is a fixed camera or recorded video; output is one count per tracked crossing; YOLO, ROS 2 and AGV control are outside this MVP.

**Speaker:** “Camera hoặc video tạo chuỗi frame. Member 1 phụ trách phát hiện; Member 2 nối detections qua thời gian, lọc hướng và ghi sự kiện. Chúng ta chưa kết luận về tình huống nhiều loại carton hoặc che khuất nặng.”

## 3. Kiến trúc pipeline

**On slide:** Source → preprocessing → foreground/mask → components → detections → tracker → line counter → overlay, CSV and optional video.

**Speaker:** “Detector trả detections theo tọa độ toàn frame nhưng mask theo ROI. Tracker và vạch dùng tọa độ toàn frame. Pipeline không resize frame nên ROI, line và overlay giữ cùng hệ tọa độ.”

## 4. Phát hiện carton

**On slide:** Grayscale and optional blur; median background difference or MOG2; threshold and morphology; connected components with area filtering.

**Speaker:** “Detector dùng background subtraction và connected components. ROI, warm-up và ngưỡng diện tích nằm trong YAML theo clip. Ở clip1, mask trống tại hai nhãn sớm trong warm-up 150 frame; giảm warm-up thử nghiệm lại tạo false positive, nên cần quyết định tuning dựa trên bằng chứng.”

## 5. Tracking và vòng đời ID

**On slide:** Greedy one-to-one centroid matching; Euclidean distance gate; deterministic tie order; bounded missing-frame lifetime.

**Speaker:** “Mỗi update sắp các cặp theo khoảng cách rồi nhận cặp gần nhất chưa dùng. Tracker giữ ID qua một khoảng mất detection giới hạn, không dự đoán chuyển động. Nếu track hết hạn, vật thể có thể nhận ID mới và có nguy cơ đếm lại.”

## 6. Đếm có hướng

**On slide:** `line_position`, `direction`, `hysteresis_px`; x for left/right, y for up/down; require an observed starting side; count once per ID per run.

**Speaker:** “Hysteresis tạo vùng chết quanh vạch để giảm rung. Một track phải được quan sát ở phía bắt đầu rồi mới được tính khi vượt sang phía đích. Track đang missing và track lần đầu xuất hiện ở phía sau không tạo event.”

## 7. CSV và demo tổng hợp

**On slide:** Event schema `frame,time_s,track_id`; zero-based source frame and source-FPS time; synthetic input 160×120 at 20 FPS, 45 frames, two crossings.

**Speaker:** “Demo tạo hai hình chữ nhật tổng hợp và chạy chúng qua cùng CLI pipeline. Lần chạy hiện tại ghi hai event ở frame 29. Đây xác nhận wiring, CSV và video output; không phải kết quả trên footage thật.”

## 8. Kiểm thử và giới hạn bằng chứng

**On slide:** 129 local tests pass on Python 3.14.3; clip1 4/6, clip2 6/6 across three runs; Python 3.11 and Brio 105 unverified.

**Speaker:** “Unit tests và video tổng hợp đang pass. Ba lần chạy mỗi clip cho cùng bộ sự kiện: clip1 hụt hai nhãn sớm, clip2 đạt sáu trên sáu. Python 3.11 và webcam Brio 105 chưa được kiểm tra.”

## 9. Tiêu chí nghiệm thu footage

**On slide:** Target 6 TP, 0 FP, 0 FN per clip; measured clip1 4/6 and clip2 6/6; headless median 9.23 and 10.13 FPS vs ~29.9 FPS source.

**Speaker:** “Đã chạy đủ ba lần headless trên mỗi clip, giữ checksum, config, SHA, event CSV và metrics. Clip1 đạt bốn TP, không FP, hai FN; clip2 đạt sáu TP. Tốc độ đều dưới FPS nguồn, nên acceptance chưa đạt.”

## 10. Bước tiếp theo

**On slide:** Decide whether to accept or tune clip1 misses; profile speed; verify Brio 105; finish editable slides, PR and review.

**Speaker:** “Hai clip đã có kết quả nhưng chưa đạt mục tiêu clip1 và tốc độ. Bước tiếp theo là quyết định có mở rộng tuning hay chấp nhận giới hạn, đo/khắc phục tốc độ, kiểm tra Brio 105, xuất deck editable và hoàn tất review.”
