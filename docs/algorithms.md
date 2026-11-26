# Algorithms and run protocol

## Detection

Each frame is cropped to its configured ROI without resizing. The detector converts the crop to grayscale, optionally blurs it, estimates foreground with the configured median-background or MOG2 model, suppresses configured dark pixels, applies morphology, and extracts connected components within the area limits. It returns `(detections, mask)`: detections have full-frame coordinates; the mask remains ROI-sized. See the [detection guide](detection_guide.md) for detector parameters and component behavior.

> **Integration note (26 November 2026):** The detailed Member 1 detection theory and measurements below are preserved from the earlier detection baseline. Historical settings (clip1 warm-up 150 frames, relearn fraction 0.5) and pre-integration statements are not the current implementation. The integrated configuration uses clip1 warm-up 1 frame and `relearn_fraction: null`, clip2 warm-up 45 frames, and `line_position: 960`, `direction: right` for both clips. Current counting results and limitations are given in the tracking/evaluation sections and the [20 November benchmark](../experiments/real-footage-results-2026-11-20.md). No new real-footage results are claimed here.

## Member 1: Detection — theory and historical baseline

### Phạm vi và luồng xử lý

Phần phát hiện dùng xử lý ảnh cổ điển, không dùng học sâu. Webcam USB cố định
nhìn từ trên xuống; băng tải chạy từ trái sang phải (+x). Luồng trong
`ParcelDetector.process(frame)` là: cắt ROI → ảnh xám → Gaussian → trừ nền →
loại pixel tối → opening → closing → thành phần liên thông → lọc diện tích.
Hàm trả `(detections, mask)`: mask sạch có kích thước ROI, còn `Detection`
chứa `bbox=(x, y, width, height)`, `centroid` và `area` theo pixel của ảnh đầu
vào. `reset()` xóa mô hình nền và bắt đầu lại giai đoạn học nền.

Các giá trị lịch sử trong phần này lấy từ `config/clip1.yaml` và `config/clip2.yaml`.
`config/default.yaml` chỉ là cấu hình khởi đầu: `foreground.threshold: 35`,
`foreground.init_frames: 30`, `segmentation.min_area: 600`,
`segmentation.max_area: 300000`; không phải bộ tham số đã hiệu chỉnh cho clip thật.

### Cắt ROI, độ phân giải và chuyển ảnh xám

**Cơ sở:** Slide Chương 1 (Image Representation and Formation): biểu diễn ảnh
như ma trận pixel, ROI, độ phân giải và các kênh màu. Mục đích là chỉ giữ vùng
băng tải, giảm dữ liệu và loại khung máy hoặc bàn tay ngoài vùng quan tâm.
Với gốc ROI đã chặn trong ảnh là `(x0, y0)`,
`I_ROI(u,v) = I_frame(u+x0,v+y0)`. `crop_roi` chặn ROI theo biên ảnh và lưu
đúng gốc đã chặn để khôi phục tọa độ sau này.

| Config key | clip1 | clip2 |
|---|---:|---:|
| `roi.x` | 0 | 0 |
| `roi.y` | 110 | 185 |
| `roi.width` | 1875 | 1890 |
| `roi.height` | 825 | 780 |
| `video.width` (chỉ yêu cầu cho webcam) | 1280 | 1280 |
| `video.height` (chỉ yêu cầu cho webcam) | 720 | 720 |

File video vẫn được đọc ở độ phân giải gốc `1920×1080`; `open_video_source`
chỉ áp dụng `video.width` và `video.height` cho webcam, không resize clip.
Camera xê dịch giữa hai lần quay nên hai ROI khác nhau, đều chọn theo biên
băng tải. Không dùng một ROI chung mà chưa kiểm tra lại ảnh.

`cv2.cvtColor(..., cv2.COLOR_BGR2GRAY)` chuyển BGR thành ảnh xám; ký hiệu
`Y = w_R R + w_G G + w_B B` với trọng số do phép chuyển OpenCV quy định,
không có config riêng. Trung vị mức xám đo được: sọc vàng khoảng 138, sọc
trắng khoảng 144, carton khoảng 108. Hai màu băng tải gần nhau trong ảnh xám
nên giảm kích hoạt bởi sọc đang chuyển động; đổi lại carton chỉ lệch nền
khoảng 30–36 mức xám, khiến ngưỡng trừ nền phải chọn cẩn thận.

