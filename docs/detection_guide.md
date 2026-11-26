# Hướng dẫn thiết lập và tái lập phát hiện carton

## Chuẩn bị dữ liệu và môi trường

Chạy các lệnh từ gốc repository trong môi trường Python của dự án đã có
NumPy, OpenCV và PyYAML; preview cần màn hình để mở cửa sổ OpenCV. Đặt clip
thật ở `data/raw_videos/clip1.mp4` và `data/raw_videos/clip2.mp4`. Các video
không đi kèm Git (bị `.gitignore` bỏ qua), nên mỗi thành viên tự chép clip
vào đúng đường dẫn trên trước khi chạy.

Trong PowerShell, chọn interpreter của môi trường dự án rồi đặt:

```powershell
$env:PYTHONPATH = "src"
python scripts/detect_preview.py --help
```

Nếu đã cài package bằng `pip install -e ".[dev]"` thì không cần đặt `PYTHONPATH`.

## Bố trí camera và chọn ROI

Thiết lập đã dùng là webcam USB cố định nhìn từ trên xuống băng tải sọc
vàng/trắng, carton đi từ trái sang phải (+x). Hai clip có kích thước
`1920×1080`, khoảng `30 FPS`; clip1 dài `24.6 s`, clip2 dài `30.5 s`.
Mỗi clip khoảng `6` lượt, dùng cùng một carton được đưa lại bằng tay.
Không có số đo độ cao hay góc nghiêng camera, vì vậy không suy ra kích
thước lắp đặt vật lý từ các thông số pixel.

Với clip mới, chọn ROI theo **biên băng tải** trên frame thực tế: lấy góc
trái trên làm `roi.x`, `roi.y`, đo chiều rộng và chiều cao thành
`roi.width`, `roi.height`. Bao được đường đi của carton nhưng tránh khung
máy và vùng ngoài băng. Xem cả đoạn carton vào/ra để kiểm tra vùng cắt.
`crop_roi` chặn tọa độ vượt biên về phần nằm trong ảnh; không dựa vào việc
chặn tự động để thay cho chọn ROI đúng. Cơ sở: Slide Chương 1 (ROI, tọa độ
pixel và độ phân giải).

| Clip | `roi.x` | `roi.y` | `roi.width` | `roi.height` |
|---|---:|---:|---:|---:|
| clip1 | 0 | 110 | 1875 | 825 |
| clip2 | 0 | 185 | 1890 | 780 |

Camera đã xê dịch giữa hai clip, nên phải dùng đúng cấu hình từng clip.
`video.width: 1280`, `video.height: 720` trong YAML chỉ là yêu cầu khi mở
webcam; file video vẫn giữ độ phân giải gốc, không bị resize bởi các khóa
này. Nếu thử webcam, chọn lại ROI theo kích thước frame camera thực sự trả
về. Nguồn webcam mặc định của script là `0`; `--source` chọn nguồn cho
preview, không lấy đường dẫn từ `video.source` trong YAML.

## Chạy preview

```powershell
python scripts/detect_preview.py --source data/raw_videos/clip1.mp4 --config config/clip1.yaml
python scripts/detect_preview.py --source data/raw_videos/clip2.mp4 --config config/clip2.yaml
```

Cửa sổ ghép hai phần: ảnh gốc có khung ROI, bbox và centroid ở bên trái;
mask foreground sạch ở bên phải. Mask bên phải được phóng vừa khung để
hiển thị; phép phóng này không thay đổi độ phân giải dùng để phát hiện.
Chỉ số FPS là tốc độ vòng lặp preview, không phải kết quả benchmark đã đo.

| Phím | Tác dụng thực tế |
|---|---|
| `q` | Thoát preview và đóng tài nguyên video |
| `p` | Tạm dừng / tiếp tục; khi dừng không xử lý frame mới |
| `b` | `detector.reset()`, xóa nền và bắt đầu học lại từ các frame tiếp theo |

`b` không tua clip về đầu. Khi đang dừng, phải tiếp tục bằng `p` để có frame
mới cho việc học lại. Không bấm `b` giữa lúc carton đứng yên rồi kỳ vọng mô
hình học được băng trống.

