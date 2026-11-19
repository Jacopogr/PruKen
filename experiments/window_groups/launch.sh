#!/bin/bash
# Submit the window-group main run from the cluster login node, repository root.
#   bash experiments/window_groups/launch.sh <probe_run_dir>          new run, shards/walltime from budget.json
#   bash experiments/window_groups/launch.sh --resume <main_run_dir> <walltime>
# The main run executes the frozen copy in <main_run_dir>/source, not the working tree.
set -euo pipefail
experiment="experiments/window_groups"
if [ "${1:-}" = "--resume" ]; then
  run="$2"; walltime="$3"
  shards=$(.venv/bin/python -c "import json,sys; print(json.load(open(sys.argv[1]))['shards'])" "$run/launch.json")
else
  probe="$1"
  read -r shards walltime fits < <(.venv/bin/python -c "import json,sys; b=json.load(open(sys.argv[1])); print(b['recommended_shards'], b['walltime'], b['fits'])" "$probe/probe/budget.json")
  [ "$fits" = "True" ] || { echo "Budget does not fit the queue limit; raise the shard count by hand." >&2; exit 1; }
  grep -q '"failed": 0' "$probe/probe/summary.json" || { echo "Probe has failed checks; not launching." >&2; exit 1; }
  run="artifacts/window-groups-main-$(date +%Y%m%d-%H%M%S)"
  mkdir "$run" "$run/source"
  cp "$experiment/"*.py "$experiment/"*.pbs "$experiment/"*.sh "$experiment/manifest.json" "$run/source/"
  sha256sum "$run/source/"* > "$run/source-hashes.txt"
  git rev-parse HEAD > "$run/git-head.txt"
  git diff > "$run/source.patch"
  printf '{"shards": %s, "walltime": "%s", "probe": "%s"}\n' "$shards" "$walltime" "$probe" > "$run/launch.json"
fi
for ((shard = 0; shard < shards; shard++)); do
  if [ -f "$run/shard-$shard/complete.json" ]; then echo "shard $shard complete"; continue; fi
  qsub -l walltime="$walltime" -v RUN_DIR="$run",SHARD="$shard",SHARDS="$shards" "$experiment/run.pbs"
done
echo "run directory: $run"
