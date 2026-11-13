# Downloading data and checkpoints for TextVQA-20

This guide prepares the inputs used by the verified PruKen baseline. Run all
commands **from the repository root**, not from `third_party/information-horizon/`.
Downloading and extracting data does not require a GPU. Run GPU inference through
PBS on an allocated compute node, following the [experiment guide](README.md).

## 1. Check storage and prerequisites

You need Python 3, `curl`, internet access to Hugging Face, Google Drive and
`dl.fbaipublicfiles.com`, and writable storage shared with the compute nodes.
The preparation scripts use only Python's standard library; the inference
virtual environment is not required for these steps.

```bash
set -e
cd /path/to/PruKen
mkdir -p artifacts
df -h .
# On UniTN HPC, check your personal quota as well:
quota -s -f /home --show-mntpoint
```

Allow approximately **40 GiB of free quota** for the checkpoints, archives,
Python environment and working space. The image archive alone is about 6.6 GiB.
Filesystem free space from `df` is not the same as your personal quota.
`artifacts/` is ignored by Git: downloads do not arrive with a clone of the repo.
Use the cluster's permitted download location; do not assume compute nodes have
outbound internet access.

## 2. Download the model and vision encoder

The baseline needs both LLaVA and its separate CLIP vision encoder. The download
script pins the same revisions used in the first experiment:

| Repository | Revision |
|---|---|
| `liuhaotian/llava-v1.5-7b` | `4481d270cc22fd5c4d1bb5df129622006ccd9234` |
| `openai/clip-vit-large-patch14-336` | `ce19dc912ca5cd21c8a653c79e251e808ccabcd1` |

```bash
python3 experiments/textvqa20/download_models.py
```

This downloads the original PyTorch weights and configuration/tokenizer files
under `artifacts/models/`. It writes `artifacts/models.json`, which tells the
runner where to find both models. The script skips completed files; interrupted
`.partial` files are downloaded again on the next invocation, not resumed.
Existing completed files are not automatically checksum-verified.

`models.json` contains absolute local paths. If you move the repository or copy
it to another machine, rerun the script at the new location to regenerate those
paths. Keep the checkpoint directory structure intact.

