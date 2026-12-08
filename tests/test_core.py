import unittest
import tempfile
from pathlib import Path
import numpy as np
from endosta import AAMEConfig, CausalPipeline, expand_mask
from endosta.aame import binary_mask, select_kernel
from endosta.pipeline import HistoryBackend
from endosta.metrics import masked_psnr, temporal_consistency_error
from endosta.synthetic import sequence,write_demo


class AAMETests(unittest.TestCase):
    def setUp(self):
        self.frame=np.zeros((32,40,3),np.uint8)
        self.mask=np.zeros((32,40),np.uint8);self.mask[10:20,15:20]=255

    def test_threshold_boundaries(self):
        self.assertEqual([select_kernel(v) for v in [0,.179,.18,.349,.35,1]],[3,3,5,5,7,7])

    def test_constant_evidence_is_finite(self):
        expanded,d=expand_mask(self.frame,self.mask,self.frame)
        self.assertEqual(d['risk'],0);self.assertEqual(d['kernel'],3)
        self.assertTrue(np.isfinite(d['risk']))
        self.assertTrue(np.all(expanded[self.mask>0]))

    def test_empty_mask_identity(self):
        expanded,d=expand_mask(self.frame,np.zeros((32,40),np.uint8))
        self.assertFalse(expanded.any());self.assertEqual(d['risk'],0)

    def test_binary_encodings(self):
        self.assertTrue(np.array_equal(binary_mask(self.mask,self.mask.shape),binary_mask(self.mask>0,self.mask.shape)))

    def test_soft_mask_rejected(self):
        with self.assertRaises(ValueError):binary_mask(np.ones((32,40))*.5,(32,40))

    def test_wrong_shape_rejected(self):
        with self.assertRaises(ValueError):expand_mask(self.frame,self.mask[:20])

    def test_rgb_dtype_rejected(self):
        with self.assertRaises(ValueError):expand_mask(self.frame.astype(float),self.mask)

    def test_previous_size_rejected(self):
        with self.assertRaises(ValueError):expand_mask(self.frame,self.mask,self.frame[:20])

    def test_invalid_config(self):
        for params in [dict(low=.5,high=.2),dict(alpha=-1,beta=2),dict(alpha=.5,beta=.6),dict(alpha=float('nan'))]:
            with self.assertRaises(ValueError):AAMEConfig(**params)

    def test_invalid_risk_rejected(self):
        for risk in [float('nan'), float('inf'), -0.1, 1.1]:
            with self.assertRaises(ValueError):select_kernel(risk)

    def test_empty_frame_rejected(self):
        with self.assertRaises(ValueError):expand_mask(np.zeros((0,40,3),np.uint8),np.zeros((0,40)))


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.samples=list(sequence(8,80,64))

    def test_outside_mask_is_identical(self):
        p=CausalPipeline()
        for i,frame,mask,_ in self.samples:
            output,d=p.step(i,frame,mask)
            self.assertTrue(np.array_equal(output[~d['expanded_mask']],frame[~d['expanded_mask']]))

    def test_bounded_history(self):
        p=CausalPipeline(window=3)
        for i,f,m,_ in self.samples:p.step(i,f,m)
        self.assertEqual(len(p.frames),3)

    def test_strict_order(self):
        p=CausalPipeline();i,f,m,_=self.samples[0];p.step(i,f,m)
        for index in [i,i-1]:
            with self.assertRaises(ValueError):p.step(index,f,m)

    def test_future_independence(self):
        a,b=CausalPipeline(),CausalPipeline()
        left=[];right=[]
        for i,f,m,_ in self.samples[:4]:
            left.append(a.step(i,f,m)[0]);right.append(b.step(i,f,m)[0])
        i,f,m,_=self.samples[4];b.step(i,255-f,m)
        for x,y in zip(left,right):self.assertTrue(np.array_equal(x,y))

    def test_history_backend_receives_only_observed_prefix(self):
        seen=[]
        class Inspect:
            def infer(self,frames,masks):
                seen.append(len(frames));return frames[-1].copy()
        p=CausalPipeline(Inspect(),window=3)
        for i,f,m,_ in self.samples[:5]:p.step(i,f,m)
        self.assertEqual(seen,[1,2,3,3,3])

    def test_reset_allows_new_sequence(self):
        p=CausalPipeline();i,f,m,_=self.samples[0];p.step(4,f,m);p.reset();p.step(0,f,m)
        self.assertEqual(len(p.frames),1)

    def test_caller_cannot_change_cached_history(self):
        p=CausalPipeline();i,f,m,_=self.samples[0];copy=f.copy();p.step(i,f,m);f[:]=0
        self.assertTrue(np.array_equal(p.frames[0],copy))

    def test_bad_backend_does_not_advance_state(self):
        class Bad:
            def infer(self,frames,masks):return frames[-1].astype(float)
        p=CausalPipeline(Bad());i,f,m,_=self.samples[0]
        with self.assertRaises(ValueError):p.step(i,f,m)
        self.assertIsNone(p.last_index);self.assertFalse(p.frames)

    def test_bad_window(self):
        for w in [0,-1,1.5,True]:
            with self.assertRaises(ValueError):CausalPipeline(window=w)

    def test_backend_cannot_mutate_retained_history(self):
        class Mutating:
            def infer(self,frames,masks):
                frames[0][:]=0; masks[0][:]=False
                return frames[-1].copy()
        p=CausalPipeline();i,f,m,_=self.samples[0];p.step(i,f,m)
        frame_before=p.frames[0].copy();mask_before=p.masks[0].copy()
        p.backend=Mutating();i,f,m,_=self.samples[1];p.step(i,f,m)
        self.assertTrue(np.array_equal(frame_before,p.frames[0]))
        self.assertTrue(np.array_equal(mask_before,p.masks[0]))

    def test_history_reuse(self):
        white=np.full((10,10,3),200,np.uint8);black=np.zeros_like(white)
        m=np.zeros((10,10),bool);m[3:6,3:6]=True
        out=HistoryBackend().infer([white,black],[np.zeros_like(m),m])
        self.assertTrue((out[m]==200).all())


