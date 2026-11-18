"""CPU-only prompt, reference, image and disjointness checks before submission."""
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
os.environ['CUDA_VISIBLE_DEVICES']=''
sys.path.insert(0,str(ROOT/'third_party/information-horizon'))


def main():
    from transformers import AutoTokenizer
    from llava.mm_utils import tokenizer_image_token
    from llava.conversation import conv_templates
    from llava.constants import IMAGE_TOKEN_INDEX
    from PIL import Image
    models=json.loads((ROOT/'artifacts/models.json').read_text())
    tokenizer=AutoTokenizer.from_pretrained(models['liuhaotian/llava-v1.5-7b']['path'],use_fast=False)
    here=Path(__file__).resolve().parent
    m=json.loads((here/'input500.json').read_text())
    small=json.loads((here/'input200.json').read_text())
    assert small['examples']==m['examples'][:200]
    assert len({e['image_id'] for e in m['examples']})==500
    assert not set(m['excluded_images']) & {e['image_id'] for e in m['examples']}
    for e in m['examples']:
        path=ROOT/e['image_path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==e['image_sha256']
        with Image.open(path) as im:im.verify()
        conv=conv_templates['vicuna_v1'].copy()
        conv.append_message(conv.roles[0],'<image>\n'+e['prompt']);conv.append_message(conv.roles[1],None)
        prompt=conv.get_prompt();ids=tokenizer_image_token(prompt,tokenizer)
        assert [i for i,t in enumerate(ids) if t==IMAGE_TOKEN_INDEX]==[35]
        question=e['prompt'].split('\n')[0]
        prefix=prompt[:prompt.index('<image>\n')+len('<image>\n')]
        a=tokenizer_image_token(prefix,tokenizer);b=tokenizer_image_token(prefix+question,tokenizer)
        assert ids[:len(a)]==a and ids[:len(b)]==b
        assert ''.join(tokenizer.decode(ids[len(a):len(b)]).split())==''.join(question.split())
        assert tokenizer.encode(e['target_answer'],add_special_tokens=False)==e['reference_token_ids']
        for v in e['answer_variants']:
            assert tokenizer.encode(v['text'],add_special_tokens=False)+[tokenizer.eos_token_id]==v['token_ids']
            assert len(ids)+575+len(v['token_ids'])<2048
    report=dict(status='passed',images=500,unique_images=500,nested_fallback=200,visual_offset=35,
        checks='Image hashes/decode, disjointness, question-query token spans, exact reference/variant tokenization, EOS and context length; no model inference',
        input500_sha256=hashlib.sha256((here/'input500.json').read_bytes()).hexdigest(),
        input200_sha256=hashlib.sha256((here/'input200.json').read_bytes()).hexdigest())
    (here/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