### Làm trơn Gaussian

**Cơ sở:** Slide Chương 2 (Point Processing and Filtering), tích chập và lọc
thông thấp. Mục đích là giảm nhiễu pixel trước khi so sánh nền:
`I_t = G_sigma * Y_t`, trong đó `*` là tích chập với kernel Gaussian chuẩn hóa.
Hai clip dùng `preprocessing.gaussian_kernel: 5`, tương ứng kernel `5×5`;
`cv2.GaussianBlur` nhận sigma bằng `0` để OpenCV tự suy ra từ kích thước.
Kernel `0` hoặc `1` tắt làm trơn; kernel lớn hơn phải lẻ.

Lọc làm dịu dao động cục bộ có thể tạo foreground rời rạc, nhưng cũng làm mềm
biên carton. Chưa có phép đo riêng khi bật/tắt Gaussian trên hai clip;
không quy kết mức cải thiện định lượng cho bước này.

### Nền trung vị, trừ nền và ngưỡng hóa

**Cơ sở:** Slide Chương 2 (Point Processing and Filtering), phép toán theo
pixel và ngưỡng hóa. Việc chọn nền trung vị theo thời gian là lựa chọn triển
khai của nhóm, không khẳng định là một thuật toán nguyên bản trong slide.
`foreground.method: background_difference` (bí danh `median`) khởi tạo
`B_0(x,y) = median{I_t(x,y) | t thuộc N frame khởi tạo}`,
với `N = foreground.init_frames`. Mọi frame trong giai đoạn này trả mask rỗng.
Nền lưu dạng float; trước khi trừ, code làm tròn và chặn về miền uint8.

Sau khởi tạo, `D_t(x,y) = |I_t(x,y) - B_t(x,y)|` và
`M_t(x,y) = 255 nếu D_t(x,y) > T, ngược lại 0`, với
`foreground.threshold: 25` cho cả hai clip. Đây là so sánh lớn hơn nghiêm ngặt.
Kết quả quét ngưỡng ở bảng bên dưới cho thấy `T=25` có ít frame bị tách một
carton thành nhiều detection nhất trong các giá trị đã thử.

Clip1 dùng `foreground.init_frames: 150`; clip2 dùng `45`. Clip1 không có
đoạn băng trống đầu video: thử `30` frame làm nền học cả carton, để lại blob
ma khi carton rời đi. Lấy trung vị trên `150` frame (khoảng 5 s, khi carton
di chuyển) là cách khắc phục đã dùng, nhưng mất khoảng 2 lượt carton đầu.
Clip2 bắt đầu bằng khoảng 1.5 s băng trống nên dùng `45` frame. Trung vị chỉ
có thể đại diện nền tốt khi từng vị trí được lộ nền đủ lâu trong cửa sổ học.

### Cập nhật nền và học lại

**Cơ sở:** Slide Chương 5 (Image Blending and Compositing), công thức alpha
blending. Nhóm áp dụng công thức hòa trộn đó theo thời gian:
`B_(t+1) = (1-a)B_t + aI_t` tại pixel có `M_t=0`; tại foreground,
`B_(t+1)=B_t`. Hai clip dùng `foreground.learning_rate: 0.01` qua
`cv2.accumulateWeighted`. Mục đích là cho nền thích nghi từ từ mà không cập
nhật trực tiếp các pixel đang được coi là carton. Đây là phép vận dụng công
thức Chương 5, không phải một kết quả thử nghiệm thay đổi chiếu sáng.

`foreground.relearn_fraction: 0.5` là cơ chế kỹ thuật bổ sung: nếu
`countNonZero(M_t) / M_t.size > 0.5`, code xóa nền, trả mask rỗng và học lại.
Tỉ lệ này tính trên mask trừ nền thô trong ROI, trước lọc pixel tối và morphology.
Mục đích là tránh kẹt toàn ảnh ở foreground sau thay đổi sáng lớn; vật chiếm
quá nhiều ROI cũng có thể kích hoạt học lại. Chưa thử biến thiên ánh sáng
trên dữ liệu thật, nên chưa có số đo hiệu quả cho cơ chế này.

