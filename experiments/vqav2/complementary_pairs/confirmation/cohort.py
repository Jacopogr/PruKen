"""Freeze pairs before downloading; cache loss cannot change cohort membership."""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from freeze import fetch, select, sha


def save(path, obj):
    if path.exists():
        assert json.loads(path.read_text()) == obj
        return
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj,ensure_ascii=False,separators=(",",":"))+"\n")
    tmp.replace(path)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=["freeze","images"])
    stage=parser.parse_args().stage
    plan=HERE/"cohort.json"
    if stage=="freeze":
        pilot=HERE.parent/"input.json"
        reserved={int(e["image_id"].split("_")[-1]) for pair in json.loads(pilot.read_text())["pairs"] for e in pair}
        n=json.loads((HERE/"sizing.json").read_text())["n"]
        manifest=select(n,2026112703,8*n,reserved)
        manifest.update(sizing_sha256=sha(HERE/"sizing.json"),pilot_sha256=sha(pilot))
        save(plan,manifest)
        print("Locked pairs",n,flush=True)
    else:
        manifest=json.loads(plan.read_text())
        entries=[e for pair in manifest["pairs"] for e in pair]
        with ThreadPoolExecutor(max_workers=12) as pool:
            verified=list(pool.map(fetch,entries))
        manifest["pairs"]=[verified[i:i+2] for i in range(0,len(entries),2)]
        save(HERE/"input.json",manifest)
        print("Verified images",len(verified),flush=True)
