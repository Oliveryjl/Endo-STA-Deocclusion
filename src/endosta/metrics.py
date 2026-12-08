"""Small paired metrics; no manuscript numbers are hard-coded."""
import numpy as np


def masked_psnr(prediction, reference, mask):
    a,b = np.asarray(prediction),np.asarray(reference)
    m = np.asarray(mask,dtype=bool)
    if a.shape != b.shape or a.ndim != 3 or m.shape != a.shape[:2] or not m.any():
        raise ValueError("Expected equal RGB shapes and a nonempty H x W mask")
    error = np.mean(((a.astype(float)-b.astype(float))/255)[m]**2)
    return float("inf") if error == 0 else float(-10*np.log10(error))


def temporal_consistency_error(outputs, references, masks):
    a,b,m = np.asarray(outputs,dtype=float)/255,np.asarray(references,dtype=float)/255,np.asarray(masks,dtype=bool)
    if a.shape != b.shape or a.ndim != 4 or len(a)<2 or m.shape != a.shape[:3]:
        raise ValueError("Provide matching consecutive RGB sequences and T x H x W masks")
    terms=[]
    for i in range(1,len(a)):
        union=m[i]|m[i-1]
        if union.any(): terms.append(np.abs((a[i]-a[i-1])-(b[i]-b[i-1]))[union].mean())
    if not terms: raise ValueError("Temporal evaluation region is empty")
    return float(np.mean(terms))
