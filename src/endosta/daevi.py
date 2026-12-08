"""Explicit adapter to an independently obtained DAEVI checkout and weights.

Integration points follow the legacy workspace wrapper; upstream neural source
is not redistributed. This adapter is not a paper-specific trained checkpoint.
"""
from pathlib import Path
import importlib
import sys
import numpy as np
from PIL import Image


class DAEVIBackend:
    def __init__(self, root, checkpoint, device="cpu"):
        root, checkpoint = Path(root).resolve(), Path(checkpoint).resolve()
        if not (root/"model/DAEVI.py").is_file():
            raise FileNotFoundError("Expected an authorized DAEVI checkout with model/DAEVI.py")
        if not checkpoint.is_file():
            raise FileNotFoundError("Checkpoint missing; no baseline is substituted")
        import torch
        self.torch = torch
        if device.startswith("cuda") and not torch.cuda.is_available():
            raise RuntimeError("CUDA requested but unavailable; choose cpu explicitly")
        self.device = torch.device(device)
        # DAEVI uses generic module names; refuse ambiguous cached imports.
        if any(n == "model" or n.startswith("model.") or n == "core" or n.startswith("core.") for n in sys.modules):
            raise RuntimeError("Start a fresh process before importing the DAEVI backend")
        sys.path.insert(0, str(root))
        net = importlib.import_module("model.DAEVI")
        self.model = net.InpaintGenerator(in_channels=3).to(self.device)
        # Only user-supplied, trusted weights. No pickle fallback.
        weights = torch.load(str(checkpoint), map_location=self.device, weights_only=True)
        self.model.load_state_dict(weights.get("netG", weights), strict=True)
        self.model.eval()

    def infer(self, frames, masks):
        t = self.torch
        tensors, holes = [], []
        for frame, mask in zip(frames, masks):
            rgb = np.asarray(Image.fromarray(frame).resize((288,288), Image.Resampling.BILINEAR)).copy()
            hole = np.asarray(Image.fromarray(mask.astype(np.uint8)*255).resize((288,288), Image.Resampling.NEAREST)).copy()
            tensors.append(t.from_numpy(rgb).permute(2,0,1).float()/127.5-1)
            holes.append(t.from_numpy(hole > 0).unsqueeze(0).float())
        feats = t.stack(tensors).to(self.device)
        holes = t.stack(holes).to(self.device)
        with t.no_grad():
            encoded = self.model.encoder(feats*(1-holes))
            pred, depth = self.model.infer_st1(encoded, holes)
            pred, _ = self.model.infer_st2(pred, depth)
            image = t.tanh(self.model.decoder(pred[-1:]))
            image = ((image[0].permute(1,2,0)+1)*127.5).clamp(0,255).cpu().numpy().astype(np.uint8)
        h,w = frames[-1].shape[:2]
        return np.asarray(Image.fromarray(image).resize((w,h), Image.Resampling.BILINEAR)).copy()
