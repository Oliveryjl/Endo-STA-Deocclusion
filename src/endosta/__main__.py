import argparse,json,re
from pathlib import Path
import numpy as np
from PIL import Image
from .pipeline import CausalPipeline,HistoryBackend,TeleaBackend
from .synthetic import write_demo


def main():
    parser=argparse.ArgumentParser(description='Endo-STA public orchestration utilities')
    sub=parser.add_subparsers(dest='command',required=True)
    demo=sub.add_parser('demo',help='Generate a non-clinical causal baseline example')
    demo.add_argument('--output',type=Path,required=True)
    demo.add_argument('--frames',type=int,default=14)
    run=sub.add_parser('infer',help='Process ordered RGB frames and external binary masks')
    for name in ['frames','masks','output']:run.add_argument('--'+name,type=Path,required=True)
    run.add_argument('--backend',choices=['history','telea','daevi'],default='history')
    run.add_argument('--window',type=int,default=5)
    run.add_argument('--daevi-root',type=Path);run.add_argument('--checkpoint',type=Path)
    run.add_argument('--device',default='cpu')
    args=parser.parse_args()
    if args.command=='demo':
        write_demo(args.output,args.frames);print(f'Synthetic history-copy demo saved to {args.output}');return
    files=sorted((p for p in args.frames.iterdir() if p.suffix.lower() in ['.png','.jpg','.jpeg']),key=lambda p:[(0,int(t)) if t.isdigit() else (1,t.lower()) for t in re.split(r'(\d+)',p.name)])
    if not files:parser.error('No image frames found')
    if len({p.stem for p in files})!=len(files):parser.error('Duplicate frame stems would collide in output')
    if args.output.exists() and any(args.output.iterdir()):parser.error('Output must be new or empty')
    # Validate the input before creating output or initializing a large backend.
    for p in files:
        if not (args.masks/(p.stem+'.png')).is_file():parser.error(f'Missing PNG mask for {p.name}')
    if args.backend=='daevi':
        if args.daevi_root is None or args.checkpoint is None:parser.error('DAEVI requires --daevi-root and --checkpoint')
        from .daevi import DAEVIBackend
        backend=DAEVIBackend(args.daevi_root,args.checkpoint,args.device)
    else:backend=HistoryBackend() if args.backend=='history' else TeleaBackend()
    pipeline=CausalPipeline(backend,args.window);args.output.mkdir(parents=True,exist_ok=True)
    records=[]
    for i,p in enumerate(files):
        frame=np.asarray(Image.open(p).convert('RGB'))
        mask=np.asarray(Image.open(args.masks/(p.stem+'.png')).convert('L'))
        output,info=pipeline.step(i,frame,mask)
        Image.fromarray(output).save(args.output/(p.stem+'.png'))
        records.append({'file':p.name,**{k:v for k,v in info.items() if k!='expanded_mask'}})
    (args.output/'diagnostics.json').write_text(json.dumps({'backend':args.backend,'frames':records},indent=2),encoding='utf-8')
    print(f'Processed {len(files)} frames with explicit backend: {args.backend}')


if __name__=='__main__': main()
