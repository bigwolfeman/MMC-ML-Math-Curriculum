# Trace Diversity Audit

Generated: 2026-07-04T03:22:25.739797+00:00
Stages audited: 82
Samples: 16400
Stages with warnings: 80

## Worst Warnings

| Stage | Samples | Q Frames | Trace Sigs | Branch Sigs | Top Q | Top Trace | Warnings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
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
| 9.2 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50% |
| 10.9 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50% |
| 19.17 | 200 | 2 | 3 | 3 | 52% | 48% | low_question_frames=2, low_trace_signatures=3, low_branch_signatures=3, top_question=52%, top_trace=48% |
| 10.7 | 200 | 9 | 1 | 2 | 28% | 100% | low_trace_signatures=1, low_branch_signatures=2, top_trace=100%, top_branch=76% |
| 9.1 | 200 | 2 | 2 | 6 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, top_question=50%, top_trace=50% |
| 10.5 | 200 | 2 | 2 | 4 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, top_question=50%, top_trace=50% |
| 19.4 | 200 | 3 | 4 | 2 | 38% | 30% | low_question_frames=3, low_branch_signatures=2, top_question=38%, top_branch=74% |
| 19.18 | 200 | 3 | 4 | 2 | 36% | 30% | low_question_frames=3, low_branch_signatures=2, top_question=36%, top_branch=74% |
| 19.13 | 200 | 3 | 4 | 2 | 36% | 28% | low_question_frames=3, low_branch_signatures=2, top_question=36%, top_branch=76% |
| 19.3 | 200 | 3 | 4 | 2 | 36% | 27% | low_question_frames=3, low_branch_signatures=2, top_question=36%, top_branch=74% |
| 19.9 | 200 | 3 | 4 | 2 | 38% | 27% | low_question_frames=3, low_branch_signatures=2, top_question=38%, top_branch=78% |
| 19.8 | 200 | 3 | 4 | 4 | 38% | 33% | low_question_frames=3, top_question=38%, top_branch=71% |
| 19.14 | 200 | 3 | 4 | 2 | 34% | 32% | low_question_frames=3, low_branch_signatures=2, top_branch=78% |
| 18.14 | 200 | 3 | 4 | 3 | 40% | 30% | low_question_frames=3, low_branch_signatures=3, top_question=40% |
| 18.16 | 200 | 3 | 4 | 6 | 38% | 30% | low_question_frames=3, top_question=38%, top_branch=73% |
| 19.16 | 200 | 3 | 4 | 3 | 37% | 28% | low_question_frames=3, low_branch_signatures=3, top_question=37% |
| 18.8 | 200 | 3 | 4 | 3 | 37% | 28% | low_question_frames=3, low_branch_signatures=3, top_question=37% |
| 19.12 | 200 | 3 | 4 | 2 | 34% | 28% | low_question_frames=3, low_branch_signatures=2, top_branch=74% |
| 19.6 | 200 | 3 | 8 | 4 | 40% | 28% | low_question_frames=3, top_question=40%, top_branch=71% |
| 11.7 | 200 | 9 | 3 | 4 | 30% | 52% | low_trace_signatures=3, top_trace=52% |
| 19.5 | 200 | 3 | 4 | 4 | 36% | 32% | low_question_frames=3, top_question=36% |
| 20.12 | 200 | 3 | 9 | 16 | 38% | 30% | low_question_frames=3, top_question=38% |
| 18.6 | 200 | 3 | 4 | 6 | 40% | 30% | low_question_frames=3, top_question=40% |
| 19.10 | 200 | 3 | 4 | 7 | 36% | 30% | low_question_frames=3, top_question=36% |
| 18.7 | 200 | 3 | 4 | 6 | 37% | 30% | low_question_frames=3, top_question=37% |
| 20.14 | 200 | 3 | 9 | 17 | 36% | 30% | low_question_frames=3, top_question=36% |
| 18.9 | 200 | 3 | 4 | 13 | 36% | 29% | low_question_frames=3, top_question=36% |
| 19.1 | 200 | 3 | 4 | 4 | 34% | 28% | low_question_frames=3, top_branch=74% |
| 20.4 | 200 | 3 | 9 | 14 | 37% | 28% | low_question_frames=3, top_question=37% |
| 18.2 | 200 | 3 | 4 | 8 | 38% | 28% | low_question_frames=3, top_question=38% |
| 20.15 | 200 | 3 | 4 | 8 | 38% | 28% | low_question_frames=3, top_question=38% |
| 20.9 | 200 | 3 | 9 | 14 | 38% | 28% | low_question_frames=3, top_question=38% |
| 18.10 | 200 | 3 | 4 | 9 | 38% | 28% | low_question_frames=3, top_question=38% |
| 19.15 | 200 | 3 | 4 | 10 | 40% | 28% | low_question_frames=3, top_question=40% |
| 20.13 | 200 | 3 | 8 | 9 | 38% | 28% | low_question_frames=3, top_question=38% |
| 18.5 | 200 | 3 | 4 | 6 | 38% | 27% | low_question_frames=3, top_question=38% |
| 19.7 | 200 | 3 | 4 | 4 | 38% | 27% | low_question_frames=3, top_question=38% |
| 20.1 | 200 | 3 | 9 | 12 | 36% | 27% | low_question_frames=3, top_question=36% |
| 18.4 | 200 | 3 | 8 | 4 | 40% | 26% | low_question_frames=3, top_question=40% |
| 18.1 | 200 | 3 | 4 | 6 | 38% | 26% | low_question_frames=3, top_question=38% |
| 20.10 | 200 | 3 | 9 | 13 | 37% | 26% | low_question_frames=3, top_question=37% |
| 18.12 | 200 | 3 | 8 | 6 | 38% | 25% | low_question_frames=3, top_question=38% |
| 20.11 | 200 | 3 | 9 | 15 | 41% | 23% | low_question_frames=3, top_question=41% |
| 20.2 | 200 | 3 | 9 | 14 | 38% | 22% | low_question_frames=3, top_question=38% |
| 20.8 | 200 | 3 | 9 | 14 | 39% | 22% | low_question_frames=3, top_question=39% |
| 20.3 | 200 | 3 | 9 | 15 | 38% | 21% | low_question_frames=3, top_question=38% |
| 20.5 | 200 | 3 | 15 | 9 | 36% | 16% | low_question_frames=3, top_question=36% |
| 19.2 | 200 | 3 | 4 | 4 | 34% | 31% | low_question_frames=3 |
| 18.13 | 200 | 3 | 4 | 4 | 35% | 30% | low_question_frames=3 |
| 18.11 | 200 | 3 | 7 | 5 | 34% | 27% | low_question_frames=3 |
| 20.7 | 200 | 3 | 8 | 15 | 34% | 27% | low_question_frames=3 |
| 18.15 | 200 | 3 | 4 | 17 | 35% | 26% | low_question_frames=3 |
| 19.11 | 200 | 3 | 7 | 6 | 34% | 26% | low_question_frames=3 |
| 9.5 | 200 | 4 | 4 | 8 | 25% | 25% | low_question_frames=4 |
| 9.9 | 200 | 4 | 4 | 6 | 25% | 25% | low_question_frames=4 |
| 10.2 | 200 | 4 | 4 | 12 | 25% | 25% | low_question_frames=4 |
| 10.6 | 200 | 4 | 4 | 8 | 25% | 25% | low_question_frames=4 |
| 11.1 | 200 | 4 | 4 | 4 | 25% | 25% | low_question_frames=4 |
| 11.2 | 200 | 4 | 4 | 4 | 25% | 25% | low_question_frames=4 |
| 11.9 | 200 | 4 | 4 | 6 | 25% | 25% | low_question_frames=4 |
| 11.10 | 200 | 4 | 4 | 8 | 25% | 25% | low_question_frames=4 |
| 11.13 | 200 | 4 | 4 | 6 | 25% | 25% | low_question_frames=4 |
| 20.6 | 200 | 3 | 9 | 10 | 34% | 24% | low_question_frames=3 |
| 18.3 | 200 | 5 | 12 | 11 | 34% | 15% | low_question_frames=5 |
| 11.6 | 200 | 12 | 16 | 4 | 12% | 12% | top_branch=62% |
| 11.4 | 200 | 15 | 46 | 4 | 12% | 6% | top_branch=82% |

## Cleanest Stages

| Stage | Samples | Q Frames | Trace Sigs | Branch Sigs | Top Trace |
| --- | ---: | ---: | ---: | ---: | ---: |
| 11.14 | 200 | 14 | 7 | 6 | 14% |
| 11.5 | 200 | 16 | 4 | 4 | 28% |
