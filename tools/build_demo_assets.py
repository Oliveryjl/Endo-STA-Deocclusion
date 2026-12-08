"""Regenerate only the original procedural website assets, not real imagery."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from PIL import Image
from endosta.synthetic import sequence
from endosta.pipeline import CausalPipeline

def main():
    assets=ROOT/'docs/assets';assets.mkdir(parents=True,exist_ok=True)
    samples=list(sequence());pipeline=CausalPipeline(window=5)
    selected=8
    for i,frame,mask,clean in samples:
        result,_=pipeline.step(i,frame,mask)
        if i==selected:
            Image.fromarray(frame).save(assets/'demo-input.png',optimize=True)
            Image.fromarray(result).save(assets/'demo-result.png',optimize=True)
            break
    for j,index in enumerate([selected-4,selected-3,selected-2]):
        Image.fromarray(samples[index][1]).save(assets/f'history-{j}.png',optimize=True)
    print('Created five procedural PNG assets; no patient files read.')

if __name__=='__main__':main()