class MetricTests(unittest.TestCase):
    def test_perfect_psnr(self):
        a=np.ones((4,4,3),np.uint8);self.assertEqual(masked_psnr(a,a,np.ones((4,4))),float('inf'))

    def test_psnr_known_error(self):
        a=np.zeros((4,4,3),np.uint8);b=np.full_like(a,255)
        self.assertEqual(masked_psnr(a,b,np.ones((4,4))),0)

    def test_empty_psnr_rejected(self):
        a=np.ones((4,4,3),np.uint8)
        with self.assertRaises(ValueError):masked_psnr(a,a,np.zeros((4,4)))

    def test_tce_perfect(self):
        a=np.zeros((2,4,4,3),np.uint8);a[1]=10
        self.assertEqual(temporal_consistency_error(a,a,np.ones((2,4,4))),0)

    def test_tce_shape_rejected(self):
        a=np.zeros((1,4,4,3),np.uint8)
        with self.assertRaises(ValueError):temporal_consistency_error(a,a,np.ones((1,4,4)))


class ReleaseTests(unittest.TestCase):
    def test_demo_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'demo';write_demo(p,2,40,32)
            self.assertEqual(len(list((p/'restored').glob('*.png'))),2)
            with self.assertRaises(FileExistsError):write_demo(p,2,40,32)

    def test_demo_is_deterministic(self):
        a=list(sequence(2,40,32));b=list(sequence(2,40,32))
        self.assertTrue(np.array_equal(a[0][1],b[0][1]))

    def test_missing_external_backend_fails_explicitly(self):
        from endosta.daevi import DAEVIBackend
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileNotFoundError):DAEVIBackend(folder,Path(folder)/'missing.pth')


if __name__=='__main__':unittest.main()