The checkpoints were publicly downloadable without a token during the baseline
setup. The script does not implement authenticated downloads; investigate an
HTTP 401/403 instead of repeatedly retrying or substituting another checkpoint.
Review the [LLaVA model card](https://huggingface.co/liuhaotian/llava-v1.5-7b)
(Llama 2 Community License) and the
[CLIP model card](https://huggingface.co/openai/clip-vit-large-patch14-336).

## 3. Download the official TextVQA validation annotations and images

The annotations contain the ground-truth answers used for scoring. The archive
contains training and validation images; we extract only the images needed for
the 20-example baseline later.

```bash
curl --fail --location --retry 3 --continue-at - \
  'https://dl.fbaipublicfiles.com/textvqa/data/TextVQA_0.5.1_val.json' \
  --output artifacts/TextVQA_0.5.1_val.json.partial
python3 -m json.tool artifacts/TextVQA_0.5.1_val.json.partial > /dev/null
mv artifacts/TextVQA_0.5.1_val.json.partial artifacts/TextVQA_0.5.1_val.json

curl --fail --location --retry 3 --continue-at - \
  'https://dl.fbaipublicfiles.com/textvqa/images/train_val_images.zip' \
  --output artifacts/train_val_images.zip.partial
python3 -m zipfile -l artifacts/train_val_images.zip.partial > /dev/null
mv artifacts/train_val_images.zip.partial artifacts/train_val_images.zip
```

Skip a download block if its final file already exists and has been validated.
Run the commands in a shell with `set -e`, or stop if any command fails: rename a
`.partial` file only after its validation command succeeds. `--continue-at -`
resumes partial transfers when the server supports byte ranges. Listing the ZIP
checks its directory structure; extraction in step 5 checks the selected entries.

TextVQA is provided under [CC BY 4.0](https://textvqa.org/dataset/).
Credit Singh et al., *Towards VQA Models That Can Read* (2019), when using the data.

## 4. Download the exact LLaVA questions, including OCR text

The scoring annotations alone are **not** the model's input file. Reuse the
prepared OCR prompts distributed with the
[official LLaVA evaluation package](https://github.com/haotian-liu/LLaVA/blob/main/docs/Evaluation.md).

```bash
curl --fail --location --retry 3 \
  'https://drive.google.com/uc?export=download&id=1atZSBBrAX54yYpxtVVW33zFvcnaHeFPy' \
  --output artifacts/eval.zip.partial
python3 -m zipfile -l artifacts/eval.zip.partial > /dev/null
mv artifacts/eval.zip.partial artifacts/eval.zip
```

Google Drive may return an HTML confirmation or quota page instead of a ZIP.
If ZIP validation fails, open the
[official download page](https://drive.google.com/file/d/1atZSBBrAX54yYpxtVVW33zFvcnaHeFPy/view),
download `eval.zip` through the browser, and transfer it to `artifacts/eval.zip`.
Do not rename an HTML response and treat it as the dataset.

Extract only the required question file:

```bash
python3 - <<'PY'
from pathlib import Path
import zipfile

with zipfile.ZipFile('artifacts/eval.zip') as archive:
    data = archive.read('textvqa/llava_textvqa_val_v051_ocr.jsonl')
Path('artifacts/questions.jsonl').write_bytes(data)
print('Saved artifacts/questions.jsonl')
PY
```

Each record contains an image ID, image filename and a three-line prompt:
question, reference OCR tokens, and the short-answer instruction. Keep the text
unchanged. Do not regenerate OCR or build replacement prompts from annotations.

## 5. Recreate and verify the same 20 examples

The selection is the **first 20 records in the official question file's order**.
Before preparation, preserve the repository's reference manifest and verify that
the downloaded question file matches its recorded SHA256:

```bash
cp experiments/textvqa20/subset.json artifacts/reference-subset.json
python3 - <<'PY'
import hashlib
import json
from pathlib import Path

reference = json.loads(Path('artifacts/reference-subset.json').read_text())
actual = hashlib.sha256(Path('artifacts/questions.jsonl').read_bytes()).hexdigest()
assert actual == reference['source_sha256'], 'Question file differs from the baseline'
print('Question-file SHA256 matches the baseline')
PY

python3 experiments/textvqa20/prepare.py

python3 - <<'PY'
import json
from pathlib import Path

reference = json.loads(Path('artifacts/reference-subset.json').read_text())
prepared = json.loads(Path('experiments/textvqa20/subset.json').read_text())
assert prepared == reference, 'IDs, prompts or image hashes differ from the baseline'
rows = Path('artifacts/subset.jsonl').read_text().splitlines()
assert len(rows) == 20
assert all((Path('artifacts/images') / json.loads(row)['image']).is_file() for row in rows)
print('Verified 20 examples, prompts, image hashes and native question IDs')
PY
```

`prepare.py` extracts the selected images to `artifacts/images/`, writes the model
input `artifacts/subset.jsonl`, and regenerates `experiments/textvqa20/subset.json`.
The last check ensures that regenerating the manifest did not silently change
the reference sample. If it fails, investigate before running an experiment.

## 6. Check the resulting layout and run

```text
artifacts/
  models.json
  models/
    llava-v1.5-7b/<revision>/...
    clip-vit-large-patch14-336/<revision>/...
  TextVQA_0.5.1_val.json
  train_val_images.zip
  eval.zip
  questions.jsonl
  subset.jsonl
  images/*.jpg
```

Once the data are ready, install the inference environment and submit the job:

```bash
bash experiments/textvqa20/setup.sh
qsub experiments/textvqa20/baseline.pbs
```

The setup and PBS scripts target the UniTN environment documented in
[README.md](README.md); review module names and PBS resources before using them
on another cluster. The job runs offline against local checkpoints and data.
Do not launch `run.py` directly on the login node.

Keep downloaded weights, images, archives and `.venv/` out of Git. Version the
preparation scripts, reference manifest and experiment documentation instead.
