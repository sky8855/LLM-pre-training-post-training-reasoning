# Part II report tables (auto-generated)

## T1  Benchmark results (all four checkpoints, both tasks)

| Benchmark | Checkpoint | pass@1 | pass@2 | pass@4 |
|---|---|---:|---:|---:|
| MATH-500 | original | 71.45% | 79.37% | 86.00% |
| MATH-500 | teacher | 87.50% | 90.60% | 92.60% |
| MATH-500 | sft | 74.30% | 81.97% | 87.80% |
| MATH-500 | opd | 76.50% | 83.63% | 88.40% |
| IFEval | original | 69.59% | 74.61% | 77.63% |
| IFEval | teacher | 83.36% | 85.92% | 87.62% |
| IFEval | sft | 68.25% | 73.72% | 77.63% |
| IFEval | opd | 68.25% | 74.09% | 77.82% |

## T2  Teacher recovery on MATH-500 pass@1

| Adapter | MATH-500 pass@1 | Gain over original | Remaining gap to teacher |
|---|---:|---:|---:|
| original (baseline) | 71.45% | -- | +16.05 pp |
| teacher (upper bound) | 87.50% | +16.05 pp | -- |
| sft | 74.30% | +2.85 pp | +13.20 pp |
| opd | 76.50% | +5.05 pp | +11.00 pp |

**Closer to teacher on MATH-500 pass@1: `opd`.**

## T3  math_by_level across Levels 1-5

| Level | Questions | original | teacher | sft | opd | SFT-OPD gap | sft_wins | opd_wins | ties |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 43 | 94.77% | 97.67% | 97.67% | 97.09% | +0.58 pp | 2 | 2 | 39 |
| 2 | 90 | 84.17% | 97.22% | 87.50% | 89.17% | -1.67 pp | 5 | 11 | 74 |
| 3 | 105 | 82.14% | 92.86% | 82.38% | 85.95% | -3.57 pp | 8 | 18 | 79 |
| 4 | 128 | 71.48% | 89.26% | 75.00% | 78.91% | -3.91 pp | 15 | 25 | 88 |
| 5 | 134 | 47.01% | 71.83% | 50.93% | 51.68% | -0.75 pp | 26 | 30 | 78 |

## T4  ifeval_transitions at the pass@4 threshold

| Adapter | retained | lost | gained | still_failing | Net pass@4 change |
|---|---:|---:|---:|---:|---:|
| sft | 409 | 11 | 11 | 110 | +0 |
| opd | 403 | 17 | 18 | 103 | +1 |

_Remember to fill in the qualitative parts (trajectory IDs, divergence points, inspected responses and constraints) from inspect_trajectory.py._
