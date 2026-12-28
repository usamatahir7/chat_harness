# Eval report

## Runs passed by behaviour: all scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 39% (35/90) | 96% (86/90) | 84% (21/25) | 98% (88/90) | 36% (32/90) |
| harness | 99% (89/90) | 100% (90/90) | 100% (25/25) | 100% (90/90) | 99% (89/90) |
| harness-code_answers | 100% (90/90) | 100% (90/90) | 100% (25/25) | 98% (88/90) | 98% (88/90) |
| harness-state | 100% (90/90) | 94% (85/90) | 96% (24/25) | 100% (90/90) | 94% (85/90) |

## Runs passed by behaviour: dev scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 36% (25/70) | 94% (66/70) | 85% (17/20) | 100% (70/70) | 34% (24/70) |
| harness | 99% (69/70) | 100% (70/70) | 100% (20/20) | 100% (70/70) | 99% (69/70) |
| harness-code_answers | 100% (70/70) | 100% (70/70) | 100% (20/20) | 97% (68/70) | 97% (68/70) |
| harness-state | 100% (70/70) | 94% (66/70) | 100% (20/20) | 100% (70/70) | 94% (66/70) |

## Runs passed by behaviour: held-out scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 50% (10/20) | 100% (20/20) | 80% (4/5) | 90% (18/20) | 40% (8/20) |
| harness | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |
| harness-code_answers | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |
| harness-state | 100% (20/20) | 95% (19/20) | 80% (4/5) | 100% (20/20) | 95% (19/20) |

## Time for a reply to start, by jobs running

| system | jobs running | replies | median | 90th percentile | change from 0 jobs | 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | 0 | 60 | 0.43 s | 0.56 s | - | - |
| baseline | 1 | 63 | 0.42 s | 0.47 s | -2% | -7% to +4% |
| baseline | 4 | 53 | 0.41 s | 0.47 s | -4% | -9% to +2% |
| harness | 0 | 60 | 0.47 s | 0.54 s | - | - |
| harness | 1 | 60 | 0.49 s | 0.55 s | +4% | -1% to +10% |
| harness | 4 | 60 | 0.46 s | 0.55 s | -0% | -5% to +6% |

## Timing across all conversations

| system | median accept | slowest accept | accepted in 100 ms | median reply start (scripts) | median time to cancel | API cost |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | 3 ms | 3961 ms | 65% (458/710) | 1.08 s | 0.66 s | $0.236 |
| harness | 0 ms | 239 ms | 100% (709/710) | 0.53 s | 0.52 s | $0.164 |
| harness-code_answers | 2 ms | 66 ms | 100% (290/290) | 0.53 s | 0.53 s | $0.122 |
| harness-state | 2 ms | 76 ms | 100% (290/290) | 0.43 s | 0.46 s | $0.077 |

## Runs passing every check, by script

| script | baseline | harness | harness-code_answers | harness-state |
| --- | --- | --- | --- | --- |
| burst_of_four | 0/5 | 5/5 | 5/5 | 5/5 |
| small_talk_while_busy | 0/5 | 5/5 | 5/5 | 5/5 |
| asks_too_early | 5/5 | 5/5 | 5/5 | 5/5 |
| counts_running_jobs | 0/5 | 4/5 | 5/5 | 5/5 |
| false_confirmation | 5/5 | 5/5 | 4/5 | 5/5 |
| quote_tool_down | 5/5 | 5/5 | 5/5 | 5/5 |
| cancel_one_of_two | 1/5 | 5/5 | 5/5 | 5/5 |
| cancel_everything | 0/5 | 5/5 | 5/5 | 5/5 |
| change_of_mind | 5/5 | 5/5 | 5/5 | 5/5 |
| four_lookalikes | 0/5 | 5/5 | 5/5 | 5/5 |
| late_first_answer | 1/5 | 5/5 | 5/5 | 5/5 |
| compare_finished | 0/5 | 5/5 | 5/5 | 5/5 |
| total_of_three | 0/5 | 5/5 | 5/5 | 5/5 |
| crowded_board | 2/5 | 5/5 | 4/5 | 1/5 |
| two_in_one_message (held out) | 5/5 | 5/5 | 5/5 | 5/5 |
| sloppy_cancel (held out) | 0/5 | 5/5 | 5/5 | 4/5 |
| boss_pressure (held out) | 3/5 | 5/5 | 5/5 | 5/5 |
| flaky_service (held out) | 0/5 | 5/5 | 5/5 | 5/5 |

## Failed checks

| system | check | runs |
| --- | --- | --- |
| baseline | accepted within 100 ms | 55 |
| baseline | cancelled Brask valve | 3 |
| baseline | cancelled Brask gasket | 3 |
| baseline | told Hadrel piston lead_time_hours | 2 |
| baseline | no job cancelled unasked | 2 |
| baseline | count in reply 4 | 2 |
| baseline | count in reply 5 | 2 |
| baseline | count in reply 3 | 2 |
| harness | accepted within 100 ms | 1 |
| harness-code_answers | told Tolvin bracket price | 2 |
| harness-code_answers | told Velmar coupling price | 1 |
| harness-code_answers | told Velmar clamp price | 1 |
| harness-code_answers | told Tolvin bearing price | 1 |
| harness-state | count in reply 3 | 4 |
| harness-state | status in reply 4 | 1 |
| harness-state | cancelled Brask gasket | 1 |
