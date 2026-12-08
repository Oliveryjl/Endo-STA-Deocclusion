"""A causal FIFO, explicit backend interface, and outside-mask composition."""
from collections import deque
import numpy as np
from .aame import AAMEConfig, binary_mask, expand_mask, rgb_frame


class HistoryBackend:
    """Unregistered latest-valid-pixel reuse, NOT neural Endo-STA inference.

    Intended only for a static-camera synthetic demonstration. No optical flow,
    alignment, attention training or guaranteed anatomical reconstruction.
    Unseen pixels receive the visible-current RGB mean (or black if none).
    """
    def infer(self, frames, masks):
        result = frames[-1].copy()
        holes = masks[-1].copy()
        for frame, mask in zip(reversed(frames[:-1]), reversed(masks[:-1])):
            take = holes & ~mask
            result[take] = frame[take]
            holes[take] = False
        visible = ~masks[-1]
        fill = frames[-1][visible].mean(axis=0) if visible.any() else np.zeros(3)
        result[holes] = fill.astype(np.uint8)
        return result


class TeleaBackend:
    """Optional frame-wise OpenCV baseline; not a temporal attention model."""
    def infer(self, frames, masks):
        import cv2
        return cv2.inpaint(frames[-1], masks[-1].astype(np.uint8)*255, 3, cv2.INPAINT_TELEA)


class CausalPipeline:
    def __init__(self, backend=None, window=5, config=AAMEConfig()):
        if isinstance(window, bool) or not isinstance(window, int) or window < 1:
            raise ValueError("window must be a positive integer")
        self.backend = backend if backend is not None else HistoryBackend()
        self.window = window
        self.config = config
        self.reset()

    def reset(self):
        self.frames, self.masks = deque(maxlen=self.window), deque(maxlen=self.window)
        self.last_index = None

    def step(self, index, frame, raw_mask):
        if isinstance(index, bool) or not isinstance(index, int):
            raise ValueError("index must be an integer")
        if self.last_index is not None and index <= self.last_index:
            raise ValueError("Frames must arrive in strictly increasing order")
        frame = rgb_frame(frame)
        raw_mask = binary_mask(raw_mask, frame.shape[:2])
        expanded, info = expand_mask(frame, raw_mask, self.frames[-1] if self.frames else None, self.config)
        # Do not mutate pipeline state if inference fails.
        frames = [item.copy() for item in (list(self.frames)+[frame])[-self.window:]]
        masks = [item.copy() for item in (list(self.masks)+[expanded])[-self.window:]]
        proposal = np.asarray(self.backend.infer(frames, masks))
        if proposal.shape != frame.shape or proposal.dtype != np.uint8:
            raise ValueError("Backend must return an RGB uint8 frame of identical shape")
        output = frame.copy()
        output[expanded] = proposal[expanded]
        self.frames.append(frame.copy()); self.masks.append(expanded.copy())
        self.last_index = index
        return output, {"index": index, "risk": info["risk"], "kernel": info["kernel"],
                        "history_length": len(self.frames), "expanded_mask": expanded}