### Loại pixel tối trên băng tải

**Cơ sở:** Slide Chương 1 (biểu diễn màu) kết hợp Slide Chương 2 (ngưỡng hóa).
Trên ROI BGR gốc, độ sáng tương đương kênh HSV V là
`V(x,y) = max(R(x,y), G(x,y), B(x,y))`.
`M_dark = M_t` nếu `V >= min_value`, ngược lại bằng `0`.
Code lấy max trực tiếp trên các kênh, không cần chuyển toàn ảnh sang HSV.
Hai clip dùng `segmentation.min_value: 70`; giá trị `0` tắt bộ lọc.

Vạch đen di chuyển trên băng từng bị nhận nhầm thành vật cao, mảnh. V của
vạch khoảng 20–45, còn carton khoảng 110–130; ngưỡng 70 loại vạch đen trong
khi carton vẫn thành một blob. Đây là ngưỡng theo dữ liệu hiện có: carton
tối hơn hoặc bóng đổ mới có thể bị loại một phần, cần hiệu chỉnh lại.

### Opening rồi closing

**Cơ sở:** Slide Chương 6–7 (Morphological Image Processing), erosion,
dilation, opening và closing. Với tập pixel foreground `A` và phần tử cấu
trúc `K`, opening là `A ∘ K = (A ⊖ K) ⊕ K`; closing là
`A • K = (A ⊕ K) ⊖ K`. Đầu ra là `A_clean = (A ∘ K) • K`.
Opening loại hạt nhiễu hoặc nhánh nhỏ; closing nối khe hẹp và lấp lỗ nhỏ
theo kích thước kernel, không phải thuật toán lấp mọi lỗ bên trong vật.

Hai clip dùng `segmentation.morphology_kernel: 5`, phần tử cấu trúc chữ nhật
`5×5` (`cv2.MORPH_RECT`). `0` hoặc `1` bỏ qua morphology. Mục đích trên clip
là làm sạch mask carton trước khi gán nhãn, tránh mảnh nhỏ và khe hở trở
thành nhiều vùng. Chưa có số đo tách riêng đóng góp của opening/closing;
kernel quá lớn có thể nối các vật ở gần nhau.

### Thành phần liên thông, diện tích, bbox và centroid

**Cơ sở:** Slide Chương 6–7 (Morphological Image Processing), trích thành
phần liên thông. Code dùng `cv2.connectedComponentsWithStats` với liên thông
8 cố định (kể cả chạm chéo), bỏ nhãn nền. Với vùng `C`,
`A = |C|`, `cx = sum_(x,y thuộc C) x / A`,
`cy = sum_(x,y thuộc C) y / A`. Bbox bao các pixel của vùng:
`(xmin, ymin, xmax-xmin+1, ymax-ymin+1)`. Diện tích là số pixel foreground,
không phải diện tích hình chữ nhật bbox.

Giữ vùng nếu `min_area <= A <= max_area`; hai clip dùng
`segmentation.min_area: 34000`, `segmentation.max_area: 900000` ở độ phân
giải gốc `1920×1080`, trong khi carton đo được khoảng 200000 pixel.
Lọc diện tích loại vùng quá nhỏ và vùng lớn bất thường; không phân loại
được carton với mọi vật khác có cùng kích thước. Chưa có số đo riêng cho
đóng góp của bộ lọc này. Khi đổi độ phân giải phải hiệu chỉnh lại giới hạn.

Đổi về tọa độ toàn frame bằng `x_full=x_ROI+x0`, `y_full=y_ROI+y0`, áp dụng
cho cả bbox và centroid; chiều rộng, chiều cao, diện tích giữ nguyên. Các
detection được sắp theo y của bbox rồi x. Đây chỉ là thứ tự xuất, không phải
hướng chuyển động; bước tracking/counting nhận kết quả ở phần Member 2.

### Phương án thay thế: MOG2

