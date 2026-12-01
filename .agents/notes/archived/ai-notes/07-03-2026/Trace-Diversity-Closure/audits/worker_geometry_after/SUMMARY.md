# Trace Diversity Audit

Generated: 2026-07-04T03:15:18.376343+00:00
Stages audited: 33
Samples: 6600
Stages with warnings: 31

## Worst Warnings

| Stage | Samples | Q Frames | Trace Sigs | Branch Sigs | Top Q | Top Trace | Warnings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 9.8 | 200 | 1 | 2 | 1 | 100% | 66% | low_question_frames=1, low_trace_signatures=2, low_branch_signatures=1, top_question=100%, top_trace=66%, top_branch=100% |
| 9.2 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50%, strategy_leak=100 |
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
| 10.7 | 200 | 9 | 1 | 2 | 28% | 100% | low_trace_signatures=1, low_branch_signatures=2, top_trace=100%, top_branch=76%, strategy_leak=200 |
| 9.1 | 200 | 2 | 2 | 6 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, top_question=50%, top_trace=50%, strategy_leak=100 |
| 10.9 | 200 | 2 | 2 | 2 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, low_branch_signatures=2, top_question=50%, top_trace=50% |
| 10.5 | 200 | 2 | 2 | 4 | 50% | 50% | low_question_frames=2, low_trace_signatures=2, top_question=50%, top_trace=50% |
| 11.7 | 200 | 9 | 3 | 4 | 30% | 52% | low_trace_signatures=3, top_trace=52% |
| 11.4 | 200 | 15 | 46 | 4 | 12% | 6% | top_branch=82%, strategy_leak=200 |
| 9.5 | 200 | 4 | 4 | 8 | 25% | 25% | low_question_frames=4 |
| 9.9 | 200 | 4 | 4 | 6 | 25% | 25% | low_question_frames=4 |
| 10.2 | 200 | 4 | 4 | 12 | 25% | 25% | low_question_frames=4 |
| 10.6 | 200 | 4 | 4 | 8 | 25% | 25% | low_question_frames=4 |
| 11.1 | 200 | 4 | 4 | 4 | 25% | 25% | low_question_frames=4 |
| 11.2 | 200 | 4 | 4 | 4 | 25% | 25% | low_question_frames=4 |
| 11.9 | 200 | 4 | 4 | 6 | 25% | 25% | low_question_frames=4 |
| 11.10 | 200 | 4 | 4 | 8 | 25% | 25% | low_question_frames=4 |
| 11.13 | 200 | 4 | 4 | 6 | 25% | 25% | low_question_frames=4 |
| 11.6 | 200 | 12 | 16 | 4 | 12% | 12% | top_branch=62% |

## Cleanest Stages

| Stage | Samples | Q Frames | Trace Sigs | Branch Sigs | Top Trace |
| --- | ---: | ---: | ---: | ---: | ---: |
| 11.14 | 200 | 14 | 7 | 6 | 14% |
| 11.5 | 200 | 16 | 4 | 4 | 28% |
