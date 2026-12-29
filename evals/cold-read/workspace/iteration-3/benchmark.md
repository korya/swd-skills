# Cold-read benchmark, iteration 3

A reader on Opus 5.6 at medium effort found every planted defect in under half the
baseline's time. It cost about a third as much. The baseline is Fable 5.2 at high effort,
and most readers in the user's sessions ran on that model. The brief in
`assets/cold-read.md` now names Opus 5.6 at medium effort for the reader.

Every arm found all 14 planted defects in every run. So this benchmark separates the arms
on time and cost, and it does not separate them on recall.

**Runs**: 48 headless sessions, three per arm on each of `plans/seeded-8.md` and
`plans/seeded-6.md`. The parallel arm takes two sessions per run. All runs cost $51.28
together. `runs.json` holds the time, the cost, and the turns of each one.

## Results

| Arm | Model and effort | Defects found, of 42 | Time, median (range) | Cost, median |
|---|---|---|---|---|
| Baseline, the shipped brief | Fable 5.2, high | 42 | 149 s (128 to 163) | $1.56 |
| Batched reads, `briefs/batched.txt` | Fable 5.2, high | 42 | 124 s (108 to 141) | $1.51 |
| Low effort | Fable 5.2, low | 42 | 78 s (65 to 85) | $1.14 |
| Opus, medium effort | Opus 5.6, medium | 42 | 68 s (61 to 74) | $0.57 |
| Opus, low effort | Opus 5.6, low | 42 | 57 s (56 to 66) | $0.54 |
| Sonnet | Sonnet 5.6, high | 42 | 58 s (53 to 64) | $0.31 |
| Two parallel readers, split by duty | Fable 5.2, high | 42 | 138 s (116 to 146) | $2.92 |

For the parallel arm, a defect counts when either reader names it. The time is that of the
slower reader, and the cost is the sum of both.

## What the arms show

- **The model and the effort are the large levers.** Opus 5.6 and Sonnet 5.6 take 57 to 68
  seconds. Fable at low effort takes 78. The baseline takes 149.
- **Two readers split by duty do not help.** Each reader did the whole job. The design
  reader named every fact defect, and the facts reader named every design defect. The wall
  time fell by 7% and the cost rose by 86%.
- **The batched arm is not a fair test here.** The fixture is small, and the baseline
  already reads all of it in about 8 turns. Real reads in the user's sessions took a
  median of 41 round trips, and this fixture cannot reproduce that.
- **Opus at low and at medium effort differ little.** The gap is about ten seconds and
  three cents at the median.

## The choice

The user chose Opus 5.6 at medium effort. It matches the baseline on these plans, and the
user's own experience with Opus models supports it. Sonnet 5.6 is cheaper and as fast. In
iteration 2, Sonnet 5.5 missed subtle defects in a spec. This benchmark cannot rule that
out for a real plan.

## Limits

- **The planted defects are loud.** With every arm at the ceiling, the benchmark does not
  show where a cheaper reader starts to miss findings. A test on real plans with subtle
  defects is still owed.
- **The fixture is small.** A read here takes one to three minutes. A real read took a
  median of 14 minutes of active time. The ratios may not carry over.
- **Six runs per arm** is a small sample for the times.
- **Scoring.** Each report was scored by keyword against the tables in the README. Two
  defects, H1 and H3, have no fixed keyword. For those I ran a second, looser search on
  all 24 reports on `seeded-6.md`, and read the passage wherever the two searches
  disagreed. Eight keyword misses turned out to be finds.

## New files

- `briefs/batched.txt` adds one command at the start, `cite-dump.py`, and asks for
  independent reads in one turn.
- `briefs/duty-facts.txt` and `briefs/duty-design.txt` split the review between two
  readers.
- `cite-dump.py` prints every `file:line` a document cites, with context.
- `run.sh` takes `MODEL` and `EFFORT` from the environment.
