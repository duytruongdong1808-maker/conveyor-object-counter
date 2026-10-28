"""Foreground extraction using a median background or OpenCV MOG2."""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np


def _gray_uint8(image: Any, name: str) -> np.ndarray:
    if not isinstance(image, np.ndarray):
        raise TypeError(f"{name} must be a NumPy array")
    if image.dtype != np.uint8:
        raise ValueError(f"{name} must have dtype uint8")
    if image.ndim == 2:
        return image
    if image.ndim == 3 and image.shape[2] == 3:
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    raise ValueError(f"{name} must be a grayscale or 3-channel BGR image")


def extract_foreground(frame: Any, background: Any, threshold: int) -> np.ndarray:
    """Return a uint8 binary mask from thresholded absolute grayscale diff."""
    current = _gray_uint8(frame, "frame")
    reference = _gray_uint8(background, "background")
    if current.shape != reference.shape:
        raise ValueError("frame and background must have the same dimensions")
    if isinstance(threshold, bool) or not isinstance(threshold, (int, np.integer)):
        raise ValueError("threshold must be an integer from 0 through 255")
    if not 0 <= int(threshold) <= 255:
        raise ValueError("threshold must be an integer from 0 through 255")

    difference = cv2.absdiff(current, reference)
    _, mask = cv2.threshold(difference, int(threshold), 255, cv2.THRESH_BINARY)
    return mask


class BackgroundModel:
    """Stateful foreground model with a shared first-frames warmup.

    ``background_difference`` (also named ``median``) uses the pixelwise
    median of the first ``init_frames`` frames as its background. A positive
    ``learning_rate`` updates only background pixels with
    ``accumulateWeighted``. ``mog2`` selects OpenCV's adaptive Gaussian
    mixture model and uses the same rate for MOG2 learning. MOG2 shadow pixels
    (value 127) are excluded.

    Because the median model never updates foreground pixels, a global
    lighting or exposure change would leave the whole frame foreground
    forever. When ``relearn_fraction`` is set and more than that fraction of
    the frame is foreground, the median model discards its background and
    warms up again.
    """

    _DIFFERENCE_METHODS = {"background_difference", "median"}

    def __init__(
        self,
        method: str = "background_difference",
        threshold: int = 35,
        init_frames: int = 30,
        learning_rate: float = 0.0,
        mog2_history: int = 500,
        mog2_var_threshold: float = 16.0,
        mog2_detect_shadows: bool = True,
        relearn_fraction: float | None = None,
    ) -> None:
        if not isinstance(method, str) or method not in self._DIFFERENCE_METHODS | {"mog2"}:
            raise ValueError("method must be 'background_difference', 'median', or 'mog2'")
        if isinstance(threshold, bool) or not isinstance(threshold, (int, np.integer)):
            raise ValueError("threshold must be an integer from 0 through 255")
        if not 0 <= int(threshold) <= 255:
            raise ValueError("threshold must be an integer from 0 through 255")
        if isinstance(init_frames, bool) or not isinstance(init_frames, int) or init_frames < 0:
            raise ValueError("init_frames must be a non-negative integer")
        if not isinstance(learning_rate, (int, float)) or isinstance(learning_rate, bool):
            raise ValueError("learning_rate must be -1 or between 0 and 1")
        if method in self._DIFFERENCE_METHODS:
            if not 0.0 <= learning_rate <= 1.0:
                raise ValueError("learning_rate must be between 0 and 1 for background difference")
        elif learning_rate != -1.0 and not 0.0 <= learning_rate <= 1.0:
            raise ValueError("learning_rate must be -1 or between 0 and 1 for MOG2")
        if isinstance(mog2_history, bool) or not isinstance(mog2_history, int) or mog2_history <= 0:
            raise ValueError("mog2_history must be a positive integer")
        if mog2_var_threshold <= 0:
            raise ValueError("mog2_var_threshold must be positive")
        if relearn_fraction is not None and not 0.0 < relearn_fraction <= 1.0:
            raise ValueError("relearn_fraction must be None or in (0, 1]")
        self.method = "median" if method == "background_difference" else method
        self.threshold = int(threshold)
        self.init_frames = init_frames
        self.learning_rate = float(learning_rate)
        self.mog2_history = mog2_history
        self.mog2_var_threshold = float(mog2_var_threshold)
        self.mog2_detect_shadows = bool(mog2_detect_shadows)
        self.relearn_fraction = relearn_fraction
        self.reset()

    def reset(self) -> None:
        """Clear learned state so a preview can begin background warmup again."""
        self._warmup_count = 0
        self._warmup_frames: list[np.ndarray] = []
        self._background: np.ndarray | None = None
        self._shape: tuple[int, int] | None = None
        self._mog2 = (
            cv2.createBackgroundSubtractorMOG2(
                history=self.mog2_history,
                varThreshold=self.mog2_var_threshold,
                detectShadows=self.mog2_detect_shadows,
            )
            if self.method == "mog2"
            else None
        )

    @property
    def is_warmed_up(self) -> bool:
        if self.method == "median":
            return self._warmup_count >= self.init_frames and self._background is not None
        return self._warmup_count >= self.init_frames

    def apply(self, frame: Any) -> np.ndarray:
        """Update the model and return a binary uint8 foreground mask."""
        gray = _gray_uint8(frame, "frame")
        if self._shape is None:
            self._shape = gray.shape
        elif gray.shape != self._shape:
            self.reset()
            self._shape = gray.shape

        zero_mask = np.zeros(gray.shape, dtype=np.uint8)
        if self.method == "mog2":
            assert self._mog2 is not None
            if self._warmup_count < self.init_frames:
                self._mog2.apply(gray, learningRate=self.learning_rate)
                self._warmup_count += 1
                return zero_mask
            raw_mask = self._mog2.apply(gray, learningRate=self.learning_rate)
            # MOG2 emits 127 for shadows when shadow detection is enabled.
            return cv2.compare(raw_mask, 255, cv2.CMP_EQ)

        if self._background is None:
            if self.init_frames == 0:
                self._background = gray.astype(np.float32)
                return zero_mask
            self._warmup_frames.append(gray.copy())
            self._warmup_count += 1
            if self._warmup_count == self.init_frames:
                self._background = np.median(np.stack(self._warmup_frames, axis=0), axis=0).astype(
                    np.float32
                )
                self._warmup_frames.clear()
            return zero_mask

        background_u8 = np.clip(np.rint(self._background), 0, 255).astype(np.uint8)
        mask = extract_foreground(gray, background_u8, self.threshold)
        if (
            self.relearn_fraction is not None
            and cv2.countNonZero(mask) > self.relearn_fraction * mask.size
        ):
            # Global lighting change, not parcels: learn a new background.
            self.reset()
            self._shape = gray.shape
            return zero_mask
        if self.learning_rate > 0.0:
            background_pixels = cv2.compare(mask, 0, cv2.CMP_EQ)
            cv2.accumulateWeighted(
                gray,
                self._background,
                self.learning_rate,
                mask=background_pixels,
            )
        return mask


# A descriptive alias for callers that prefer the algorithm name.
ForegroundModel = BackgroundModel
