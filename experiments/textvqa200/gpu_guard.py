"""Verify exclusive PBS ownership before selecting one H100 and testing CUDA."""
import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess


def select_gpu(resources, gpu_rows, processes):
    """An idle GPU alone is not assignment evidence: require exclusive ownership."""
    place = str(resources.get('place', '')).split(':')
    if not {'excl', 'exclhost'}.intersection(place):
        raise RuntimeError('Exclusive PBS node ownership required: shared GPU isolation is unverified')
    if int(resources.get('ngpus', 0)) != 1:
        raise RuntimeError('Expected an allocation requesting exactly one GPU')
    if processes.strip():
        raise RuntimeError('Existing compute processes on exclusively allocated node; refusing inference')
    for row in gpu_rows.splitlines():
        uuid, name, _ = [x.strip() for x in row.split(',')]
        if 'H100' in name and uuid.startswith('GPU-') and all(c.isalnum() or c=='-' for c in uuid):
            return uuid
    raise RuntimeError('No H100 available in the exclusively allocated node')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--env-file',type=Path,required=True)
    args=parser.parse_args()
    job=os.environ['PBS_JOBID']
    report=dict(job=job,host=os.uname().nodename,
        inherited_cuda_visible_devices=os.environ.get('CUDA_VISIBLE_DEVICES'))
    def save(): args.output.write_text(json.dumps(report,indent=2)+'\n')
    def query(fields,kind='gpu'):
        return subprocess.check_output(['nvidia-smi',f'--query-{kind}={fields}',
                                        '--format=csv,noheader,nounits'],text=True).strip()
    try:
        state=json.loads(subprocess.check_output(['qstat','-f','-F','json',job],text=True))['Jobs'][job]
        if state['job_state'] != 'R': raise RuntimeError('PBS job must be running')
        report['pbs_resources']=state['Resource_List']
        report['exec_vnode']=state['exec_vnode']
        report['visible_gpus']=query('uuid,name,memory.total')
        report['existing_compute_processes']=query('gpu_uuid,pid','compute-apps')
        uuid=select_gpu(report['pbs_resources'],report['visible_gpus'],report['existing_compute_processes'])
        # Exclusive ownership permits selecting one device by UUID; no index guessing.
        os.environ['CUDA_VISIBLE_DEVICES']=uuid
        import torch
        if torch.cuda.device_count()!=1: raise RuntimeError('Expected exactly one CUDA-visible GPU')
        if torch.cuda.get_device_capability(0)[0]!=9: raise RuntimeError('Expected Hopper architecture')
        from flash_attn import flash_attn_func
        q=torch.zeros((1,16,2,64),device='cuda',dtype=torch.float16)
        y=flash_attn_func(q,q,q,causal=True)
        torch.cuda.synchronize()
        if not torch.isfinite(y).all().item(): raise RuntimeError('FlashAttention produced nonfinite output')
        report.update(status='passed',cuda_gpu=torch.cuda.get_device_name(0),
                      torch=torch.__version__,cuda=torch.version.cuda,selected_cuda_visible_devices=uuid)
        save()
        args.env_file.write_text('export CUDA_VISIBLE_DEVICES='+shlex.quote(uuid)+'\n')
    except Exception as error:
        report.update(status='refused',reason=str(error))
        save()
        raise


if __name__=='__main__': main()
