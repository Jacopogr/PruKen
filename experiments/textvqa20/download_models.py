"""Download pinned full precision model files using only Python's standard library."""
import concurrent.futures
import json
from pathlib import Path
import urllib.request

root = Path(__file__).resolve().parents[2]
records = {}
for repo, revision in [('liuhaotian/llava-v1.5-7b', '4481d270cc22fd5c4d1bb5df129622006ccd9234'),
                       ('openai/clip-vit-large-patch14-336', 'ce19dc912ca5cd21c8a653c79e251e808ccabcd1')]:
    with urllib.request.urlopen(f'https://huggingface.co/api/models/{repo}/revision/{revision}', timeout=60) as r:
        info = json.load(r)
    sha = info['sha']
    path = root/'artifacts/models'/repo.split('/')[-1]/sha
    path.mkdir(parents=True, exist_ok=True)
    names = [x['rfilename'] for x in info['siblings']]
    # Prefer original PyTorch .bin files; avoid duplicate safetensors/TF/Flax weights.
    names = [n for n in names if '/' not in n and (n.endswith(('.json','.model','.txt')) or n=='README.md' or (n.startswith('pytorch_model') and n.endswith('.bin')))]
    def download(name):
        target = path/name
        if target.exists(): return
        partial = target.with_suffix(target.suffix+'.partial')
        urllib.request.urlretrieve(f'https://huggingface.co/{repo}/resolve/{sha}/{name}', partial)
        partial.rename(target)
        print(repo, name, target.stat().st_size, flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(download, names))
    records[repo] = dict(revision=sha, path=str(path))
(root/'artifacts/models.json').write_text(json.dumps(records, indent=2))
