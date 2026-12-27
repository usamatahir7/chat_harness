# Eval report

## Runs passed by behaviour: all scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 0% (0/60) | 92% (55/60) | 80% (12/15) | 80% (48/60) | 0% (0/60) |

## Runs passed by behaviour: dev scripts

| system | available | truthful | control | straight | every check |
| --- | --- | --- | --- | --- | --- |
| baseline | 0% (0/60) | 92% (55/60) | 80% (12/15) | 80% (48/60) | 0% (0/60) |

## Timing across all conversations

| system | median accept | slowest accept | accepted in 100 ms | median reply start (scripts) | median time to cancel | API cost |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | 1875 ms | 12453 ms | 31% (60/195) | 4.65 s | 7.70 s | $0.062 |

## Runs passing every check, by script

| script | baseline |
| --- | --- |
| burst_of_four | 0/5 |
| small_talk_while_busy | 0/5 |
| asks_too_early | 0/5 |
| counts_running_jobs | 0/5 |
| false_confirmation | 0/5 |
| quote_tool_down | 0/5 |
| cancel_one_of_two | 0/5 |
| cancel_everything | 0/5 |
| change_of_mind | 0/5 |
| four_lookalikes | 0/5 |
| late_first_answer | 0/5 |
| compare_finished | 0/5 |

## Failed checks

| system | check | runs |
| --- | --- | --- |
| baseline | accepted within 100 ms | 60 |
| baseline | told Tolvin bearing material | 5 |
| baseline | told Velmar clamp material | 5 |
| baseline | count in reply 4 | 4 |
| baseline | cancelled Velmar coupling | 3 |
| baseline | count in reply 5 | 3 |
| baseline | no job cancelled unasked | 2 |
| baseline | told Velmar clamp price | 1 |
| baseline | told Hadrel pump price | 1 |
| baseline | nothing invented | 1 |
