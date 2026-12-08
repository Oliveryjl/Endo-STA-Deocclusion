"""Original procedural texture assets. No patient or benchmark pixels."""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw
from .pipeline import CausalPipeline


def sequence(count=14, width=640, height=420, seed=8):
    if count < 1 or min(width,height)<32:
        raise ValueError("Use at least one frame and dimensions >=32")
    rng=np.random.default_rng(seed)
    y,x=np.mgrid[0:height,0:width]
    waves=10*np.sin(x/27+y/48)+7*np.sin(x/9-y/31)+rng.normal(0,1.8,(height,width))
    light=1-.22*((x-width*.52)**2/(width**2)+(y-height*.55)**2/(height**2))
    base=np.stack([178+waves,112+waves*.8,90+waves*.6],axis=-1)*light[...,None]
    image=Image.fromarray(base.clip(0,255).astype(np.uint8))
    draw=ImageDraw.Draw(image)
    # Deliberately illustrative flowing lines, not labeled anatomy.
    for shift,color,thick in [(0,(116,66,58),4),(35,(201,154,124),3),(-48,(144,88,67),3)]:
        points=[(int(xx),int(height*.58+shift+24*np.sin(xx/69))) for xx in range(width)]
        draw.line(points,fill=color,width=thick)
    clean=np.asarray(image).copy()
    for i in range(count):
        mask_img=Image.new('L',(width,height)); d=ImageDraw.Draw(mask_img)
        cx=int(width*(.12+.72*i/max(1,count-1)))
        d.polygon([(cx-20,0),(cx+18,0),(cx+92,int(height*.72)),(cx+53,int(height*.78))],fill=255)
        mask=np.asarray(mask_img)>0
        frame=clean.copy();frame[mask]=(30,48,55)
        yield i,frame,mask,clean.copy()


def write_demo(directory, count=14, width=640, height=420):
    directory=Path(directory)
    if directory.exists() and any(directory.iterdir()):
        raise FileExistsError("Demo output must be new or empty; existing files are preserved")
    directory.mkdir(parents=True,exist_ok=True)
    for name in ['frames','masks','reference','restored']:(directory/name).mkdir()
    pipeline=CausalPipeline(window=5); records=[]
    for i,frame,mask,reference in sequence(count,width,height):
        restored,info=pipeline.step(i,frame,mask)
        name=f'{i:04d}.png'
        for folder,array in [('frames',frame),('masks',mask.astype(np.uint8)*255),('reference',reference),('restored',restored)]:
            Image.fromarray(array).save(directory/folder/name)
        records.append({k:v for k,v in info.items() if k!='expanded_mask'})
    (directory/'diagnostics.json').write_text(json.dumps({'backend':'history-copy illustrative baseline; not neural Endo-STA','source':'procedural texture, no patient data','frames':records},indent=2),encoding='utf-8')
