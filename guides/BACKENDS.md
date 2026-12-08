# Backend integration

`CausalPipeline` takes an object with `infer(frames, masks)`. Inputs are ordered
past-to-current RGB uint8 arrays and binary H x W masks. Return an RGB uint8
proposal of the same spatial size as the final frame. The pipeline enforces
outside-mask composition. Explicit masks replace any bundled perception model.

## Available modes

| Mode | Requirements | Intended use |
|---|---|---|
| history | NumPy/Pillow | Procedural static-camera illustration |
| telea | Optional OpenCV | Frame-wise diffusion baseline |
| daevi | External source, authorized weights, compatible PyTorch dependencies | Optional legacy neural integration |

For DAEVI, obtain source and weights independently from the
[upstream project](https://github.com/FrancisXZhang/DAEVI). Confirm its current
permissions and dependencies. The upstream README originally specifies Python
3.8.5, whereas this small public utility package requires Python 3.10+. A compatible
environment must be validated before combining them; no compatibility claim is
made from the lightweight demonstration alone.

```sh
python -m endosta infer --frames data/sequence/frames --masks data/sequence/masks --output outputs/neural --backend daevi --daevi-root third_party/DAEVI --checkpoint checkpoints/model.pth --device cuda --window 5
```

Only load weights whose source you trust. The adapter uses `weights_only=True`
and strict state loading, without a pickle fallback or guessing among multiple
checkpoint files. It does not substitute the input or another backend on failure.
It runs in FP32, preserves RGB channel conventions, and resizes binary masks with
nearest-neighbor interpolation. Start a clean process because DAEVI uses generic
Python module names (`model`, `core`).

The optional neural integration cannot be validated without authorized source,
compatible dependencies and weights. CPU unit tests do not validate this path's
quality or the paper's published architecture. Model source/weights stay outside
this public repository even when installed locally.
