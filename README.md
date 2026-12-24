# ndn-sim equation implementation review bundle

This repository contains the review materials for the ndnADC congestion-control equation implementation in ns-3/ndnSIM. It is a documentation and patch bundle; it does not vendor the full ns-3 source tree.

## Start here

1. Read [the equation-to-code evidence map](docs/ndnadc-equation-evidence.md). It maps each paper equation to implementation locations, run-time evidence, and any approximation or limitation.
2. Read [the implementation overview](docs/ndnadc-implementation.md) for design context.
3. Use [the beginner ndnSIM guide](docs/ndnSIM-from-zero-guide.md) for setup and learning exercises.
4. Read the [equation effects analysis in PDF](docs/ndnadc-equation-effects-analysis.pdf) or [Markdown](docs/ndnadc-equation-effects-analysis.md) for observed controller and BANC behavior, with captured simulator output under [`analysis/raw/`](analysis/raw/README.md).
5. Read the [paper-wide comparison report](docs/paper-wide-comparison.md) or [PDF](docs/paper-wide-comparison.pdf). The raw run output, CSV data, and runner are in [`analysis/paper-wide/`](analysis/paper-wide/) and [`analysis/run_paper_wide.py`](analysis/run_paper_wide.py). The comparison identifies where local outcomes differ from the paper and where paper-specific baselines are unavailable.
6. Review [the captured build log](logs/ndnadc-build-log.txt) and run commands and sample output in the evidence map.

## Source patches

The implementation is distributed across four Git repositories. Each patch is generated against the exact base revision listed in [BASE_REVISIONS.txt](patches/BASE_REVISIONS.txt):

- `patches/ns-3.patch` applies at the ns-3 repository root.
- `patches/ndnSIM.patch` applies at the ndnSIM repository root (`src/ndnSIM` in the ns-3 tree).
- `patches/NFD.patch` applies at the NFD submodule root.
- `patches/ndn-cxx.patch` applies at the ndn-cxx submodule root.

Check out those exact revisions (including the recorded NFD and ndn-cxx submodule revisions), then apply each patch from its corresponding repository root with `git apply --check /path/to/<patch>` followed by `git apply /path/to/<patch>`. Apply the ns-3, ndnSIM, NFD, and ndn-cxx patches to their respective working trees. Keep the submodules checked out at the revisions in the manifest. These patches preserve the changes without copying the entire simulator source into this documentation repository.

## Scope and evidence limits

The evidence map explicitly distinguishes equation implementations, partial implementations, comparison-only formulas, and simulator-specific approximations. The paper-wide comparison finds material differences from the paper's reported outcomes and lists unavailable paper-specific baselines. The generated source patches include the NFD return-value fix needed for the 40-node run; each patch was reverse-checked against the corresponding current working tree.
