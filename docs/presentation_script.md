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

**Speaker:** “Hai nhãn clip1 tại 0.601 s và 4.444 s trước đây rơi vào warm-up 150 frame, khi detector chưa phát hiện. Config hiện tại học nền từ frame đầu rồi bắt đầu xử lý nhân quả ở frame kế tiếp, đồng thời tắt reset nền theo tỷ lệ mask. Cả hai nhãn sớm giờ đều được ghép đúng trong dung sai 0.5 s.”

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

**On slide:** 133 tests pass on Python 3.14.3; three runs per clip return 6/6, 0 FP, 0 FN; Python 3.11 and Brio 105 remain unverified.

**Speaker:** “Full suite có 133 test pass. Ba lượt headless cho mỗi clip đều khớp đủ sáu nhãn. Chúng tôi chưa xác minh trên Python 3.11 hoặc webcam Brio 105.”

## 9. Tiêu chí nghiệm thu footage

**On slide:** Target and result are 6 TP, 0 FP, 0 FN per clip; headless medians 42.43 and 35.51 FPS vs ~29.93/29.94 FPS source.

**Speaker:** “Mỗi clip đạt sáu TP, không FP và không FN trong cả ba lượt. Median headless vượt FPS nguồn. Render MP4 chậm hơn vì overlay và encode, nên số đó được trình bày riêng.”

## 10. Bước tiếp theo

**On slide:** Review the measured code and artifacts; rehearse on Brio 105; complete editable slides and PR when the required runtimes and Git credentials are available.

**Speaker:** “Clip1 khởi động sớm nay đã đạt đủ nhãn và hai clip chạy headless vượt FPS nguồn. Bản demo webcam vẫn cần chạy thử trên Brio 105. Slide editable và PR đang chờ runtime tạo artifact và xác thực Git.”