MOG2 là mô hình hỗn hợp Gaussian thích nghi của **OpenCV, không thuộc các
slide môn học**. Có thể chọn `foreground.method: mog2` hoặc truyền
`--method mog2`. Biểu diễn khái quát tại mỗi pixel là
`p(I_t) = sum_k w_(k,t) N(I_t; mu_(k,t), Sigma_(k,t))`;
OpenCV quyết định pixel thuộc nền hay foreground theo mô hình này.

Các khóa cấu hình hiện có: `foreground.mog2.history: 500`,
`foreground.mog2.var_threshold: 16.0`, `foreground.mog2.detect_shadows: true`,
`foreground.learning_rate: 0.01` và `foreground.init_frames: 150` (clip1),
`45` (clip2). Trong MOG2, `threshold: 25` của phép trừ nền không được dùng;
`var_threshold` là tham số riêng, không cùng ý nghĩa với T.
Code vẫn học trong warm-up nhưng chưa xuất detection; sau đó chỉ giữ nhãn
`255`, loại nhãn bóng `127`. Lọc tối, morphology và lọc diện tích giữ cùng
luồng như phương pháp median.

Lần thử đầu với thiết lập mặc định trên clip1 cho mask carton bị vỡ và bị
hấp thụ một phần vào nền. Trên clip2, `scripts/compare_detectors.py` với
`config/clip2.yaml` cho kết quả (913 frame, ở độ phân giải gốc):

| Phương pháp | Frame 0 detection | Frame 1 detection | Frame >= 2 detection |
|---|---:|---:|---:|
| Nền trung vị, T=25 | 353 | 557 | 3 |
| MOG2, `detect_shadows: true` | 913 | 0 | 0 |

Nguyên nhân MOG2 không ra detection: carton tối hơn băng tải nhưng cùng sắc
độ, nên MOG2 gán nhãn bóng `127` cho carton và code loại bỏ nhãn này. Đo thêm
ở nửa độ phân giải trên clip2 khi tắt `detect_shadows`: với
`learning_rate: 0.01` có 341 frame 1 detection và 6 frame >= 2; với
`learning_rate: 0.001` có 494 frame 1 detection nhưng 65 frame >= 2. Nền
trung vị vẫn cho nhiều frame một carton/một detection nhất và ít frame bị
tách nhất, nên được giữ làm phương pháp mặc định. Đây là thống kê số
detection mỗi frame, chưa phải precision/recall so với nhãn thật.

### Kết quả và hạn chế

Các số đo dưới đây được thực hiện trên hai clip thật bằng detector và các
script trong repository.

| Hạng mục | clip1 | clip2 / nhận xét |
|---|---|---|
| Định dạng và thời lượng | 1920×1080, khoảng 30 FPS, 24.6 s | 1920×1080, khoảng 30 FPS, 30.5 s |
| Lượt carton | Khoảng 6 lượt | Khoảng 6 lượt; cùng một carton được đưa lại bằng tay |
| ROI `(x,y,width,height)` | `(0,110,1875,825)` | `(0,185,1890,780)`; camera xê dịch |
| Trung vị mức xám | Vàng ≈138, trắng ≈144, carton ≈108 | Chênh carton–băng chỉ khoảng 30–36 |
| V của vạch đen / carton | Khoảng 20–45 / 110–130 | `min_value: 70` loại vạch, giữ carton thành một blob |
| Nền và warm-up | `30` frame gây blob ma; dùng `150` frame | Dùng `45` frame vì bắt đầu bằng băng trống |
| Chi phí warm-up clip1 | Khoảng 5 s, mất khoảng 2 lượt đầu | Không phải toàn bộ lượt carton đều được phát hiện |
| Diện tích ở độ phân giải gốc | Carton ≈200000 px; giữ 34000–900000 px | Cùng giới hạn cho hai clip |
| MOG2 | Mask vỡ, carton bị hấp thụ một phần | `detect_shadows: true` cho 0 detection; xem bảng so sánh ở mục MOG2 |

Quét ngưỡng tại **nửa độ phân giải**: số frame có `>= 2` detection, tức dấu
hiệu một carton bị tách đôi trong dữ liệu này. Mẫu số là tổng frame của mỗi
clip trong phép đo; đây không phải precision/recall hay độ chính xác đếm lượt.

