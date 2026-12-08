"""Reference implementation of the manuscript's discrete 3/5/7 AAME rule."""
from dataclasses import dataclass
import numpy as np
from PIL import Image, ImageFilter


@dataclass(frozen=True)
class AAMEConfig:
    alpha: float = 0.6
    beta: float = 0.4
    low: float = 0.18
    high: float = 0.35

    def __post_init__(self):
        if not np.isfinite([self.alpha, self.beta, self.low, self.high]).all():
            raise ValueError("Evidence weights and thresholds must be finite")
        if not (0 <= self.low < self.high <= 1):
            raise ValueError("Thresholds must satisfy 0 <= low < high <= 1")
        if self.alpha < 0 or self.beta < 0 or abs(self.alpha+self.beta-1) > 1e-8:
            raise ValueError("Nonnegative evidence weights must sum to one")


def rgb_frame(frame):
    a = np.asarray(frame)
    if a.ndim != 3 or a.shape[2] != 3 or a.dtype != np.uint8 or min(a.shape[:2]) < 1:
        raise ValueError("Expected an H x W x 3 RGB uint8 frame")
    return a


def binary_mask(mask, shape):
    a = np.asarray(mask)
    if a.shape != shape or a.ndim != 2:
        raise ValueError("Mask must have the same H x W as the frame")
    if not np.all(np.isin(a, [0, 1, 255])):
        raise ValueError("Mask must be binary (0/1 or 0/255), not a soft score")
    return a > 0


def morphology(mask, size, erode=False):
    image = Image.fromarray(mask.astype(np.uint8)*255)
    op = ImageFilter.MinFilter(size) if erode else ImageFilter.MaxFilter(size)
    return np.asarray(image.filter(op)) > 0


def luminance(frame):
    return np.asarray(frame, dtype=np.float64) @ np.array([.299, .587, .114]) / 255


def _sobel(gray):
    p = np.pad(gray, 1, mode="edge")
    dx = (-p[:-2,:-2]+p[:-2,2:]-2*p[1:-1,:-2]+2*p[1:-1,2:]-p[2:,:-2]+p[2:,2:])
    dy = (-p[:-2,:-2]-2*p[:-2,1:-1]-p[:-2,2:]+p[2:,:-2]+2*p[2:,1:-1]+p[2:,2:])
    return np.hypot(dx, dy)


def _normalize_on_band(values, band):
    out = np.zeros_like(values)
    if np.any(band):
        v = values[band]
        if v.max() > v.min():
            out[band] = (v-v.min())/(v.max()-v.min())
    return out


def select_kernel(risk, config=AAMEConfig()):
    if not np.isfinite(risk) or not 0 <= risk <= 1:
        raise ValueError("Risk must be finite and between zero and one")
    return 3 if risk < config.low else (5 if risk < config.high else 7)


def expand_mask(current, mask, previous=None, config=AAMEConfig()):
    """Returns expanded mask and diagnostics. First-frame temporal evidence is zero.

    The boundary neighborhood is explicitly defined here as dilation(7) minus
    erosion(7): three pixels on each side, with edge-replicated morphology.
    This is a public reference convention, not a recovered training config.
    """
    current = rgb_frame(current)
    mask = binary_mask(mask, current.shape[:2])
    band = morphology(mask, 7) & ~morphology(mask, 7, erode=True)
    gray = luminance(current)
    spatial = _normalize_on_band(_sobel(gray), band)
    temporal = np.zeros_like(gray)
    if previous is not None:
        previous = rgb_frame(previous)
        if previous.shape != current.shape:
            raise ValueError("Frame dimensions changed; reset the sequence")
        temporal = _normalize_on_band(np.abs(gray-luminance(previous)), band)
    risk_map = config.alpha*spatial + config.beta*temporal
    risk = float(risk_map[band].mean()) if np.any(band) else 0.0
    kernel = select_kernel(risk, config)
    return morphology(mask, kernel), {"risk": risk, "kernel": kernel, "band": band}
