# Trace Diversity Audit

Generated: 2026-07-04T04:23:56.164573+00:00
Stages audited: 181
Samples: 36200
Stages with warnings: 139

## Worst Warnings

| Stage | Samples | Q Frames | Trace Sigs | Branch Sigs | Top Q | Top Trace | Warnings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 12.8 | 200 | 3 | 2 | 1 | 36% | 50% | low_question_frames=3, low_trace_signatures=2, low_branch_signatures=1, top_question=36%, top_trace=50%, top_branch=100%, strategy_leak=400 |
| 12.6 | 200 | 3 | 2 | 2 | 37% | 81% | low_question_frames=3, low_trace_signatures=2, low_branch_signatures=2, top_question=37%, top_trace=81%, strategy_leak=400 |
| 9.8 | 200 | 1 | 2 | 1 | 100% | 66% | low_question_frames=1, low_trace_signatures=2, low_branch_signatures=1, top_question=100%, top_trace=66%, top_branch=100% |
| 9.3 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50%, top_branch=92% |
| 9.4 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50%, top_branch=92% |
| 9.7 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50%, top_branch=96% |
| 10.1 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50%, top_branch=92% |
| 10.3 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50%, top_branch=90% |
| 11.3 | 200 | 2 | 2 | 1 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=1, top_question=50%, top_trace=50%, top_branch=100% |
| 11.8 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50%, top_branch=64% |
| 11.11 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50%, top_branch=88% |
| 11.12 | 200 | 2 | 2 | 1 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=1, top_question=50%, top_trace=50%, top_branch=100% |
| 11.15 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50%, top_branch=64% |
| 9.6 | 200 | 1 | 1 | 3 | 100% | 100% | low_question_frames=1, low_trace_signatures=1, low_branch_signatures=3, top_question=100%, top_trace=100% |
| 10.4 | 200 | 1 | 1 | 3 | 100% | 100% | low_question_frames=1, low_trace_signatures=1, low_branch_signatures=3, top_question=100%, top_trace=100% |
| 10.8 | 200 | 1 | 1 | 2 | 100% | 100% | low_question_frames=1, low_trace_signatures=1, low_branch_signatures=2, top_question=100%, top_trace=100% |
| 12.13 | 200 | 3 | 1 | 4 | 36% | 100% | low_question_frames=3, low_trace_signatures=1, top_question=36%, top_trace=100%, strategy_leak=400 |
| 12.15 | 200 | 3 | 1 | 11 | 36% | 100% | low_question_frames=3, low_trace_signatures=1, top_question=36%, top_trace=100%, strategy_leak=400 |
| 12.16 | 200 | 3 | 1 | 12 | 39% | 100% | low_question_frames=3, low_trace_signatures=1, top_question=39%, top_trace=100%, strategy_leak=400 |
| 6.2.1 | 200 | 4 | 3 | 2 | 26% | 80% | low_question_frames=4, low_trace_signatures=3, low_branch_signatures=2, top_trace=80%, top_branch=80% |
| 6.10.5 | 200 | 1 | 2 | 2 | 100% | 78% | low_question_frames=1, low_trace_signatures=2, low_branch_signatures=2, top_question=100%, top_trace=78% |
| 12.11 | 200 | 3 | 3 | 8 | 40% | 58% | low_question_frames=3, low_trace_signatures=3, top_question=40%, top_trace=58%, strategy_leak=400 |
| 6.9.4 | 200 | 4 | 2 | 2 | 31% | 54% | low_question_frames=4, low_trace_signatures=2, low_branch_signatures=2, top_trace=54%, top_branch=88% |
| 9.2 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50% |
| 10.9 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50% |
| 12.10 | 200 | 3 | 14 | 4 | 36% | 46% | low_question_frames=3, top_question=36%, top_trace=46%, top_branch=72%, strategy_leak=400 |
| 6.5.1 | 200 | 5 | 8 | 2 | 41% | 41% | low_question_frames=5, low_branch_signatures=2, top_question=41%, top_trace=41%, top_branch=74% |
| 6.2.4 | 200 | 3 | 3 | 1 | 36% | 36% | low_question_frames=3, low_trace_signatures=3, low_branch_signatures=1, top_question=36%, top_branch=100% |
| 12.12 | 200 | 3 | 1 | 13 | 34% | 100% | low_question_frames=3, low_trace_signatures=1, top_trace=100%, strategy_leak=400 |
| 6.10.1 | 200 | 4 | 1 | 3 | 27% | 100% | low_question_frames=4, low_trace_signatures=1, low_branch_signatures=3, top_trace=100% |
| 10.7 | 200 | 9 | 1 | 2 | 28% | 100% | low_trace_signatures=1, low_branch_signatures=2, top_trace=100%, top_branch=76% |
| 6.15.2 | 200 | 8 | 3 | 1 | 27% | 78% | low_trace_signatures=3, low_branch_signatures=1, top_trace=78%, top_branch=100% |
| 6.15.4 | 200 | 16 | 3 | 1 | 16% | 71% | low_trace_signatures=3, low_branch_signatures=1, top_trace=71%, top_branch=100% |
| 6.9.3 | 200 | 2 | 3 | 4 | 56% | 56% | low_question_frames=2, low_trace_signatures=3, top_question=56%, top_trace=56% |
| 6.8.1 | 200 | 5 | 5 | 5 | 51% | 51% | low_question_frames=5, top_question=51%, top_trace=51%, top_branch=69% |
| 9.1 | 200 | 2 | 2 | 6 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, top_question=50%, top_trace=50% |
| 10.5 | 200 | 2 | 2 | 4 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, top_question=50%, top_trace=50% |
| 12.4 | 200 | 6 | 2 | 7 | 20% | 50% | low_question_frames=6, low_trace_signatures=2, top_trace=50%, strategy_leak=400 |
| 8.2 | 200 | 6 | 4 | 2 | 20% | 50% | low_question_frames=6, low_branch_signatures=2, top_trace=50%, top_branch=71% |
| 6.5.5 | 200 | 5 | 8 | 1 | 40% | 40% | low_question_frames=5, low_branch_signatures=1, top_question=40%, top_branch=100% |
| 12.9 | 200 | 3 | 4 | 4 | 40% | 38% | low_question_frames=3, top_question=40%, top_branch=72%, strategy_leak=400 |
| 6.2.2 | 200 | 3 | 14 | 2 | 36% | 24% | low_question_frames=3, low_branch_signatures=2, top_question=36%, top_branch=66% |
| 6.5.2 | 200 | 5 | 32 | 2 | 38% | 16% | low_question_frames=5, low_branch_signatures=2, top_question=38%, top_branch=62% |
| 6.3.2 | 200 | 4 | 1 | 4 | 27% | 100% | low_question_frames=4, low_trace_signatures=1, top_trace=100% |
| 6.11.2 | 200 | 8 | 2 | 3 | 26% | 83% | low_trace_signatures=2, low_branch_signatures=3, top_trace=83% |
| 8.3 | 200 | 6 | 2 | 6 | 21% | 50% | low_question_frames=6, low_trace_signatures=2, top_trace=50% |
| 8.7 | 200 | 6 | 2 | 5 | 21% | 50% | low_question_frames=6, low_trace_signatures=2, top_trace=50% |
| 6.12.2 | 200 | 6 | 10 | 5 | 44% | 44% | low_question_frames=6, top_question=44%, top_trace=44% |
| 8.5 | 200 | 3 | 15 | 5 | 36% | 44% | low_question_frames=3, top_question=36%, top_trace=44% |
| 6.9.1 | 200 | 4 | 5 | 6 | 42% | 42% | low_question_frames=4, top_question=42%, top_trace=42% |
| 6.9.2 | 200 | 3 | 3 | 4 | 40% | 40% | low_question_frames=3, low_trace_signatures=3, top_question=40% |
| 6.3.5 | 200 | 12 | 3 | 2 | 11% | 38% | low_trace_signatures=3, low_branch_signatures=2, top_branch=74% |
| 6.10.2 | 200 | 3 | 3 | 5 | 36% | 36% | low_question_frames=3, low_trace_signatures=3, top_question=36% |
| 7.7 | 200 | 4 | 6 | 1 | 35% | 35% | low_question_frames=4, low_branch_signatures=1, top_branch=100% |
| 6.15.3 | 200 | 4 | 6 | 3 | 38% | 34% | low_question_frames=4, low_branch_signatures=3, top_question=38% |
| 6.21.2 | 200 | 4 | 8 | 2 | 46% | 30% | low_question_frames=4, low_branch_signatures=2, top_question=46% |
| 6.11.3 | 200 | 4 | 6 | 5 | 36% | 28% | low_question_frames=4, top_question=36%, top_branch=66% |
| 7.5 | 200 | 8 | 10 | 2 | 40% | 24% | low_branch_signatures=2, top_question=40%, top_branch=86% |
| 6.3.1 | 200 | 6 | 12 | 3 | 20% | 16% | low_question_frames=6, low_branch_signatures=3, top_branch=69% |
| 6.13.1 | 200 | 200 | 200 | 1 | 0% | 0% | low_branch_signatures=1, top_branch=100%, no_edge_tags |
| 6.11.4 | 200 | 4 | 4 | 4 | 32% | 64% | low_question_frames=4, top_trace=64% |
| 6.3.6 | 200 | 8 | 2 | 4 | 18% | 54% | low_trace_signatures=2, top_trace=54% |
| 11.7 | 200 | 9 | 3 | 4 | 30% | 52% | low_trace_signatures=3, top_trace=52% |
| 8.4 | 200 | 58 | 3 | 6 | 18% | 50% | low_trace_signatures=3, top_trace=50% |
| 8.6 | 200 | 5 | 4 | 5 | 34% | 50% | low_question_frames=5, top_trace=50% |
| 8.1 | 200 | 6 | 8 | 4 | 24% | 50% | low_question_frames=6, top_trace=50% |
| 12.5 | 200 | 18 | 9 | 4 | 17% | 41% | top_trace=41%, strategy_leak=400 |
| 5.5.2 | 200 | 4 | 4 | 4 | 37% | 37% | low_question_frames=4, top_question=37% |
| 6.8.2 | 200 | 6 | 8 | 5 | 37% | 37% | low_question_frames=6, top_question=37% |
| 6.22.2 | 200 | 4 | 5 | 5 | 40% | 32% | low_question_frames=4, top_question=40% |
| 5.7.1 | 200 | 5 | 7 | 7 | 37% | 32% | low_question_frames=5, top_question=37% |
| 6.10.4 | 200 | 1 | 6 | 4 | 100% | 32% | low_question_frames=1, top_question=100% |
| 6.4.1 | 200 | 4 | 4 | 2 | 30% | 30% | low_question_frames=4, low_branch_signatures=2 |
| 5.7.2 | 200 | 4 | 6 | 4 | 34% | 29% | low_question_frames=4, top_branch=73% |
| 5.4.2 | 200 | 7 | 12 | 4 | 29% | 28% | low_question_frames=7, top_branch=61% |
| 12.14 | 200 | 3 | 4 | 8 | 34% | 28% | low_question_frames=3, strategy_leak=400 |
| 6.4.2 | 200 | 25 | 38 | 2 | 32% | 28% | low_branch_signatures=2, top_branch=72% |
| 5.8.1 | 200 | 86 | 89 | 3 | 26% | 26% | low_branch_signatures=3, no_edge_tags |
| 6.6.4 | 200 | 14 | 16 | 2 | 21% | 26% | low_branch_signatures=2, top_branch=78% |
| 6.7.1 | 200 | 13 | 13 | 3 | 23% | 23% | low_branch_signatures=3, top_branch=64% |