| `foreground.threshold` T | clip1: frame có >= 2 detection / tổng frame | clip2: frame có >= 2 detection / tổng frame |
|---:|---:|---:|
| 35 | 22/736 | 99/913 |
| 25 (đã chọn) | 2/736 | 4/913 |
| 20 | 13/736 | 11/913 |
| 15 | 22/736 | 99/913 |

#### Đánh giá đếm so với nhãn thật

Nhãn thật đã có (`data/labels/clip1.csv`, `data/labels/clip2.csv`, 6 lượt mỗi
clip): ghi tay bằng `scripts/label_crossings.py`, dừng video, tiến từng frame và
đánh dấu frame tâm carton qua vạch dọc `x = 960`. Precision/recall của số đếm
đã được tính ở báo cáo benchmark ngày 20/11 (xem phần Evaluation bên dưới); các phép đo detection ở trên vẫn là kết quả lịch sử.

Không suy rộng bảng quét ở nửa độ phân giải thành kết quả đo ở độ phân giải
gốc. Giới hạn hiện tại gồm: carton và băng gần độ chói; mất lượt trong
warm-up; camera thay vị trí nên phải chỉnh ROI; chỉ thử một loại carton;
chưa thử thay đổi ánh sáng. Nhiều carton chạm nhau có thể thành một vùng;
chưa có số đo cho trường hợp đó.

Slide Chương 3 (derivatives/gradients) có thể làm cơ sở nghiên cứu tách các
thùng chạm nhau, nhưng hiện chưa dùng. Slide Chương 4 (warping, affine)
có thể dùng để xoay ảnh cho chuyển động từ trên xuống, nhưng pipeline hiện
không xoay: băng vẫn chạy trái sang phải. Slide Chương 8 (feature detectors)
không cần cho phương pháp phát hiện vùng hiện tại. Đây là hướng tùy chọn,
không phải chức năng đã triển khai hay kết quả đã kiểm chứng.

### Hình minh họa và tái lập

Xem [hướng dẫn phát hiện](detection_guide.md) để chạy preview và chỉnh tham số.
Chạy từ gốc repository để tạo hình:

```powershell
python scripts/export_figures.py --source data/raw_videos/clip2.mp4 --config config/clip2.yaml --times 4.4 13.0 --out results/figures
```

`results/` không được commit, nên cần chạy lệnh trên trước khi mở các liên kết sau.

| Bước | clip2 tại 4.4 s | clip2 tại 13.0 s |
|---|---|---|
| Ảnh đầu vào | [input](../results/figures/clip2_4.4s_1_input.png) | [input](../results/figures/clip2_13.0s_1_input.png) |
| Ảnh xám | [gray](../results/figures/clip2_4.4s_2_gray.png) | [gray](../results/figures/clip2_13.0s_2_gray.png) |
| Foreground thô | [foreground_raw](../results/figures/clip2_4.4s_3_foreground_raw.png) | [foreground_raw](../results/figures/clip2_13.0s_3_foreground_raw.png) |
| Mask sạch | [mask_clean](../results/figures/clip2_4.4s_4_mask_clean.png) | [mask_clean](../results/figures/clip2_13.0s_4_mask_clean.png) |
| Detection | [detections](../results/figures/clip2_4.4s_5_detections.png) | [detections](../results/figures/clip2_13.0s_5_detections.png) |

## Tracking

For every update, the tracker computes Euclidean distances between centroids of existing tracks and new detections. It sorts all candidate pairs by `(distance, track_id, detection_index)` and greedily accepts the nearest unclaimed pair while distance is at most `max_match_distance`. This is one-to-one matching with deterministic tie handling; it does not predict motion.

An unmatched track increments `missing_frames` and stays active through `max_missing_frames`; it is then removed. A reacquired detection can retain an ID only if it is still active and lies within the distance gate of the last stored centroid. IDs increase monotonically for one run. A new process resets IDs and tracker state.

## Directional line counting

The configured direction chooses axis `x` for `left/right` or `y` for `up/down`. Let line coordinate be `L` and hysteresis be `h`:

- Increasing directions (`right`, `down`) establish the starting side below `L-h` and cross at a later observation above `L+h`.
- Decreasing directions (`left`, `up`) establish the starting side above `L+h` and cross at a later observation below `L-h`.
- Positions inside the band, exactly on either boundary, or in a track with `missing_frames > 0` do not establish or trigger a crossing.
- A track first seen after the line has no remembered starting side and is not counted. Each track ID is counted at most once per process run.

The counter filters direction while the tracker may preserve an ID across reversal. Because matching uses centroids and no appearance model, an object lost beyond the missing-frame limit may receive a new ID and could be counted again; the two clips of the same carton cannot establish general occlusion robustness.

## Event timing and evaluation

On crossing, the pipeline records the current zero-based source frame and `time_s = frame / source_fps`. Invalid source FPS falls back to 30. Processing wall time is used only for the reported mean processing FPS, not event timestamps. CSV output uses `frame,time_s,track_id` and is replaced for each run.

`scripts/evaluate_counts.py` compares predicted and labelled crossing times using one-to-one matches within the inclusive configured tolerance (default 0.5 seconds). It reports TP, FP, FN, precision, recall, F1, predicted/true totals, and signed count error. Event labels support counting evaluation only; frame-level detection metrics require bounding-box annotations.

## Validation and limits

Unit and synthetic-video tests cover empty/new/persistent/lost tracks, one-to-one assignment, tie ordering, distance gating, reacquisition/expiry, direction, reverse movement, hysteresis, deduplication, sessions, CSV schema, overlay, and end-to-end file handling. At code SHA 0ff67b3, three real headless runs per clip each measured 6 TP/0 FP/0 FN; median rates were 42.43 FPS and 35.51 FPS against sources near 29.93/29.94 FPS. Event IDs identify track instances. A track that expires or fails the distance gate may be recreated with a higher ID, and the same physical carton can generate another event if that new track crosses in the counted direction during the same session. See the current run report and historical baseline. The approved per-clip target remains 6 TP, 0 FP, 0 FN. Brio 105 hardware verification remains pending.

## References

- Gonzalez & Woods, *Digital Image Processing*, 2nd ed.: background subtraction, thresholding, morphology, and motion segmentation.
- Szeliski, *Computer Vision: Algorithms and Applications*, 2nd ed.: §3.3.3 binary image processing, §7.1.5 feature tracking, §7.2.2 contour detection, §9.4.4 video object tracking.

Centroid matching and the line-crossing state rules are implementation choices for this project; they are not claimed as algorithms directly specified by those references.

## Reading references

- Slide Chương 1: *Image Representation and Formation* (`Chap01-Introduction.pdf`, thư mục tài liệu môn học): ROI, màu, ảnh xám, độ phân giải.
- Slide Chương 2: *Point Processing and Filtering* (`Chap02-Point Processing and Filtering.pdf`, thư mục tài liệu môn học): phép toán theo pixel, ngưỡng hóa, tích chập và Gaussian thông thấp.
- Slide Chương 5: *Image Blending and Compositing* (`Chap05-Image Blending and Compositing.pdf`, thư mục tài liệu môn học): công thức alpha blending được vận dụng để cập nhật nền.
- Slide Chương 6–7: *Morphological Image Processing* (`Chap06_07-Morphological Image Processing.pdf`, thư mục tài liệu môn học): erosion, dilation, opening, closing và thành phần liên thông.
- Slide Chương 3, 4, 8: *Derivative*, *Warping and Morphing*, *Features Detector*: chỉ nêu hướng tùy chọn, chưa dùng trong phát hiện hiện tại.
- Mã triển khai đối chiếu: `src/conveyor_counter/{detector,preprocessing,foreground_detection,segmentation,camera}.py`, `scripts/detect_preview.py` và `config/{default,clip1,clip2}.yaml`. MOG2 là phương án OpenCV, không gán cho chương slide.
- Gonzalez & Woods, *Digital Image Processing*, 2nd ed.: image subtraction, morphology, thresholding and motion segmentation.
- Szeliski, *Computer Vision: Algorithms and Applications*, 2nd ed.: §3.3.3, §7.1.5, §7.2.2, §9.4.4.

The line-crossing rules and centroid matching choices are engineering design decisions, not direct textbook algorithms. Add confirmed page/equation citations when writing the final report.
