from __future__ import annotations

import cv2
import numpy as np
import pytest

from conveyor_counter.detector import ParcelDetector


def _config(method: str = "background_difference") -> dict[str, object]:
    return {
        "roi": {"x": 4, "y": 3, "width": 10, "height": 8},
        "preprocessing": {"gaussian_kernel": 0},
        "foreground": {
            "method": method,
            "threshold": 10,
            "init_frames": 2,
            "learning_rate": 0.0,
            "mog2": {"history": 50, "var_threshold": 12, "detect_shadows": True},
        },
        "segmentation": {
            "morphology_kernel": 1,
            "min_area": 2,
            "max_area": 100,
        },
    }


def test_detector_median_pipeline_returns_full_frame_geometry_and_roi_mask() -> None:
    detector = ParcelDetector.from_config(_config())
    background = np.zeros((20, 20, 3), dtype=np.uint8)
    object_frame = background.copy()
    object_frame[7:10, 8:12] = 200

    for _ in range(2):
        detections, mask = detector.process(background)
        assert detections == []
        assert mask.shape == (8, 10)
        assert not mask.any()

    detections, mask = detector.process(object_frame)

    assert [detection.bbox for detection in detections] == [(8, 7, 4, 3)]
    assert detections[0].centroid == (9.5, 8.0)
    assert detections[0].area == 12.0
    assert mask[4:7, 4:8].all()

    detector.reset()
    detections, mask = detector.process(background)
    assert detections == []
    assert not mask.any()


def test_detector_method_override_runs_mog2_with_warmup(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeMog2:
        def apply(self, frame: np.ndarray, *, learningRate: float) -> np.ndarray:
            mask = np.zeros(frame.shape, dtype=np.uint8)
            mask[1:4, 2:6] = 255
            return mask

    monkeypatch.setattr(cv2, "createBackgroundSubtractorMOG2", lambda **_kwargs: FakeMog2())
    detector = ParcelDetector.from_config(_config(), method_override="mog2")
    frame = np.zeros((20, 20, 3), dtype=np.uint8)

    for _ in range(2):
        detections, mask = detector.process(frame)
        assert detections == []
        assert not mask.any()

    detections, mask = detector.process(frame)
    assert [detection.bbox for detection in detections] == [(6, 4, 4, 3)]
    assert mask[1:4, 2:6].all()

    detector.reset()
    assert not detector.process(frame)[1].any()


def test_opencv_mog2_detects_a_bright_rectangle_moving_over_background() -> None:
    config = {
        "roi": {"x": 0, "y": 0, "width": 96, "height": 64},
        "preprocessing": {"gaussian_kernel": 0},
        "foreground": {
            "method": "mog2",
            "threshold": 10,
            "init_frames": 5,
            "learning_rate": 0.01,
            "mog2": {
                "history": 100,
                "var_threshold": 16,
                "detect_shadows": True,
            },
        },
        "segmentation": {
            "morphology_kernel": 1,
            "min_area": 20,
            "max_area": 2000,
        },
    }
    detector = ParcelDetector.from_config(config)

    for _ in range(5):
        detections, mask = detector.process(np.zeros((64, 96, 3), dtype=np.uint8))
        assert detections == []
        assert not mask.any()

    for x in (10, 25):
        frame = np.zeros((64, 96, 3), dtype=np.uint8)
        frame[20:40, x : x + 20] = 255
        detections, mask = detector.process(frame)
        assert [detection.bbox for detection in detections] == [(x, 20, 20, 20)]
        assert detections[0].area == 400.0
        assert mask[20:40, x : x + 20].all()


def test_detector_rejects_non_mapping_config() -> None:
    with pytest.raises(TypeError, match="config"):
        ParcelDetector.from_config([])  # type: ignore[arg-type]


def test_detector_min_value_drops_dark_foreground_such_as_belt_marks() -> None:
    config = _config()
    config["segmentation"]["min_value"] = 70  # type: ignore[index]
    detector = ParcelDetector.from_config(config)
    background = np.full((20, 20, 3), 150, dtype=np.uint8)
    frame = background.copy()
    frame[3:11, 5:6] = 20  # dark belt mark spanning the ROI height
    frame[6:9, 9:13] = 100  # cardboard-like parcel, darker than the belt

    for _ in range(2):
        detector.process(background)
    detections, mask = detector.process(frame)

    assert [detection.bbox for detection in detections] == [(9, 6, 4, 3)]
    assert not mask[:, 1].any()


def test_detector_rejects_invalid_min_value() -> None:
    config = _config()
    config["segmentation"]["min_value"] = 300  # type: ignore[index]
    with pytest.raises(ValueError, match="min_value"):
        ParcelDetector.from_config(config)


def test_parcel_colour_gate_is_opt_in_and_preserves_full_frame_coordinates():
    import cv2

    hsv = np.zeros((16, 30, 3), dtype=np.uint8)
    frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    for_gate = {"roi": {"x": 2, "y": 1, "width": 26, "height": 14},
                "preprocessing": {"gaussian_kernel": 1},
                "foreground": {"threshold": 5, "init_frames": 1, "learning_rate": 0},
                "segmentation": {"min_area": 6, "morphology_kernel": 1}}
    plain = ParcelDetector(for_gate)
    gated = ParcelDetector({**for_gate, "segmentation": {**for_gate["segmentation"],
                           "parcel_hsv": [[5, 55, 55], [23, 255, 255]]}})
    for detector in (plain, gated):
        detector.process(frame)
    hsv[3:10, 5:10] = 20, 140, 150  # carton
    hsv[3:10, 16:22] = 27, 225, 190  # yellow belt
    moving = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    assert [d.bbox for d in plain.process(moving)[0]] == [(5, 3, 5, 7), (16, 3, 6, 7)]
    assert [d.bbox for d in gated.process(moving)[0]] == [(5, 3, 5, 7)]


def test_parcel_colour_gate_rejects_invalid_bounds():
    import pytest

    for invalid in ([[4, 0, 0], [181, 255, 255]], [[22, 0, 0], [15, 255, 255]], [2, 3]):
        with pytest.raises(ValueError):
            ParcelDetector({"segmentation": {"parcel_hsv": invalid}})


def test_colour_component_requires_its_own_motion_and_recovers_full_extent():
    import cv2

    det = ParcelDetector({"segmentation": {"parcel_hsv": [[5, 55, 55], [23, 255, 255]],
                                          "min_area": 20, "morphology_kernel": 1}})
    hsv = np.zeros((20, 40, 3), dtype=np.uint8)
    hsv[2:16, 2:16] = hsv[2:16, 24:38] = (20, 140, 150)
    cropped = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    raw = np.zeros(hsv.shape[:2], dtype=np.uint8)
    raw[2:16, 2:4] = raw[2:16, 14:16] = 255  # two motion patches on one carton
    raw[4, 29] = 255  # insufficient evidence on the stationary second carton
    mask = det.clean_foreground(raw, cropped)
    assert np.count_nonzero(mask) == 14 * 14
    assert np.all(mask[2:16, 2:16]) and not np.any(mask[:, 24:38])
