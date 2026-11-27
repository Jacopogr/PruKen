"""Freeze all held-out within-image question pairs and a localized OCR subset."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/"third_party/information-horizon/llava/eval"))
from m4c_evaluator import EvalAIAnswerProcessor

PARENT=ROOT/"artifacts/learned-selector/665698.hpc3-head1.unitn.it"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def anchor(gt,words,normalize):
    counts=Counter(normalize(a) for a in gt["answers"])
    answer=min(counts,key=lambda a:(-counts[a],a))
    matches=[w["bounding_box"] for w in words if normalize(w["word"])==answer]
    if not answer or counts[answer]<4 or len(matches)!=1:
        return None
    box=matches[0]
    if box.get("rotation",0)!=0 or min(box["width"],box["height"])<=0:
        return None
    return [box["top_left_x"],box["top_left_y"],box["top_left_x"]+box["width"],box["top_left_y"]+box["height"]]


def freeze():
    prior=HERE.parent/"input.json"
    data=json.loads(prior.read_text())
    excluded=set(data["excluded"])|{e["image_id"] for e in data["examples"]}
    assert len(excluded)==2836
    source=ROOT/"artifacts/questions.jsonl"
    prompts={(r["question_id"],r["text"].splitlines()[0].strip().lower()):r["text"]
             for r in map(json.loads,source.read_text().splitlines())}
    annotations=ROOT/"artifacts/TextVQA_0.5.1_val.json"
    ocr_path=ROOT/"artifacts/TextVQA_Rosetta_OCR_v0.2_val.json"
    ocr={e["image_id"]:e["ocr_info"] for e in json.loads(ocr_path.read_text())["data"]}
    by_image=defaultdict(dict)
    for gt in json.loads(annotations.read_text())["data"]:
        if gt["image_id"] not in excluded:
            by_image[gt["image_id"]].setdefault(gt["question"].strip().lower(),gt)
    dest=ROOT/"artifacts/question-swap/images"
    dest.mkdir(parents=True,exist_ok=True)
    normalize=EvalAIAnswerProcessor()
    pairs=[]
    skips=Counter()
    with ZipFile(ROOT/"artifacts/train_val_images.zip") as z:
        paths={Path(n).name:n for n in z.namelist() if n.endswith(".jpg")}
        for im,questions in sorted(by_image.items()):
            if len(questions)<2:continue
            assert len(questions)==2
            sides=[]
            for text,gt in sorted(questions.items(),key=lambda x:x[1]["question_id"]):
                prompt=prompts.get((im,text))
                if not prompt:break
                assert len(gt["answers"])==10 and "Reference OCR token:" in prompt
                sides.append(dict(question_id=gt["question_id"],image_id=im,prompt=prompt,
                    reference_answers=gt["answers"],anchor=anchor(gt,ocr[im],normalize)))
            if len(sides)!=2 or sides[0]["prompt"].splitlines()[1:]!=sides[1]["prompt"].splitlines()[1:]:
                skips["missing_or_different_ocr"]+=1
                continue
            a,b=[e["anchor"] for e in sides]
            distinct=bool(a and b and (a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1]))
            path=dest/f"{im}.jpg"
            pixels=z.read(paths[path.name])
            if path.exists(): assert path.read_bytes()==pixels
            else: path.write_bytes(pixels)
            for e in sides:
                e.update(image_path=str(path.relative_to(ROOT)),image_sha256=sha(path))
            pairs.append(dict(image=im,distinct_ocr=distinct,sides=sides))
    locked=dict(sources={str(p.relative_to(ROOT)):sha(p) for p in (source,annotations,ocr_path,prior)},
                checkpoints={f"C{s}":sha(PARENT/f"C{s}.pt") for s in (41,42,43)},skips=dict(skips),pairs=pairs)
    out=HERE/"input.json"
    if out.exists(): assert json.loads(out.read_text())==locked
    out.write_text(json.dumps(locked,ensure_ascii=False,indent=1)+"\n")
    print(len(pairs),"paired images;",sum(p["distinct_ocr"] for p in pairs),"with disjoint unique OCR anchors",skips)


if __name__=="__main__":
    freeze()
