# Upstream source

PruKen vendors the official implementation of *When Token Pruning is Worse than
Random: Understanding Visual Token Information in VLLMs* by Yahong Wang et al.

| Field | Value |
| --- | --- |
| Repository | https://github.com/YahongWang1/Information-Horizon |
| Source branch at import | `main` |
| Commit | `75909b2936a13d7214e83514f0bc0cb9cc91139e` |
| Git tree | `3dfca14664f976e8f6606215c07cea1ad278c9a4` |
| Upstream commit date | `2026-05-27T21:33:24+08:00` |
| Import date | 2026-11-13 |
| Destination | `third_party/information-horizon/` |
| Tracked files imported | 140 |
| License | Apache-2.0, see [upstream LICENSE](third_party/information-horizon/LICENSE) |

## Import method

The import copies every tracked file from the commit above, preserving file
contents and executable permissions. Git repository metadata is excluded.
The imported files are tracked directly by PruKen, so a normal clone includes
the source snapshot.

The baseline import makes no modifications to upstream files. The original
README, license, citations, acknowledgments and copyright headers are retained.
Future PruKen changes should be recorded in separate commits, with modification
notices in changed upstream files where required by the upstream license.

[Browse the pinned source](https://github.com/YahongWang1/Information-Horizon/tree/75909b2936a13d7214e83514f0bc0cb9cc91139e)

## Verification scope

Import verification compares all tracked paths, bytes and executable permissions
against the pinned upstream snapshot. It checks source integrity only. Model
inference and dependency compatibility require validation on the project GPU.

## Local baseline adaptation (2026-11-13)

`llava/model/language_model/modeling_llama_self.py` initializes `K = None`
before the optional pruning configuration, allowing full-model inference without
an unbound-local error. The added comment identifies this local modification.
The experiment harness in `experiments/textvqa20/` verifies the existing offset
35 and retained token counts without changing the upstream pruning algorithms.
