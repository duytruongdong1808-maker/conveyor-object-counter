"""Config-driven parcel detection pipeline."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import cv2
import numpy as np

from .foreground_detection import BackgroundModel
from .models import Detection
from .preprocessing import crop_roi, preprocess_frame
from .segmentation import clean_mask, detect_parcels, suppress_dark_pixels


def _section(config: Mapping[str, Any], name: str) -> Mapping[str, Any]:
    value = config.get(name, {})
    if not isinstance(value, Mapping):
        raise ValueError(f"config section '{name}' must be a mapping")
    return value


class ParcelDetector:
    """Preprocess frames, estimate foreground, and return parcel detections.

    The detector reads the same nested sections as ``config/default.yaml``.
    ``process`` returns ``(detections, mask)`` where mask is the cleaned ROI
    foreground mask and detections use full input-frame coordinates.
    """

    def __init__(self, config: Mapping[str, Any], *, method_override: str | None = None) -> None:
        if not isinstance(config, Mapping):
            raise TypeError("config must be a mapping")
        preprocessing = _section(config, "preprocessing")
        foreground = _section(config, "foreground")
        segmentation = _section(config, "segmentation")
        self.roi = _section(config, "roi") or None
        self.gaussian_kernel = preprocessing.get("gaussian_kernel", 5)
        self.morphology_kernel = segmentation.get("morphology_kernel", 5)
        self.min_area = segmentation.get("min_area", 600)
        self.max_area = segmentation.get("max_area", 300000)
        self.min_value = segmentation.get("min_value", 0)
        if (
            isinstance(self.min_value, bool)
            or not isinstance(self.min_value, int)
            or not 0 <= self.min_value <= 255
        ):
            raise ValueError("segmentation.min_value must be an integer from 0 through 255")

        # Calibrated from the belt/carton contrast; omitted for arbitrary parcel colours.
        bounds = segmentation.get("parcel_hsv")
        self.parcel_hsv = None
        if bounds is not None:
            if not isinstance(bounds, (list, tuple)) or len(bounds) != 2:
                raise ValueError("parcel_hsv must contain lower and upper HSV triplets")
            for bound in bounds:
                if not isinstance(bound, (list, tuple)) or len(bound) != 3 or any(
                    type(v) is not int or not 0 <= v <= limit
                    for v, limit in zip(bound, (179, 255, 255))
                ):
                    raise ValueError("parcel_hsv must contain valid OpenCV HSV bounds")
            if any(low > high for low, high in zip(*bounds)):
                raise ValueError("parcel_hsv lower bound must not exceed upper bound")
            self.parcel_hsv = tuple(map(tuple, bounds))

        method = method_override or foreground.get("method", "background_difference")
        mog2 = foreground.get("mog2", {})
        if not isinstance(mog2, Mapping):
            raise ValueError("config section 'foreground.mog2' must be a mapping")
        self.background = BackgroundModel(
            method=method,
            threshold=foreground.get("threshold", 35),
            init_frames=foreground.get("init_frames", 30),
            learning_rate=foreground.get("learning_rate", 0.0),
            mog2_history=mog2.get("history", foreground.get("mog2_history", 500)),
            mog2_var_threshold=mog2.get(
                "var_threshold", foreground.get("mog2_var_threshold", 16.0)
            ),
            mog2_detect_shadows=mog2.get(
                "detect_shadows", foreground.get("mog2_detect_shadows", True)
            ),
            relearn_fraction=foreground.get("relearn_fraction"),
        )

    @classmethod
    def from_config(
        cls, config: Mapping[str, Any], *, method_override: str | None = None
    ) -> ParcelDetector:
        """Build a detector from the nested YAML configuration mapping."""
        return cls(config, method_override=method_override)

    def reset(self) -> None:
        """Reset the background model and restart its warmup period."""
        self.background.reset()

    def clean_foreground(self, raw_mask: np.ndarray, cropped: np.ndarray) -> np.ndarray:
        """Apply configured colour restrictions before morphology, never to background learning."""
        mask = suppress_dark_pixels(raw_mask, cropped, self.min_value)
        if self.parcel_hsv is not None:
            hsv = cv2.cvtColor(cropped, cv2.COLOR_BGR2HSV)
            colour = clean_mask(cv2.inRange(hsv, *self.parcel_hsv), self.morphology_kernel)
            # Use motion to select colour components, not to cut holes in the box:
            # an area resembling the reference frame can split a single moving parcel.
            count, labels = cv2.connectedComponents(colour, connectivity=8)
            support = np.bincount(labels[mask != 0], minlength=count)
            keep = (support >= max(1, self.min_area)).astype(np.uint8) * 255
            keep[0] = 0
            return keep[labels]
        return clean_mask(mask, self.morphology_kernel)

    def process(self, frame: Any) -> tuple[list[Detection], np.ndarray]:
        """Return this frame's detections and cleaned foreground mask."""
        cropped, offset = crop_roi(frame, self.roi)
        gray = preprocess_frame(cropped, self.gaussian_kernel)
        raw_mask = self.background.apply(gray)
        mask = self.clean_foreground(raw_mask, cropped)
        detections = detect_parcels(
            mask,
            min_area=self.min_area,
            max_area=self.max_area,
            roi_offset=offset,
        )
        return detections, mask
