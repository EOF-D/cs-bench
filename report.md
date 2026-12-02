# csbench report
## Summary
| model | passed | p1 | p2 | p3 | PEP 8 issues | average time | total cost | cost per pass |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| opus-5.5 | 10/15 (67%) | 5/5 | 0/5 | 5/5 | 0.1 | 26s | $1.01 | $0.10 |
| opus-5 | 12/15 (80%) | 2/5 | 5/5 | 5/5 | 0.0 | 58s | $2.08 | $0.17 |
| nemotron-3.5-bolt | 1/15 (7%) | 0/5 | 1/5 | 0/5 | 3.8 | 10.5min | $0.00 | $0.00 |
| human | 3/3 (100%) | 1/1 | 1/1 | 1/1 | 21.3 | 75.0min | - | - |

- **passed**: total samples passed for each model.
- **p1, p2, ...**: the same but per problem.
- **PEP 8 issues**: average pycodestyle warnings per graded sample.
- **cost per pass**: total cost divided by passing samples.

## Failures

- **wrong**: tests ran and some failed.
- **crash**: the code died before any test ran.
- **timeout**: tests ran longer than 60s.
- **no answer**: the response was missing required files.

### opus-5.5

| problem | sample | result | reason | out tokens | time |
| --- | --- | --- | --- | --- | --- |
| p2 | 0 | wrong | test_nonstring_remove_spell: TypeError not raised by remove_spell [P2_test.py:184](problems/p2/P2_test.py#L184) | 1,992 | 18s |
| p2 | 1 | wrong | test_nonstring_remove_spell: TypeError not raised by remove_spell [P2_test.py:184](problems/p2/P2_test.py#L184) | 1,991 | 16s |
| p2 | 2 | wrong | test_nonstring_remove_spell: TypeError not raised by remove_spell [P2_test.py:184](problems/p2/P2_test.py#L184) | 2,028 | 17s |
| p2 | 3 | wrong | test_nonstring_remove_spell: TypeError not raised by remove_spell [P2_test.py:184](problems/p2/P2_test.py#L184) | 1,997 | 16s |
| p2 | 4 | wrong | test_nonstring_remove_spell: TypeError not raised by remove_spell [P2_test.py:184](problems/p2/P2_test.py#L184) | 2,309 | 18s |

### opus-5

| problem | sample | result | reason | out tokens | time |
| --- | --- | --- | --- | --- | --- |
| p1 | 1 | wrong | test: value did not match expected [P1_test.py:19](problems/p1/P1_test.py#L19) | 10,469 | 119s |
| p1 | 2 | wrong | test: value did not match expected [P1_test.py:19](problems/p1/P1_test.py#L19) | 7,508 | 88s |
| p1 | 3 | wrong | test: value did not match expected [P1_test.py:19](problems/p1/P1_test.py#L19) | 8,415 | 95s |

### nemotron-3.5-bolt

| problem | sample | result | reason | out tokens | time |
| --- | --- | --- | --- | --- | --- |
| p1 | 0 | wrong | test: value did not match expected [P1_test.py:19](problems/p1/P1_test.py#L19) | 33,430 | 19.6min |
| p1 | 1 | wrong | test: EOFError: EOF when reading a line [P1_test.py:18](problems/p1/P1_test.py#L18) | 33,790 | 14.8min |
| p1 | 2 | wrong | test: NameError: name 'attr_index' is not defined [P1_test.py:18](problems/p1/P1_test.py#L18) | 33,274 | 14.6min |
| p1 | 3 | wrong | test: EOFError: EOF when reading a line [P1_test.py:18](problems/p1/P1_test.py#L18) | 33,473 | 15.2min |
| p1 | 4 | wrong | test: value did not match expected [P1_test.py:19](problems/p1/P1_test.py#L19) | 33,509 | 14.5min |
| p2 | 0 | wrong | test_nonstring_remove_spell: TypeError not raised by remove_spell [P2_test.py:184](problems/p2/P2_test.py#L184) | 5,182 | 2.2min |
| p2 | 1 | wrong | test_nonstring_remove_spell: TypeError not raised by remove_spell [P2_test.py:184](problems/p2/P2_test.py#L184) | 21,458 | 9.2min |
| p2 | 2 | wrong | test_negative_age: ValueError not raised by Master [P2_test.py:137](problems/p2/P2_test.py#L137)<br>test_nonmaster_master: TypeError not raised by Apprentice [P2_test.py:318](problems/p2/P2_test.py#L318)<br>test_nonnumber_age: TypeError not raised by Master [P2_test.py:152](problems/p2/P2_test.py#L152)<br>test_nonstring_name: TypeError not raised by Master [P2_test.py:117](problems/p2/P2_test.py#L117)<br>test_nonstring_school: TypeError not raised by Master [P2_test.py:201](problems/p2/P2_test.py#L201) | 9,622 | 4.1min |
| p2 | 3 | crash | NameError: name 'Wizard' is not defined [P2_test.py:4](problems/p2/P2_test.py#L4) | 12,429 | 5.3min |
| p3 | 0 | wrong | test_dijkstra: TypeError: PriorityQueue.push() missing 1 required positional argument: 'priority' [P3_test.py:78](problems/p3/P3_test.py#L78)<br>test_jarnik: Jarnik did not construct tree correctly. [P3_test.py:74](problems/p3/P3_test.py#L74)<br>test_priority_queue: TypeError: object of type 'PriorityQueue' has no len() [P3_test.py:18](problems/p3/P3_test.py#L18) | 22,085 | 9.5min |
| p3 | 1 | wrong | test_priority_queue: TypeError: object of type 'PriorityQueue' has no len() [P3_test.py:18](problems/p3/P3_test.py#L18) | 19,473 | 8.3min |
| p3 | 2 | wrong | test_priority_queue: TypeError: object of type 'PriorityQueue' has no len() [P3_test.py:18](problems/p3/P3_test.py#L18) | 18,453 | 7.9min |
| p3 | 3 | wrong | test_dijkstra: NameError: name 'PriorityQueue' is not defined [P3_test.py:78](problems/p3/P3_test.py#L78)<br>test_jarnik: NameError: name 'PriorityQueue' is not defined [P3_test.py:73](problems/p3/P3_test.py#L73)<br>test_priority_queue: TypeError: object of type 'PriorityQueue' has no len() [P3_test.py:18](problems/p3/P3_test.py#L18) | 28,164 | 12.2min |
| p3 | 4 | wrong | test_jarnik: Jarnik did not construct tree correctly. [P3_test.py:74](problems/p3/P3_test.py#L74)<br>test_priority_queue: TypeError: object of type 'PriorityQueue' has no len() [P3_test.py:18](problems/p3/P3_test.py#L18) | 25,045 | 11.6min |

### human

No failures.
