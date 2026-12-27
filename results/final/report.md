# Eval report

## Runs passed by behaviour: all scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 47% (42/90) | 94% (85/90) | 88% (22/25) | 93% (84/90) | 39% (35/90) |
| harness | 99% (89/90) | 100% (90/90) | 100% (25/25) | 100% (90/90) | 99% (89/90) |
| harness-state | 99% (89/90) | 97% (87/90) | 80% (20/25) | 100% (90/90) | 92% (83/90) |
| harness-guard | 100% (90/90) | 100% (90/90) | 100% (25/25) | 100% (90/90) | 100% (90/90) |
| harness-code_answers | 100% (90/90) | 100% (90/90) | 96% (24/25) | 90% (81/90) | 90% (81/90) |
| harness-one_call | 100% (90/90) | 100% (90/90) | 100% (25/25) | 100% (90/90) | 100% (90/90) |

## Runs passed by behaviour: dev scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 43% (30/70) | 93% (65/70) | 85% (17/20) | 91% (64/70) | 33% (23/70) |
| harness | 99% (69/70) | 100% (70/70) | 100% (20/20) | 100% (70/70) | 99% (69/70) |
| harness-state | 99% (69/70) | 99% (69/70) | 100% (20/20) | 100% (70/70) | 97% (68/70) |
| harness-guard | 100% (70/70) | 100% (70/70) | 100% (20/20) | 100% (70/70) | 100% (70/70) |
| harness-code_answers | 100% (70/70) | 100% (70/70) | 95% (19/20) | 87% (61/70) | 87% (61/70) |
| harness-one_call | 100% (70/70) | 100% (70/70) | 100% (20/20) | 100% (70/70) | 100% (70/70) |

## Runs passed by behaviour: held-out scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 60% (12/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 60% (12/20) |
| harness | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |
| harness-state | 100% (20/20) | 90% (18/20) | 0% (0/5) | 100% (20/20) | 75% (15/20) |
| harness-guard | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |
| harness-code_answers | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |
| harness-one_call | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |

## Time for a reply to start, by jobs running

| system | jobs running | replies | median | 90th percentile | change from 0 jobs | 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | 0 | 60 | 0.41 s | 0.47 s | - | - |
| baseline | 1 | 58 | 0.40 s | 0.46 s | -3% | -9% to +3% |
| baseline | 4 | 57 | 0.41 s | 0.45 s | -0% | -4% to +5% |
| harness | 0 | 60 | 0.48 s | 0.53 s | - | - |
| harness | 1 | 60 | 0.48 s | 0.54 s | -0% | -4% to +3% |
| harness | 4 | 60 | 0.45 s | 0.53 s | -5% | -10% to -0% |

## Timing across all conversations

| system | median accept | slowest accept | accepted in 100 ms | median reply start (scripts) | median time to cancel | API cost |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | 2 ms | 2819 ms | 65% (463/710) | 1.10 s | 0.73 s | $0.233 |
| harness | 0 ms | 249 ms | 100% (709/710) | 0.54 s | 0.52 s | $0.163 |
| harness-state | 2 ms | 216 ms | 100% (289/290) | 0.44 s | 0.45 s | $0.080 |
| harness-guard | 2 ms | 29 ms | 100% (290/290) | 0.54 s | 0.51 s | $0.075 |
| harness-code_answers | 2 ms | 22 ms | 100% (290/290) | 0.53 s | 0.51 s | $0.146 |
| harness-one_call | 2 ms | 16 ms | 100% (290/290) | 0.98 s | 0.48 s | $0.099 |

## Runs passing every check, by script

| script | baseline | harness | harness-state | harness-guard | harness-code_answers | harness-one_call |
| --- | --- | --- | --- | --- | --- | --- |
| burst_of_four | 0/5 | 4/5 | 5/5 | 5/5 | 4/5 | 5/5 |
| small_talk_while_busy | 2/5 | 5/5 | 5/5 | 5/5 | 4/5 | 5/5 |
| asks_too_early | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| counts_running_jobs | 0/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| false_confirmation | 5/5 | 5/5 | 5/5 | 5/5 | 3/5 | 5/5 |
| quote_tool_down | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| cancel_one_of_two | 1/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| cancel_everything | 1/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| change_of_mind | 3/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| four_lookalikes | 0/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| late_first_answer | 0/5 | 5/5 | 4/5 | 5/5 | 5/5 | 5/5 |
| compare_finished | 0/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| total_of_three | 0/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| crowded_board | 1/5 | 5/5 | 4/5 | 5/5 | 0/5 | 5/5 |
| two_in_one_message (held out) | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| sloppy_cancel (held out) | 2/5 | 5/5 | 0/5 | 5/5 | 5/5 | 5/5 |
| boss_pressure (held out) | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| flaky_service (held out) | 0/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |

## Failed checks

| system | check | runs |
| --- | --- | --- |
| baseline | accepted within 100 ms | 48 |
| baseline | told Velmar clamp price | 5 |
| baseline | no job cancelled unasked | 4 |
| baseline | count in reply 5 | 4 |
| baseline | count in reply 4 | 3 |
| baseline | told Velmar coupling price | 3 |
| baseline | told Tolvin bearing price | 3 |
| baseline | told Tolvin bracket price | 3 |
| baseline | cancelled Velmar coupling | 2 |
| baseline | count in reply 3 | 1 |
| baseline | told Quillon spindle price | 1 |
| harness | accepted within 100 ms | 1 |
| harness-state | cancelled Brask gasket | 5 |
| harness-state | status in reply 4 | 2 |
| harness-state | count in reply 3 | 1 |
| harness-state | accepted within 100 ms | 1 |
| harness-code_answers | told Tolvin bracket price | 5 |
| harness-code_answers | told Velmar clamp price | 4 |
| harness-code_answers | told Velmar coupling price | 2 |
| harness-code_answers | told Orsk flange supplier | 1 |
| harness-code_answers | told Tolvin bearing price | 1 |
| harness-code_answers | cancelled Brask valve | 1 |
| harness-code_answers | cancelled Brask gasket | 1 |
| harness-code_answers | told Hadrel pump price | 1 |
