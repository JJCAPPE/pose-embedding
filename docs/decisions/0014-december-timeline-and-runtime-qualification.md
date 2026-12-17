# 0014 — Extend campaign calendar bounds, partition GPU evaluation, and qualify SCC kernel 553.197.1

Date: 2026-12-12. Status: **researcher-authorized, result-blind timeline, grouping, and runtime amendment.**

On December 12, 2026, with the novel test split still completely unopened, the
researcher authorized disregarding the elapsed November 29 / December 6 /
December 7–18 calendar cutoffs and completing the full declared v3 study without
reducing any scientific comparison, seed, epoch, corruption condition, or
validation safeguard. Live SCC inspection on December 12–16 also observed an
updated RHEL 8.10 OS image (`4.18.0-553.197.1.el8_10.x86_64`, following an
intermediate `553.193.1` login-node rollout during the December 11–15 cluster
maintenance window, with updated
`libc-2.28.so` and `libm-2.28.so`) and ordinary public L40S queue limits up to
`48:00:00` (`54` L40S GPUs idle
and `1,803.81 GB` project quota remaining).

## Problem

1. **Hardcoded elapsed deadlines and two-job GPU walltime bottleneck:** under
   the November 23/25 conditional forecast (`298` retained attempts), grouping
   post-opening novel extraction, projection, and 180-cell retrieval into two
   L40S allocations required `49h 28m 54s` and `48h 47m 46s` with the mandatory
   25% margin, exceeding the ordinary 48-hour L40S queue limit while missing the
   December 6 23:59 EST cutoff. Only the compressed seven-day November 30–December 6
   window prevented splitting post-opening GPU commands across three or four
   standard L40S allocations. In addition, `protocol_v3_campaign.py` and
   `opening_capacity_v3.py` hardcoded `2026-11-29`, `2026-12-06`, and
   `2026-12-07..2026-12-18`.
2. **Cluster OS patch since November 25:** BU updated the RHEL 8.10 node image
   from kernel `4.18.0-553.184.2.el8_10.x86_64` to
   `4.18.0-553.197.1.el8_10.x86_64` (observed directly on `scc-h30` in startup
   probe `9242623` and on `scc1` on December 16) and updated two system libraries relative to
   accepted CPU `8621649`:

| Component | Accepted 8621649 identity | Candidate 553.197.1 identity | Bytes |
| --- | --- | --- | ---: |
| `runtime.platform` | `Linux-4.18.0-553.184.2.el8_10.x86_64-x86_64-with-glibc2.28` | `Linux-4.18.0-553.197.1.el8_10.x86_64-x86_64-with-glibc2.28` | — |
| `libc` | `867aee8b9dc11ef71edf63c8300105d9e7a2df3ca4235c9528f8685de64161ea` | `d0b0d75395a0bc88265e35ee514f7a331bf64c1348d09215174d9386073d5972` | 2,289,048 |
| `libm` | `073ed2ff274c157a265463b211227835149a973000b86d00303c9a9b6ca22994` | `f426bee68a8587bda8bfa971d5fd9740d72d7f3d8ebeb5cfd44cb395ca798610` | 1,597,240 |

The frozen Python 3.11.15 interpreter
(`572cfa2a8597e2f431c785613539b1d219fa99eecf5ffb5765731a2ebc3e692a`) and all
virtual-environment numerical libraries (`libtorch_cpu`, `openmp`, `numpy_blas`,
`numpy_core`) remain byte-identical.

## Authorized changes

1. **Updated protected calendar bounds with preserved 12-day delivery window:**
   `CapacityReceipt` permits `final_lock_date <= 2026-12-23` and
   `final_lock_date <= novel_completion_date <= 2027-01-05` (completing all
   cluster compute ahead of BU SCC's scheduled January 7, 2027 maintenance).
   Both admission and live opening require confirmed researcher delivery hours
   with at least 25% slack in the immediate 12-day post-compute window
   `[novel_completion_date + 1 day, novel_completion_date + 12 days]` (which
   reduces identically to `2026-12-07..2026-12-18` when
   `novel_completion_date == 2026-12-06`). Retain the historical 14-week fall
   plan structure in `plan/research-plan.v3.json` for tracker continuity.
2. **Four-group post-opening GPU execution within ordinary public L40S limits:**
   partition post-opening novel GPU work (atomic opening, 11 pre-head
   extractions, 10 primary exports, 189 head projections, and 180 retrieval
   evaluations in deterministic `(method, seed, condition)` order) across four
   sequential L40S allocations (`~24.8` hours maximum with the 25% margin,
   comfortably within `36:00:00` ordinary public `l40s` walltime limits),
   followed by the qualified four-part 12-hour CPU report construction and
   independent verification sequence.
3. **Bounded runtime and candidate qualification before admission:** derive an
   exact immutable runtime candidate from accepted CPU `8621649`'s full profile
   (`study-v3/operations/week5-r2-launches/20261114T234754Z/runtime-profile-8621649.json`,
   SHA-256 `f0c6bdad77c9a919c58e3409f1c2a4f1068c35c17a441f3ce263f9306f5bf2ce`)
   substituting only `runtime.platform`, `libc`, and `libm` above while keeping
   Gold 6426Y / Sapphire Rapids, native AVX512, four numerical threads,
   `CUBLAS_WORKSPACE_CONFIG=:4096:8`, interpreter, and package binaries exact.
   Before genuine Week 5 admission:
   - In a CPU allocation on the qualified host, verify three fresh
     initializations per seed `{7, 17, 29}` matching `8621649` exactly, two
     complete 43-panel geometry processes retaining all 430 tensor comparisons
     byte-for-byte, and focused candidate pytest checks (using node-local
     `$TMPDIR` for temporary pytest files so synthetic fixtures do not inflate
     the canonical artifact attempt inventory).
   - In an L40S GPU allocation, pass the bounded 48-sample, all-12-layer
     MotionBERT parity check at unchanged tolerances.
   - Independently review both terminal accounting and output bindings before
     issuing canonical `selection-authorization.v3.json`.

## Unchanged scientific and provenance safeguards

[ADR0012](0012-bounded-validation-scope.md) continues to govern validation and
provenance: preserve frozen producer release
`f101f0e9d9bd64275d2088deab1b0bdcfcc53620`, `execution-r2` protocol
`18f7d17fa81e7ae3a6b1e5deddf42d9eda589d96e5a13968188a8ce275bfb95f`, design lock
`7750452c1110412dc0ccb5fb147018310f056b58d403f7267a7d9fe64bc64744`, and all
accepted historical caches, pilots, corruptions, and timing records with their
original provenance. Bind the candidate validator/CLI commit separately without
rewriting sidecars or relabeling historical outputs. Keep all three recipes,
three paired seeds, physical `P=8, K=4` batches, 20 epochs, 27 clean selection
slots, nine fresh 95,001-row final heads, 180 novel cells, 10,000-replicate
within-action bootstrap, 200 GiB storage reserve, and 25% compute and researcher
slack unchanged.

Governing records: [final v3 plan](../../plan/research-plan.v3.md),
[Week 5 execution](../protocol/week-5-execution.md),
[ADR0011](0011-validator-runtime-correction.md),
[ADR0012](0012-bounded-validation-scope.md), and
[ADR0013](0013-kernel-184-qualification.md).
