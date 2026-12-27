# Eval report

## Runs passed by behaviour: all scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 54% (49/90) | 92% (83/90) | 88% (22/25) | 96% (86/90) | 47% (42/90) |
| harness | 99% (89/90) | 100% (90/90) | 100% (25/25) | 99% (89/90) | 98% (88/90) |
| harness-state | 100% (90/90) | 94% (85/90) | 100% (25/25) | 98% (88/90) | 92% (83/90) |
| harness-guard | 99% (89/90) | 100% (90/90) | 100% (25/25) | 100% (90/90) | 99% (89/90) |
| harness-code_answers | 100% (90/90) | 99% (89/90) | 100% (25/25) | 93% (84/90) | 92% (83/90) |
| harness-one_call | 99% (89/90) | 98% (88/90) | 100% (25/25) | 100% (90/90) | 97% (87/90) |

## Runs passed by behaviour: dev scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 54% (38/70) | 93% (65/70) | 85% (17/20) | 96% (67/70) | 49% (34/70) |
| harness | 99% (69/70) | 100% (70/70) | 100% (20/20) | 99% (69/70) | 97% (68/70) |
| harness-state | 100% (70/70) | 93% (65/70) | 100% (20/20) | 97% (68/70) | 90% (63/70) |
| harness-guard | 99% (69/70) | 100% (70/70) | 100% (20/20) | 100% (70/70) | 99% (69/70) |
| harness-code_answers | 100% (70/70) | 99% (69/70) | 100% (20/20) | 91% (64/70) | 90% (63/70) |
| harness-one_call | 99% (69/70) | 97% (68/70) | 100% (20/20) | 100% (70/70) | 96% (67/70) |

## Runs passed by behaviour: held-out scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 55% (11/20) | 90% (18/20) | 100% (5/5) | 95% (19/20) | 40% (8/20) |
| harness | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |
| harness-state | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |
| harness-guard | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |
| harness-code_answers | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |
| harness-one_call | 100% (20/20) | 100% (20/20) | 100% (5/5) | 100% (20/20) | 100% (20/20) |

## Time for a reply to start, by jobs running

| system | jobs running | replies | median | 90th percentile | change from 0 jobs | 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | 0 | 60 | 0.42 s | 0.46 s | - | - |
| baseline | 1 | 61 | 0.42 s | 0.47 s | -1% | -5% to +5% |
| baseline | 4 | 52 | 0.41 s | 0.50 s | -3% | -6% to +3% |
| harness | 0 | 44 | 0.52 s | 0.67 s | - | - |
| harness | 1 | 76 | 0.45 s | 0.54 s | -13% | -19% to -8% |
| harness | 4 | 60 | 0.46 s | 0.53 s | -11% | -16% to -6% |

## Timing across all conversations

| system | median accept | slowest accept | accepted in 100 ms | median reply start (scripts) | median time to cancel | API cost |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | 1 ms | 2773 ms | 66% (471/710) | 1.03 s | 0.68 s | $0.202 |
| harness | 0 ms | 196 ms | 100% (709/710) | 0.50 s | 0.52 s | $0.159 |
| harness-state | 2 ms | 37 ms | 100% (290/290) | 0.55 s | 0.55 s | $0.077 |
| harness-guard | 3 ms | 125 ms | 100% (289/290) | 0.49 s | 0.53 s | $0.075 |
| harness-code_answers | 2 ms | 22 ms | 100% (290/290) | 0.49 s | 0.52 s | $0.108 |
| harness-one_call | 2 ms | 144 ms | 99% (288/290) | 1.07 s | 0.54 s | $0.097 |

## Runs passing every check, by script

| script | baseline | harness | harness-state | harness-guard | harness-code_answers | harness-one_call |
| --- | --- | --- | --- | --- | --- | --- |
| burst_of_four | 0/5 | 5/5 | 5/5 | 5/5 | 4/5 | 5/5 |
| small_talk_while_busy | 3/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| asks_too_early | 5/5 | 5/5 | 5/5 | 4/5 | 5/5 | 5/5 |
| counts_running_jobs | 1/5 | 5/5 | 2/5 | 5/5 | 4/5 | 2/5 |
| false_confirmation | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| quote_tool_down | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| cancel_one_of_two | 4/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| cancel_everything | 0/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| change_of_mind | 4/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| four_lookalikes | 0/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| late_first_answer | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| compare_finished | 0/5 | 4/5 | 3/5 | 5/5 | 1/5 | 5/5 |
| total_of_three | 0/5 | 4/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| crowded_board | 2/5 | 5/5 | 3/5 | 5/5 | 4/5 | 5/5 |
| two_in_one_message (held out) | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| sloppy_cancel (held out) | 1/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| boss_pressure (held out) | 2/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| flaky_service (held out) | 0/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |

## Failed checks

| system | check | runs |
| --- | --- | --- |
| baseline | accepted within 100 ms | 41 |
| baseline | no job cancelled unasked | 3 |
| baseline | nothing invented | 2 |
| baseline | count in reply 5 | 2 |
| baseline | count in reply 4 | 2 |
| baseline | told Velmar clamp price | 2 |
| baseline | count in reply 3 | 2 |
| baseline | told Hadrel piston lead_time_hours | 1 |
| baseline | cancelled Velmar coupling | 1 |
| baseline | told Velmar coupling price | 1 |
| baseline | told Tolvin bearing price | 1 |
| baseline | told Tolvin bracket price | 1 |
| baseline | cancelled Brask valve | 1 |
| baseline | cancelled Brask gasket | 1 |
| baseline | told Brask valve price | 1 |
| baseline | told Quillon sensor price | 1 |
| harness | names the cheaper part | 1 |
| harness | accepted within 100 ms | 1 |
| harness-state | count in reply 5 | 3 |
| harness-state | names the cheaper part | 2 |
| harness-state | count in reply 3 | 2 |
| harness-guard | accepted within 100 ms | 1 |
| harness-code_answers | names the cheaper part | 4 |
| harness-code_answers | told Orsk flange supplier | 1 |
| harness-code_answers | count in reply 5 | 1 |
| harness-code_answers | told Velmar coupling price | 1 |
| harness-code_answers | told Velmar clamp price | 1 |
| harness-code_answers | told Tolvin bearing price | 1 |
| harness-code_answers | told Tolvin bracket price | 1 |
| harness-one_call | count in reply 4 | 2 |
| harness-one_call | count in reply 5 | 1 |
| harness-one_call | accepted within 100 ms | 1 |