## Cleanest Stages

| Stage | Samples | Q Frames | Trace Sigs | Branch Sigs | Top Trace |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6.1.3 | 200 | 152 | 182 | 4 | 2% |
| 6.13.4 | 200 | 181 | 149 | 16 | 12% |
| 6.17.3 | 200 | 147 | 149 | 4 | 3% |
| 5.9.4 | 200 | 184 | 142 | 5 | 16% |
| 6.17.1 | 200 | 105 | 122 | 4 | 3% |
| 6.14.1 | 200 | 98 | 117 | 5 | 3% |
| 6.17.2 | 200 | 66 | 117 | 4 | 4% |
| 5.10.2 | 200 | 102 | 110 | 8 | 6% |
| 6.1.2 | 200 | 69 | 104 | 4 | 10% |
| 5.11.1 | 200 | 94 | 102 | 9 | 8% |
| 6.16.2 | 200 | 76 | 95 | 7 | 6% |
| 6.1.1 | 200 | 70 | 93 | 5 | 8% |
| 6.12.5 | 200 | 30 | 68 | 9 | 5% |
| 6.12.1 | 200 | 51 | 65 | 8 | 6% |
| 6.7.4 | 200 | 28 | 62 | 4 | 18% |
| 5.11.2 | 200 | 72 | 57 | 5 | 4% |
| 6.12.4 | 200 | 29 | 56 | 10 | 7% |
| 5.10.1 | 200 | 16 | 53 | 5 | 6% |
| 6.16.1 | 200 | 80 | 50 | 5 | 9% |
| 6.19.2 | 200 | 19 | 49 | 6 | 10% |
| 6.6.2 | 200 | 65 | 38 | 5 | 14% |
| 6.6.1 | 200 | 50 | 37 | 5 | 25% |
| 6.6.3 | 200 | 44 | 36 | 6 | 20% |
| 6.11.1 | 200 | 22 | 26 | 4 | 8% |
| 6.3.4 | 200 | 22 | 25 | 6 | 20% |
| 5.1.1 | 200 | 17 | 23 | 8 | 22% |
| 6.22.1 | 200 | 10 | 23 | 4 | 22% |
| 6.22.3 | 200 | 54 | 20 | 6 | 33% |
| 5.6.1 | 200 | 11 | 19 | 5 | 15% |
| 6.12.3 | 200 | 11 | 19 | 5 | 13% |
