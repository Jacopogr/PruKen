"""Verify PBS GPU ownership before testing CUDA on one H100."""
import argparse
import ctypes
import errno
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
from uuid import UUID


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


def scheduler_device_uuid(mask):
    """Resolve CUDA's own ordinal without creating a context or running a kernel."""
    if not mask or not re.fullmatch(r"(?:[0-9]+|GPU-[a-fA-F0-9-]+)", mask):
        raise RuntimeError("Shared node requires a single CUDA device identified by the PBS job environment")
    cuda = ctypes.CDLL("libcuda.so.1")
    device, count = ctypes.c_int(), ctypes.c_int()
    if cuda.cuInit(0) or cuda.cuDeviceGetCount(ctypes.byref(count)) or count.value != 1:
        raise RuntimeError("The PBS CUDA assignment did not resolve to exactly one visible device")
    device_uuid = (ctypes.c_ubyte * 16)()
    if cuda.cuDeviceGet(ctypes.byref(device), 0) or cuda.cuDeviceGetUuid(ctypes.byref(device_uuid), device):
        raise RuntimeError("Could not resolve the PBS-assigned CUDA device UUID")
    return f"GPU-{UUID(bytes=bytes(device_uuid))}"


def select_shared_gpu(resources, gpu_rows, processes, assigned_uuid, gpu_type="H100"):
    if int(resources.get("ngpus", 0)) != 1:
        raise RuntimeError("Expected an allocation requesting exactly one GPU")
    assigned = [line.split(",") for line in gpu_rows.splitlines() if line.split(",", 1)[0].strip() == assigned_uuid]
    if len(assigned) != 1 or gpu_type not in assigned[0][1]:
        raise RuntimeError(f"PBS-assigned device is not a visible {gpu_type}")
    if any(line.split(",", 1)[0].strip() == assigned_uuid for line in processes.splitlines()):
        raise RuntimeError("PBS-assigned device already has a compute process")
    return assigned_uuid


def isolated_device_uuid(job, report):
    """Accept isolation only with a job cgroup and denied access to other known GPUs."""
    # A single device reported by nvidia-smi is insufficient: the driver's
    # inventory can disagree with PBS, as observed on g05-n02.
    cgroup = Path("/proc/self/cgroup").read_text()
    job_number = job.split(".", 1)[0]
    job_cgroup = re.search(rf"/jobs/{re.escape(job_number)}(?:[./]|$)", cgroup)
    report["job_cgroup_detected"] = bool(job_cgroup)
    if not job_cgroup:
        raise RuntimeError("No PBS job cgroup is visible to verify GPU device isolation")

    access = {}
    for path in Path("/proc/driver/nvidia/gpus").glob("*/information"):
        fields = dict(line.split(":", 1) for line in path.read_text().splitlines() if ":" in line)
        uuid = fields["GPU UUID"].strip()
        minor = int(fields["Device Minor"].strip())
        try:
            fd = os.open(f"/dev/nvidia{minor}", os.O_RDWR | os.O_CLOEXEC)
        except OSError as error:
            access[uuid] = errno.errorcode.get(error.errno, str(error.errno))
        else:
            os.close(fd)
            access[uuid] = "allowed"
    report["device_access"] = access
    allowed = [uuid for uuid, status in access.items() if status == "allowed"]
    denied = [uuid for uuid, status in access.items() if status in ("EPERM", "EACCES")]
    if len(allowed) != 1 or not denied or 1 + len(denied) != len(access):
        raise RuntimeError("Shared allocation has neither a PBS CUDA device assignment nor verifiable isolation to one GPU")
    return allowed[0]


def single_gpu_vnode_uuid(state, gpu_rows, gpu_type):
    """Verify the only GPU on a vnode with one scheduler GPU slot."""
    allocation = re.fullmatch(r"\(([^():+]+):([^()]+)\)", state["exec_vnode"])
    if not allocation or "ngpus=1" not in allocation[2].split(":"):
        raise RuntimeError("Expected a single PBS vnode allocating one GPU")
    node = allocation[1]
    node_data = json.loads(subprocess.check_output(["pbsnodes", "-F", "json", node], text=True))["nodes"][node]
    available = node_data["resources_available"]
    if int(available.get("ngpus", 0)) != 1 or available.get("gpu_type") != gpu_type:
        raise RuntimeError(f"PBS vnode is not configured with exactly one {gpu_type}")
    if int(node_data["resources_assigned"].get("ngpus", 0)) != 1:
        raise RuntimeError("PBS GPU accounting does not match the live allocation")
    devices = gpu_rows.splitlines()
    if len(devices) != 1:
        raise RuntimeError("Driver inventory does not match the single-GPU allocation")
    uuid = devices[0].split(",", 1)[0].strip()
    if not re.fullmatch(r"GPU-[a-fA-F0-9-]+", uuid):
        raise RuntimeError("Could not identify the allocated GPU by UUID")
    return uuid


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--env-file',type=Path,required=True)
    parser.add_argument('--gpu-type', choices=['H100', 'V100'], default='H100')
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
        place = report['pbs_resources'].get('place', '').split(':')
        if 'shared' in place:
            mask = report['inherited_cuda_visible_devices']
            if mask is None and args.gpu_type == 'V100':
                report['assignment_method'] = 'single_gpu_vnode'
                assigned_uuid = single_gpu_vnode_uuid(state, report['visible_gpus'], args.gpu_type)
            elif mask is None:
                report['assignment_method'] = 'pbs_cgroup_device_isolation'
                assigned_uuid = isolated_device_uuid(job, report)
            else:
                report['assignment_method'] = 'inherited_cuda_visible_devices'
                assigned_uuid = scheduler_device_uuid(mask)
            report['scheduler_device_uuid'] = assigned_uuid
            uuid = select_shared_gpu(report['pbs_resources'], report['visible_gpus'],
                                     report['existing_compute_processes'], assigned_uuid, args.gpu_type)
        else:
            if args.gpu_type != 'H100':
                raise RuntimeError("The V100 fallback requires shared placement")
            uuid=select_gpu(report['pbs_resources'],report['visible_gpus'],report['existing_compute_processes'])
        os.environ['CUDA_VISIBLE_DEVICES']=uuid
        import torch
        if torch.cuda.device_count()!=1: raise RuntimeError('Expected exactly one CUDA-visible GPU')
        if args.gpu_type == 'H100':
            if torch.cuda.get_device_capability(0)[0] != 9:
                raise RuntimeError('Expected Hopper architecture')
            from flash_attn import flash_attn_func
            q = torch.zeros((1, 16, 2, 64), device='cuda', dtype=torch.float16)
            y = flash_attn_func(q, q, q, causal=True)
            report['tested_backend'] = 'flash_attention_2'
        else:
            if torch.cuda.get_device_capability(0) != (7, 0):
                raise RuntimeError('Expected V100 compute capability 7.0')
            q = torch.ones((16, 64), device='cuda', dtype=torch.float16)
            y = torch.softmax(q @ q.T / 8, dim=-1) @ q
            report['tested_backend'] = 'eager'
        torch.cuda.synchronize()
        if not torch.isfinite(y).all().item(): raise RuntimeError('CUDA attention test produced nonfinite output')
        report.update(status='passed',cuda_gpu=torch.cuda.get_device_name(0),
                      torch=torch.__version__,cuda=torch.version.cuda,selected_cuda_visible_devices=uuid)
        save()
        args.env_file.write_text('export CUDA_VISIBLE_DEVICES='+shlex.quote(uuid)+'\n')
    except Exception as error:
        report.update(status='refused',reason=str(error))
        save()
        raise


if __name__=='__main__': main()
