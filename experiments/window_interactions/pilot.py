"""Validate numerical resolution on matched pilot pairs and estimate shard runtime."""
import argparse
import json
from pathlib import Path

from analyze import DELTA, digest, extract, load
from prepare import DESIGN, HERE, ROOT

def inputs():
    files=list(HERE.glob('*.py'))+[HERE/'run.pbs',HERE/'PROTOCOL.txt']
    files.extend(ROOT/'experiments/measurement_validity'/name for name in
                 ('protocol.py','run.py','verify.py','engine.py'))
    files.extend([ROOT/'experiments/measurement_confirmation/variants.py',
                  ROOT/'third_party/information-horizon/llava/model/language_model/modeling_llama_self.py'])
    files.append(ROOT/'experiments/textvqa200/gpu_guard.py')
    manifests=[DESIGN/f'{name}.json' for name in ['pilot','precision']+[f'main-{i:02}' for i in range(20)]]
    return {str(p.relative_to(ROOT)):digest(p) for p in files+manifests}


def evaluate(run):
    outputs={}
    for profile,folder,precision,backend in [('pilot','results','fp16','flash_attention_2'),
                                            ('precision','eager16','fp16','eager'),
                                            ('precision','eager32','fp32','eager')]:
        m,units,cfg=load(run/folder,DESIGN/f'{profile}.json',profile)
        assert cfg['dtype']==precision and cfg['backend']==backend
        outputs[folder]={(r['image'],r['layer'],r['repeat']):float(r['excess']) for r in extract(m,units)
                         if r['kind']=='uniform' and r['size']==2 and r['metric']=='weighted_mass'}
    assert outputs['eager16'].keys()==outputs['eager32'].keys() and len(outputs['eager32'])==8
    errors=[dict(image=k[0],layer=k[1],repeat=k[2],
                 flash16=outputs['results'][k],eager16=v,eager32=outputs['eager32'][k])
            for k,v in outputs['eager16'].items()]
    max_error=max(abs(r[a]-r[b]) for r in errors for a,b in
                  [('flash16','eager16'),('eager16','eager32'),('flash16','eager32')])
    timings={k:0. for k in ('teacher_seconds','variant_seconds','generation_seconds')}
    counts=variants=0
    for line in (run/'results/conditions.jsonl').open():
        row=json.loads(line)
        counts+=1
        variants+=len(row['answer_variants'])
        for k in timings:
            timings[k]+=row[k]
    checks=json.loads((run/'results/validations.json').read_text())
    upstream=[c for unit in checks for c in unit['checks'] if c['check'].startswith('upstream_window_')]
    assert len(upstream)==16
    estimates={}
    for p in sorted(DESIGN.glob('main-*.json')):
        m=json.loads(p.read_text())
        work=passes=0
        for e in m['examples']:
            for l in m['layers']:
                n=len(e['context_retained_sets'] if l in m['context_layers'] else e['retained_sets'])
                work+=n
                passes+=n*len(e['answer_variants'])
        estimates[p.stem]=dict(conditions=work,variant_passes=passes,
            estimated_seconds=(timings['teacher_seconds']+timings['generation_seconds'])*work/counts+
                              timings['variant_seconds']*passes/variants)
    frozen=json.loads((run/'source-hashes.json').read_text())
    if inputs()!=frozen:
        raise ValueError('Study inputs changed during pilot')
    # One half of the predeclared scientific margin is reserved for precision sensitivity.
    report=dict(resolution_passed=max_error<DELTA/2,threshold=DELTA,
                max_observed_pair_discrepancy=max_error,matched_interactions=errors,
                pilot_timings=timings,upstream_prefill_checks=upstream,main_shards=estimates,
                source_hashes=frozen)
    (run/'pilot-report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def main():
    p=argparse.ArgumentParser()
    p.add_argument('run',type=Path)
    p.add_argument('--snapshot',action='store_true')
    p.add_argument('--shard')
    a=p.parse_args()
    if a.snapshot:
        (a.run/'source-hashes.json').write_text(json.dumps(inputs(),indent=2)+'\n')
        return
    if a.shard:
        report=json.loads((a.run/'pilot-report.json').read_text())
        if report['source_hashes']!=inputs():
            raise ValueError('Pilot and main inputs differ')
    else:
        report=evaluate(a.run)
    if not report['resolution_passed']:
        raise ValueError('Pilot discrepancy exceeds half the one-point margin; review pilot before main')


if __name__=='__main__':
    main()
