from __future__ import annotations

import cv2
import numpy as np
import pytest

from conveyor_counter.foreground_detection import BackgroundModel, extract_foreground


def test_extract_foreground_uses_strict_absolute_difference_threshold() -> None:
    background = np.array([[10, 10, 10, 10]], dtype=np.uint8)
    frame = np.array([[10, 11, 13, 14]], dtype=np.uint8)

    mask = extract_foreground(frame, background, threshold=3)

    assert mask.dtype == np.uint8
    assert mask.tolist() == [[0, 0, 0, 255]]


def test_median_model_warms_up_on_first_n_frames() -> None:
    model = BackgroundModel(threshold=5, init_frames=2)
    first = np.zeros((3, 4), dtype=np.uint8)
    second = np.full((3, 4), 20, dtype=np.uint8)
    object_frame = np.full((3, 4), 40, dtype=np.uint8)

    assert not model.apply(first).any()
    assert not model.apply(second).any()
    assert model.is_warmed_up
    assert np.all(model.apply(object_frame) == 255)


def test_background_update_changes_background_pixels_only() -> None:
    model = BackgroundModel(
        threshold=12,
        init_frames=1,
        learning_rate=0.5,
    )
    model.apply(np.zeros((1, 2), dtype=np.uint8))

    first_object_frame = np.array([[100, 10]], dtype=np.uint8)
    assert model.apply(first_object_frame).tolist() == [[255, 0]]
    next_frame = np.array([[100, 16]], dtype=np.uint8)
    assert model.apply(next_frame).tolist() == [[255, 0]]


def test_median_model_relearns_after_global_lighting_change() -> None:
    model = BackgroundModel(threshold=10, init_frames=2, relearn_fraction=0.5)
    dark = np.full((4, 4), 50, dtype=np.uint8)
    bright = np.full((4, 4), 90, dtype=np.uint8)
    model.apply(dark)
    model.apply(dark)

    assert not model.apply(bright).any()
    assert not model.is_warmed_up
    model.apply(bright)
    model.apply(bright)
    assert model.is_warmed_up

    parcel = bright.copy()
    parcel[1:3, 1:3] = 200
    assert model.apply(parcel).tolist() == (np.where(parcel == 200, 255, 0)).tolist()


def test_mog2_warmup_and_shadow_removal(monkeypatch: pytest.MonkeyPatch) -> None:
    created: list[dict[str, object]] = []

    class FakeMog2:
        def apply(self, frame: np.ndarray, *, learningRate: float) -> np.ndarray:
            return np.array([[0, 127, 255]], dtype=np.uint8)

    def create_mog2(**kwargs: object) -> FakeMog2:
        created.append(kwargs)
        return FakeMog2()

    monkeypatch.setattr(cv2, "createBackgroundSubtractorMOG2", create_mog2)
    model = BackgroundModel(method="mog2", init_frames=1, learning_rate=0.1)
    frame = np.zeros((1, 3), dtype=np.uint8)

    assert not model.apply(frame).any()
    assert model.apply(frame).tolist() == [[0, 0, 255]]
    assert created == [
        {"history": 500, "varThreshold": 16.0, "detectShadows": True}
    ]


@pytest.mark.parametrize("method", ["median", "background_difference"])
def test_model_accepts_difference_method_aliases(method: str) -> None:
    assert BackgroundModel(method=method, init_frames=0).method == "median"


def test_model_rejects_unknown_method_name() -> None:
    with pytest.raises(ValueError, match="method"):
        BackgroundModel(method="not-a-model")
