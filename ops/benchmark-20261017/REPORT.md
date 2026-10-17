# Career speed and quality results — 17 October 2026

Checkpointed recovery does less repeat work, but this version is not faster for an uninterrupted scan. The quality test found and fixed two defects: missing practical facts in compact handoffs and acceptance of altered completed availability results on resume.

## Measured scanner time

Five runs for each version and scenario; 30 complete command runs. All runs used the same retained 77-board capture and availability fixtures. Each fixture availability response had an injected 25 ms delay. These are controlled replay timings, not live employer-network timings. Startup, input validation, discovery, checks, checkpoint work and output writes are included. Fixture construction, engineering, human review, source collection and publication are outside these timings; their total effort was not measured.

| Version | Continuous median | Interrupted + restart/resume median | Completed checks, continuous | Completed checks, interrupted |
| --- | ---: | ---: | ---: | ---: |
| Original v34 | 2.296 s | 3.356 s | 236 | 356 |
| Released v35 | 2.668 s | 3.046 s | 235 | 235 |
| Corrected candidate | 2.685 s | 3.076 s | 235 | 235 |

Relative to v34, the corrected candidate was **16.9% slower without interruption** and **8.3% faster after the controlled interruption**. Original v34 completed 120 checks before the deliberate stop, then repeated them on restart. The corrected scanner reused those 120 results, completed 235 checks in total, and recorded 239 attempts including four deliberately failed calls. Original v34 recorded 360 attempts and 356 completed checks. One equivalent ATS URL is also consolidated. This is a **33.99% reduction in completed fixture calls in that interruption scenario**, not 34% faster job research.

The reported ranges and every trial are in results.json. The 25 ms delay is an explicit experimental input, not an estimate of real API latency. No overall live speedup, human-time saving, hiring improvement, token saving or monetary saving is established.

## Result quality

All 30 final comparisons preserved board coverage, discovered leads, duplicate groups, per-vacancy availability decisions and retained prior evidence. Checks are compared by UID and canonical ATS identity; different requisitions, outcomes, reasons and evidence remain distinct.

The initial literal comparator flagged reordered checks and one equivalent Broadridge Workday locale/path URL. Diagnosis found the same UID sets and no changed decision. results-initial.json preserves that failed comparison and its timings. PROTOCOL.md records the correction, and an adversarial comparator test verifies that changing a decision, reason or requisition still fails. The full paired timing round was repeated after the correction.

Compact-handoff testing covered **41 retained roles and 615 field checks**. Before the fix, 408 passed and 207 failed. The missing fields were location, employee/contract terms, working arrangement, CEC caveats, final-form caveats and per-role source certainty. Those facts remained in the dashboard; the compact export omitted fields. After the fix, **615/615 checks pass**. This measures field preservation, not a factual-accuracy percentage or a probability of being hired.

The actual scanner command was also tested against an altered completed availability result. Released v35 accepted the altered result; the corrected candidate rejects it before publication. Legitimate resume preserves each original check timestamp. Hashes detect changed retained bytes; they do not independently authenticate a provider.

Existing candidate exclusions, explicit WSP stretches, uncertain employee/NOC conditions, application history and historical documents remain protected by regression checks. No new application PDF was authored, no independent human or visual review is claimed for this benchmark, and no application or employer message was sent. Retained records do not establish current vacancy availability.

## Decision

Keep checkpointing for reliable recovery and retain the integrity/completeness fixes. Do not describe this as a general speed upgrade. The next performance target is checkpoint/input-processing overhead on uninterrupted scans. Actual drafting quality and time per accepted application still need a separately measured session using a current browser handoff and original vacancy/candidate evidence.

## Reproduce

```sh
npm ci --ignore-scripts
npm test
npm run benchmark -- --out work/benchmark/results.json
```

Baseline: 97a7c18dfdd3b9a4b53af404de6d902f7d46b70d. Released v35: b6a8364017a65137e5910474a47836fdda57408e. Exact candidate-file and retained-input hashes are recorded in results.json. Earlier failures are retained in quality-before.json and recovery-before.json.
