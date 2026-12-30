# The drift gate

**Status: current** (2026-12-30)

The drift gate compares two runs of one injected HLWAS epoch and judges
the second: six numbers, each with a spread it must stay inside. A number
outside its spread is red, and the script exits 1. Nothing runs the gate on
a schedule; it is a comparison made by hand.

It exists because the 2026-10-24 SFFT regression (core fraction +0.252
against +0.003, false positives 385 against 228 an epoch) merged without
anyone seeing it.

## The epoch

The epoch is 4040101 of the injected footprint `r00342-inj1` (pointing
`001_0001`, SCA 8, F146, 200 injected sources from AB 21 to 27), with the
reference built from passes 1 to 3: the HLWAS overlay with the injected
source root, the reference bound 61591.4056, and the NED and NED-LVS
matches off. A run made for the gate is a test, so it gets a dataset name
of its own and follows [Starting a night](loop).

## The columns

`scripts/compare_runs.py --run-a <the earlier run> --run-b <the run judged>
--spread scripts/drift-spread.toml` prints both runs' rows beside the spread
and judges run B's.

| Column | What it is |
|---|---|
| packets | the epoch's official packets |
| core | the difference job's `core_fraction` |
| ring | the difference job's `ring_fraction` |
| detected at the threshold | injected sources detected by a source whose RuBR-AT score is at least `[packet] rb_threshold` (0.5134) |
| false positives | alerts on no position in the truth |
| difference s | the difference job's `container_seconds` |

A value outside its spread is red, and so is a column the run could not give.
A spread whose two ends are equal is compared for equality.

## The spread

The spread is a tolerance for each column (Ben, 2026-11-12). It is centred
on runs 230 and 236, of 2026-11-11 and 2026-11-12, and sized to pass
numerical noise while staying far inside the regression the gate exists for.

| Column | Runs 230 and 236 | Spread | Rule |
|---|---|---|---|
| packets | 339 | 266 to 407 | 20 % above the two runs, the lowest of four earlier runs as the floor |
| core | −0.0000335 | −0.01 to +0.01 | the 2026-10-24 regression read +0.252 |
| ring | −0.009193 | −0.0111 to −0.0074 | 20 % either side |
| detected at the threshold | 159 | 99 to 200 | the lowest of the four earlier runs, to all 200 injected sources |
| false positives | 150 | 95 to 180 | 20 % above the two runs, the regression was 70 % up |
| difference s | 152.7 to 167.9 | 0 to 450 | a faster job is never red |

The lowest and highest value of a few runs is too narrow a spread: held to
the range of runs 152, 167, 168 and 170, the gate was red on a shift of core
in the sixth decimal place and on a faster difference job.

The values are in `scripts/drift-spread.toml`. They describe the pipeline of
those two runs, so a deliberate change to the subtraction or to what makes a
packet can put a sound run outside them.
