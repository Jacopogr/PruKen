"""Match each target geometry to one disjoint control before running masks."""
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'first_block'))
from design_cases import ROOT, MANIFEST, FULL, digest, freeze, patches, read, subsets

OUT = ROOT/'artifacts/window-prompt-read'
SEED = 2026112101


def control_for(q, target, excluded, width, height):
    # A shared translation preserves every inter-window displacement.
    # Compare positions against the original content within the square padded image.
    scale=max(width,height)
    def content(w):
        y,x=divmod(w,12)
        def overlap(index,extent):
            lo=(1-extent/scale)*6
            return max(0.,min(index+1,12-lo)-max(index,lo))
        return overlap(x,width)*overlap(y,height)
    options=[]
    for dy in range(-11,12):
        for dx in range(-11,12):
            coords=[(w//12+dy,w%12+dx) for w in target]
            if any(not (0<=y<12 and 0<=x<12) for y,x in coords):
                continue
            ws=[12*y+x for y,x in coords]
            if set(ws).isdisjoint(excluded):
                error=sum(abs(content(a)-content(b)) for a,b in zip(target,ws))
                options.append((round(error,10),ws))
    if not options:
        # Reflections preserve distances for groups spanning both sides of the grid.
        for axis in ('x','y','xy'):
            ws=[12*(11-w//12 if 'y' in axis else w//12)+(11-w%12 if 'x' in axis else w%12) for w in target]
            if set(ws).isdisjoint(excluded):
                error=sum(abs(content(a)-content(b)) for a,b in zip(target,ws))
                options.append((round(error,10),ws))
        kind='reflection'
    else:
        kind='translation'
    best=min(err for err,_ in options)
    rng=random.Random(f'{SEED}/{q}/{target}')
    ws=rng.choice([s for err,s in options if err==best])
    return dict(windows=sorted(ws),transform=kind,mean_content_mismatch=best/len(ws))


def main():
    from PIL import Image
    parent=read(HERE.parent/'first_block/selection.json')
    assert digest(MANIFEST)==parent['manifest_sha256']
    examples={e['question_id']:e for e in read(MANIFEST)['examples']}
    cases=[]
    for c in parent['cases']:
        q=c['question']
        with Image.open(ROOT/examples[q]['image_path']) as img:
            width,height=img.size
        for target in c['minimum_sets']:
            control=control_for(q,target,c['parent_group'],width,height)
            cases.append(dict(question=q,image=c['image'],target=target,control=control))
    assert len(cases)==22 and len({c['question'] for c in cases})==7
    freeze(HERE/'selection.json',dict(seed=SEED,examples_sha256=digest(MANIFEST),cases=cases))
    print(len(cases),'sets;',sum(2**len(c['target']) for c in cases),'retention conditions per masked arm')


if __name__=='__main__':
    main()