Lưu video preview ghép ảnh và mask bằng `--save PATH` (thư mục cha được
script tạo nếu chưa có):

```powershell
python scripts/detect_preview.py --source data/raw_videos/clip1.mp4 --config config/clip1.yaml --save results/clip1_detection_preview.mp4
python scripts/detect_preview.py --source data/raw_videos/clip2.mp4 --config config/clip2.yaml --save results/clip2_detection_preview.mp4
```

Preview chỉ phát hiện vùng, không tạo track ID, tổng lượt hay CSV sự kiện.
`output.save_video` trong YAML không thay cho cờ `--save` của script này.

Thử phương pháp thay thế trên từng clip:

```powershell
python scripts/detect_preview.py --source data/raw_videos/clip1.mp4 --config config/clip1.yaml --method mog2
python scripts/detect_preview.py --source data/raw_videos/clip2.mp4 --config config/clip2.yaml --method mog2
```

`--method` ghi đè `foreground.method` trong YAML cho lần chạy đó; chấp nhận
`background_difference`, `median` (cùng phương pháp) và `mog2`. MOG2 là
thuật toán OpenCV, **không thuộc slide**. Các tham số dùng khi thử là
`foreground.mog2.history: 500`, `var_threshold: 16.0`,
`detect_shadows: true`, `foreground.learning_rate: 0.01`; warm-up vẫn theo
`init_frames` của clip. Code loại nhãn bóng `127`, chỉ giữ foreground `255`.
Thử MOG2 ban đầu trên clip1 cho mask vỡ và carton bị hấp thụ một phần;
phương pháp mặc định đã chọn vẫn là nền trung vị.

## Kiểm tra warm-up và tham số đã chọn

| Khóa | clip1 | clip2 | Ý nghĩa / cơ sở slide |
|---|---:|---:|---|
| `preprocessing.gaussian_kernel` | 5 | 5 | Gaussian `5×5`; Chương 2, tích chập / thông thấp |
| `foreground.threshold` | 25 | 25 | `abs(I-B) > T`; Chương 2, xử lý theo pixel |
| `foreground.init_frames` | 150 | 45 | Cửa sổ nền trung vị; lựa chọn kỹ thuật cho phép trừ nền Chương 2 |
| `foreground.learning_rate` | 0.01 | 0.01 | `B <- (1-a)B+aI` chỉ ở nền; Chương 5, alpha blending |
| `foreground.relearn_fraction` | 0.5 | 0.5 | Học lại nếu tỉ lệ foreground thô vượt ngưỡng; cơ chế bổ sung của code |
| `segmentation.min_value` | 70 | 70 | Giữ `V=max(R,G,B) >= 70`; Chương 1 và 2 |
| `segmentation.morphology_kernel` | 5 | 5 | Opening rồi closing, chữ nhật `5×5`; Chương 6–7 |
| `segmentation.min_area` | 34000 | 34000 | Giới hạn dưới diện tích liên thông; Chương 6–7 |
| `segmentation.max_area` | 900000 | 900000 | Giới hạn trên diện tích liên thông; Chương 6–7 |

Trong warm-up, mask rỗng và không có detection là hành vi dự kiến. Clip1
không có băng trống ở đầu: `30` frame từng học cả carton, gây blob ma.
Cấu hình `150` frame lấy trung vị trong khoảng `5 s` khi carton di chuyển,
nhưng mất khoảng `2` lượt đầu. Clip2 có khoảng `1.5 s` băng trống nên dùng
`45` frame. Nếu hơn `0.5` diện tích ROI là foreground thô, cơ chế học lại
cũng đưa detector về trạng thái warm-up. Chưa thử thay đổi chiếu sáng
để đánh giá cơ chế này ngoài thực tế.

## Tạo lại hình cho báo cáo

Dùng cùng môi trường ở trên:

```powershell
python scripts/export_figures.py --source data/raw_videos/clip2.mp4 --config config/clip2.yaml --times 4.4 13.0 --out results/figures
```

Đầu ra tại mỗi thời điểm:

