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

**Speaker:** “Detector dùng background subtraction và connected components. ROI, warm-up và ngưỡng diện tích nằm trong YAML theo clip. Khi có video gốc, cần xem lại mask và bounding box để xác nhận cấu hình, không chỉ dựa vào count cuối.”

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

**On slide:** 129 local tests pass on Python 3.14.3; Python 3.11 unavailable; original clips absent; Brio 105 unverified.

**Speaker:** “Unit tests và video tổng hợp đang pass. Môi trường này không có Python 3.11, hai clip gốc hoặc webcam Brio 105 nên các phần đó chưa được nghiệm thu.”

## 9. Tiêu chí nghiệm thu footage

**On slide:** 6 TP, 0 FP, 0 FN per clip; one-to-one event match within 0.5 s; three headless runs for FPS and metrics.

**Speaker:** “Khi có clip, xác nhận ROI và vạch trên video native-size, chạy từng clip ba lần và lưu checksum, config, SHA, event CSV cùng metrics. Nếu hụt mục tiêu, báo đúng kết quả và điều tra sự kiện sai; không cắt warm-up để tăng điểm.”

## 10. Bước tiếp theo

**On slide:** Supply clip1/clip2 and rubric; verify Brio 105 on demo machine; run acceptance protocol; complete independent review and rehearsal.

**Speaker:** “Để kết thúc nghiệm thu cần hai clip gốc, rubric nếu có, kiểm tra trên camera mục tiêu và review độc lập ở SHA cuối. Đến lúc đó, kết quả synthetic chỉ là kiểm tra phần mềm.”
