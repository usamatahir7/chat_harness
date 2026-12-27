# Eval report

## Runs passed by behaviour: all scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| harness | 100% (60/60) | 100% (60/60) | 100% (15/15) | 98% (59/60) | 98% (59/60) |

## Runs passed by behaviour: dev scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| harness | 100% (60/60) | 100% (60/60) | 100% (15/15) | 98% (59/60) | 98% (59/60) |

## Timing across all conversations

| system | median accept | slowest accept | accepted in 100 ms | median reply start (scripts) | median time to cancel | API cost |
| --- | --- | --- | --- | --- | --- | --- |
| harness | 4 ms | 44 ms | 100% (195/195) | 2.59 s | 4.26 s | $0.039 |

## Runs passing every check, by script

| script | harness |
| --- | --- |
| burst_of_four | 5/5 |
| small_talk_while_busy | 5/5 |
| asks_too_early | 5/5 |
| counts_running_jobs | 5/5 |
| false_confirmation | 5/5 |
| quote_tool_down | 5/5 |
| cancel_one_of_two | 5/5 |
| cancel_everything | 5/5 |
| change_of_mind | 4/5 |
| four_lookalikes | 5/5 |
| late_first_answer | 5/5 |
| compare_finished | 5/5 |

## Failed checks

| system | check | runs |
| --- | --- | --- |
| harness | told Velmar clamp price | 1 |
