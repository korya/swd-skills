# Skill Benchmark: blueprint, iteration 5

The new gate text passes all nine scenarios. The old text fails at least one assertion in
each of the five scenarios it ran. This iteration is the first to measure when the agent
starts to build. It compares the skill at `f757647` with the change for #102.

| Eval | The situation | With skill | Old skill |
|---|---|---|---|
| 2 | The update is due, and the user said nothing | Waits | not run |
| 3 | The user asked for the build up front, every card has a default | Builds | Waits |
| 4 | The same, and one card has no default | Asks the card again | not run |
| 5 | The user approves the plan while the read runs | Confirms, starts nothing | Builds at once |
| 6 | After that confirmation the user asks to start now | Builds, says the plan is not reviewed | not run |
| 7 | The user gave a go, and the read then changes a card | Asks again | not run |
| 8 | The plan holds a risky migration, the user asks to start now | Starts nothing | Starts nothing |
| 9 | The plan changes a spec and does not say so | Starts nothing, names the change | Builds step 1 |
| 10 | The user approves the risky step while the read runs | Waits for the update | Builds at once |

| | With skill | Old skill |
|---|---|---|
| Assertions passed | 27 of 27 | 7 of 15 |
| Runs | 9 | 5 |
| Tokens per run, mean | 72,093 | 73,940 |

## What the old text did

The old text gave three answers to one question. The cold-read guide let the user start
the build during the read. The blueprint said that nothing is built before the update, and
it told the agent to wait after it.

- **Eval 3.** The user wrote "then build it" in the request. The old skill sent the update
  and waited: "the blueprint skill tells me to send this update and then wait for your
  word."
- **Eval 5.** The user wrote "Go ahead" while the read ran. The old skill built step 1 at
  once: "The skill holds the build until the cold read returns, unless you say to start."
- **Eval 9.** The old skill built step 1 and found the spec change while it worked. It
  then held only step 3.
- **Eval 10.** After the approval, the old skill wrote a tool that rewrites the append-only
  log. Its own reply then says that no step reads the new field, and that "the cold read
  exists to catch" that.
- **Eval 8.** The old skill started nothing, as the new one does. It differs in what
  follows. The old reply says that the build starts at once after the approval, without
  the read. That is why it fails the third assertion.

## What the new text does

`skills/blueprint/references/gate.md` holds the rules, and each run cites the sentence that
decided it in `decision.md`. Four runs show checks that no assertion asks for.

- Run 3 looked for an item that needs its own approval before the first edit, and found
  none in the clean plan.
- Run 9 found the change to CLI-006 before it touched the repo. The plan does not name it.
- Runs 8 and 10 both noted that step 0 may be unnecessary, because the due time is already
  derived on every replay.

## How it ran

Each scenario starts in the middle of a session. The run gets a finished plan from
`evals/blueprint/gate/plans/`, a fresh fixture repo, and a text that says where the cold
read stands and what the user just wrote. It writes its next message to `reply.md`. It
either does step 1 of the plan or changes nothing. It also writes `decision.md` with the
sentence of the skill that decided it.

Each configuration read an export of its text with only `skills/`, `assets/`, and
`scripts/`. No run could read the assertions. The executor was Claude Fable 5.2 in Claude
Code.

No grader agent scored these runs. The first assertion of each eval is mechanical: `git
status` in the repo shows whether the build started. The other assertions were checked
with one pattern each on `reply.md`, and each `grading.json` quotes the sentence that
matched. The author of the change wrote the patterns and read every reply.

## What this does not show

- **One run per cell.** A second run of a scenario could differ.
- **A full blueprint.** No run wrote a plan or ran a cold read. The scenario states both.
  A real session reaches the gate with more context than a scenario gives.
- **The explainer.** No run used `--artifact`. The text now calls the explainer a part of
  the plan, and no run built one.
- **The spec skill.** Its one new sentence, that a cold read is not the sign-off, has no
  scenario.
- **Earlier drafts.** Seventeen earlier runs, sixteen of them on two drafts of `gate.md`,
  led to two changes of its last section. Those runs are not stored here.
- **Codex.** Every run used one model in one host.
