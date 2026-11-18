"""PBS afterok continuation: audited budget first, then submit one main pilot."""
import argparse
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
from check_probe import main as check

ROOT=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser();p.add_argument('probe',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    os.chdir(ROOT);a.output.mkdir(parents=True,exist_ok=False)
    record=dict(controller_job=os.environ.get('PBS_JOBID'),probe=str(a.probe),
        utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='checking')
    def save():(a.output/'submission.json').write_text(json.dumps(record,indent=2)+'\n')
    save()
    try:
        sys.argv=['check_probe.py',str(a.probe),'--output',str(a.output/'readiness.json')];check()
        result=subprocess.run(['qsub','-v','JOINT_PROBE_RUN='+str(a.probe),'experiments/joint_coding/main.pbs'],
                              cwd=ROOT,text=True,capture_output=True,check=True)
        job=result.stdout.strip();assert job and job.split('.')[0].isdigit(),result.stdout
        record.update(status='submitted',main_job=job,qsub_stderr=result.stderr)
        print('Submitted main pilot '+job,flush=True);save()
    except Exception as error:
        record.update(status='failed',reason=repr(error));save();raise


if __name__=='__main__':main()