| Bước | Thời điểm 4.4 s | Thời điểm 13.0 s |
|---|---|---|
| Ảnh đầu vào | `clip2_4.4s_1_input.png` | `clip2_13.0s_1_input.png` |
| Ảnh xám | `clip2_4.4s_2_gray.png` | `clip2_13.0s_2_gray.png` |
| Foreground thô | `clip2_4.4s_3_foreground_raw.png` | `clip2_13.0s_3_foreground_raw.png` |
| Mask sạch | `clip2_4.4s_4_mask_clean.png` | `clip2_13.0s_4_mask_clean.png` |
| Bbox và centroid | `clip2_4.4s_5_detections.png` | `clip2_13.0s_5_detections.png` |

Tất cả nằm trong `results/figures/`; xem liên kết từng hình trong
[phần Detection](algorithms.md#member-1-detection). Kiểm tra ảnh đầu vào,
ảnh xám, vùng foreground, mask sạch rồi bbox/centroid theo thứ tự để xác
định lỗi nằm ở bước nào. Các hình do `scripts/export_figures.py` tạo,
không phải đầu ra của `detect_preview.py`.

## Checklist hiệu chỉnh cho clip mới

- [ ] Giữ camera cố định, xác nhận hướng chuyển động, kích thước frame và
  biên băng tải; đặt lại `roi.*` trước khi chỉnh ngưỡng (Slide Chương 1).
- [ ] Kiểm tra ảnh xám: ở clip đã đo, vàng ≈138 và trắng ≈144 gần nhau,
  carton ≈108 chỉ lệch khoảng 30–36. Không giả định carton mới có cùng
  độ chói (Slide Chương 1–2).
- [ ] Chọn đoạn học nền có băng trống; nếu không có, kiểm tra carton có
  đi khỏi từng vị trí trong cửa sổ trung vị không. Sau warm-up, xem có
  blob ma ở vị trí cũ hay không; ghi lại số lượt bị mất.
- [ ] Dùng `gaussian_kernel: 5` làm điểm bắt đầu; quan sát nhiễu và biên.
  `0` hoặc `1` tắt lọc; kernel lớn hơn phải lẻ (Slide Chương 2).
- [ ] Chỉnh `foreground.threshold` khi đã có nền đúng. Quét đã đo ở nửa
  độ phân giải chọn `25`: clip1 `2/736`, clip2 `4/913` frame có ít nhất
  hai detection. Xem cả mất vật và tách vật; không coi tỉ lệ tách là độ
  chính xác đếm. Xem đầy đủ bảng ngưỡng trong `algorithms.md`.
- [ ] Với vạch đen, kiểm tra V của vật và vạch trước khi dùng
  `min_value: 70`: số đo hiện có là vạch ≈20–45, carton ≈110–130. `0`
  tắt bộ lọc; vật tối mới có thể bị loại nhầm (Slide Chương 1–2).
- [ ] Kiểm tra opening rồi closing với `morphology_kernel: 5`; tránh
  kernel nối các vật gần nhau. `0` hoặc `1` tắt; kernel lớn hơn phải lẻ
  (Slide Chương 6–7).
- [ ] Chọn giới hạn diện tích theo số pixel foreground ở độ phân giải
  đang chạy: ở `1920×1080`, carton ≈200000 px và khoảng giữ đã chọn là
  `34000–900000`. Kiểm tra cả khi carton vào/ra ROI; đổi độ phân giải
  cần chỉnh lại giới hạn (Slide Chương 6–7).
- [ ] Kiểm tra tốc độ thích nghi `learning_rate` và các lần học lại khi
  vượt `relearn_fraction`. Chỉ tăng thời gian/cường độ cập nhật sau khi
  quan sát mask; thay đổi ánh sáng chưa được kiểm chứng trên hai clip
  (alpha blending: Slide Chương 5).
- [ ] Lưu preview và hình trước/sau chỉnh; ghi điều kiện, config, số frame
  mất/tách/nhận nhầm. Hiện chỉ thử một loại carton, chưa đủ để kết luận
  cho vật mới, các vật chạm nhau hay ánh sáng khác.
