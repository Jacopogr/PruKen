"""Inspect PBS GPU visibility and device access without launching GPU kernels."""
import errno
import glob
import json
import os
from pathlib import Path
import subprocess

assert os.environ.get('PBS_JOBID'), 'Run only inside a PBS allocation'
report = dict(host=os.uname().nodename, job=os.environ['PBS_JOBID'],
    environment={k:v for k,v in os.environ.items() if k.startswith(('CUDA_', 'NVIDIA_', 'PBS_GPU'))})
if os.environ.get('PBS_GPUFILE'):
    report['gpu_file'] = Path(os.environ['PBS_GPUFILE']).read_text()
report['nvidia_smi'] = subprocess.check_output(['nvidia-smi'],text=True)
report['gpu_query'] = subprocess.check_output(['nvidia-smi','--query-gpu=index,uuid,pci.bus_id,name,memory.total','--format=csv,noheader,nounits'],text=True)
report['device_access']={}
for path in sorted(glob.glob('/dev/nvidia[0-9]*')):
    try:
        fd=os.open(path,os.O_RDWR); os.close(fd)
        report['device_access'][path]='allowed'
    except OSError as error:
        report['device_access'][path]=errno.errorcode.get(error.errno,str(error.errno))
report['proc_devices']={}
for path in glob.glob('/proc/driver/nvidia/gpus/*/information'):
    try: report['proc_devices'][path]=Path(path).read_text()
    except OSError as error: report['proc_devices'][path]=str(error)
print(json.dumps(report,indent=2),flush=True)
Path(os.environ['GPU_REPORT']).write_text(json.dumps(report,indent=2)+'\n')
