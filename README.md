# fewest-lanes

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/ST221/fewest-lanes/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/ST221/fewest-lanes/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

A small exact solver for minimum set cover (up to 40 elements, 64 subsets, 64 instances a file)
in plain Python 3.13. It reads `/input/<id>.in` and writes one number an instance, or -1, to
`/output/<id>.out`:

    python3 -P -s main.py

## The idea

1. **Find.** A beam of 16 states gives a cover of some size.
2. **Ask for one less.** The search looks for a cover with one subset fewer. It takes the 30 most
   promising states at a time, so it finds one early if there is one.
3. **Prove.** When no state is left, the last size was the minimum.

A state is what is still uncovered. The solver sees the overlap of every subset with it at once:
each subset has a few bits of one long integer, and six table entries add up to all the counts.
A state is dropped when no subset is large enough for the number of subsets left, or when its
elements cost too much, an element costing 1 / (best overlap of the subsets that hold it).

After the output file is closed the program ends with `os._exit(0)`, which skips the
interpreter's clean-up and changes no answer.

## Tests

Tens of thousands of random instances of every kind in the rules, and odd shapes (empty subsets,
one element, one subset, full subsets), agree with a plain depth-first solver written separately.
The same author's entry for a twin contest, `lane-cover`, uses the same method.
