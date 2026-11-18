"""Use completed probe timings and exact main pass counts to estimate work."""
import json
from pathlib import Path
import sys


def main(run):
    probe = run / "probe"
    audit = json.loads((probe / "audit.json").read_text())
    assert audit["status"] == "passed" and audit["conditions"] == 832
    manifest = json.loads((run / "manifest.json").read_text())
    probe_manifest = json.loads((run / "probe_manifest.json").read_text())
    assert manifest["examples"][:2] == probe_manifest["examples"]
    counts = {len(row["retained_sets"]) for row in manifest["examples"]}
    assert counts == {208}
    n_conditions = sum(len(e["retained_sets"]) for e in manifest["examples"]) * len(manifest["layers"])
    n_variants = sum(len(e["retained_sets"]) * len(e["answer_variants"]) for e in manifest["examples"]) * len(manifest["layers"])
    base_time, variant_time, probe_variants, probe_conditions = 0.0, 0.0, 0, 0
    for line in (probe / "conditions.jsonl").open():
        row = json.loads(line)
        probe_conditions += 1
        probe_variants += len(row["answer_variants"])
        base_time += row["teacher_seconds"] + row["generation_seconds"]
        variant_time += row["variant_seconds"]
    assert probe_conditions == audit["conditions"]
    # Probe variant time includes additional independent hook validation passes.
    projected = n_conditions * base_time / probe_conditions + n_variants * variant_time / probe_variants
    reserve = 1.5 * projected + 600
    allocation = json.loads((run / "gpu-assignment.json").read_text())
    hours, minutes, seconds = map(int, allocation["pbs_resources"]["walltime"].split(":"))
    wall_seconds = hours * 3600 + minutes * 60 + seconds
    report = {
        "expected_main_conditions": n_conditions, "expected_main_variant_passes": n_variants,
        "probe_conditions": probe_conditions, "probe_variant_passes": probe_variants,
        "projected_main_work_seconds": projected, "with_headroom_seconds": reserve,
        "requested_wall_seconds": wall_seconds, "fits": reserve < wall_seconds,
    }
    (run / "readiness.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)
    if not report["fits"]:
        raise RuntimeError("Probe projection plus headroom exceeds the PBS allocation")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
