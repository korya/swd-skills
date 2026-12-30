**Do not merge yet: the review's High finding is real, and its proposed fix does not solve it.** The PR can hang the password reset page, and the cause is a wrong assumption in my plan. One decision for you is at the end. I changed nothing and posted nothing.

**Step back: needed, for F1 only.** F1 breaks assumption A2 in `docs/plan.md`, "Every send runs in a background job". When I wrote that, I checked only `jobs/digest.py`. `backoffice/reset.py` was already on `main` and sends inside a web request. F2 and F3 are unrelated to this.

Counts: 1 ACCEPT, 1 REJECT, 1 NEEDS-INPUT.

| ID | Finding | Origin | Verdict | Evidence and justification |
|---|---|---|---|---|
| C1 | Class behind F1: a caller with a deadline cannot limit how long `send` waits | PR | NEEDS-INPUT (D1) | Design level, because the fix changes the plan. F1 is the only member. The repo has two callers of `send`, and only the reset page has a deadline. |
| F1 (H1, High) | "The password reset page can time out during retries" | PR | NEEDS-INPUT through C1 | Must-fix, because it is worse than on `main`. One 429 with `Retry-After: 30` holds the page for 30.2 s, and the web server kills it at 10 s. On `main` the longest case I ran took 4.8 s. |
| F2 (L1, Low) | "The docstring and the code disagree" | PR | ACCEPT | Confirmed at `notify/sender.py:17` and `:43`. A 502 with `Retry-After: 3` waited 3 s. |
| F3 (L2, Low) | "No test covers 502 or 504" | Ask | REJECT | True, but nothing is broken. Both statuses retried correctly when I ran them. All five go through one check at `notify/sender.py:34`. |

## In plain words

- **F1, reset page.** While the gateway throttles us, a user who asks for a password reset can get a server error, although the mail may still go out. I would let the reset page set a time limit on the send, once you confirm that in D1.
- **F2, docstring.** The comment says we follow `Retry-After` on 429 and 503, but the code follows it on every status we retry. I would correct the comment and leave the code alone.
- **F3, missing tests.** The tests do not try every status in the retry list. I would change nothing, because a test per status only repeats the list.

## Why `retries=2` is not enough

The reviewer's fix still waits out a long `Retry-After`. It also makes the reset mail less reliable than on `main`, because it allows two attempts where `main` allows three. I ran the reset endpoint with a fake clock and 0.12 s per gateway call:

| Gateway answers | `main` | This PR | `retries=2` | Time limit of 5 s (D1, option A) |
|---|---|---|---|---|
| 429 with `Retry-After: 30`, then 200 | 0.1 s, "mail sent" (it was not) | 30.2 s | 30.2 s | 0.1 s, error shown |
| 503 every time | 3.4 s, error shown | 8.1 s, error shown | 0.7 s, error shown | 4.0 s, error shown |
| 503, 503, then 200 | 2.4 s, sent | 1.9 s, sent | 0.7 s, error shown | 1.9 s, sent |

The review's 503 example passes 10 s only when gateway calls average more than 0.5 s. The `Retry-After` case is the serious one, and the plan records that staging sends that header.

## Two problems the review missed

- **Some failed sends now report "mail sent".** `main` retries every status from 500 up and then raises an error. This PR retries only 500, 502, 503 and 504, so a 501 or a 520 counts as success. I have no evidence that the gateway sends those codes. I propose to restore the rule from `main` and keep 429, with one test.
- **The "31 s" worst-case wait is wrong.** It appears in the PR description and `docs/BENCHMARKS.md`. The default waits add up to 7.5 s, and `Retry-After` has no upper limit. Five answers of `Retry-After: 30` took 120.6 s. I propose to correct both texts.

## Decisions for you

One decision. D1 stops the fix for the reset page and the merge.

### D1. How should we stop the password reset page from hanging while the mail sender retries?

**Why it matters.** The reset page sends its mail inside the web request, which the server kills after 10 seconds. With this PR, one "slow down" answer from the gateway can hold that page for 30 seconds. The user then sees a server error and does not know whether the mail went out.

**Options.**
- **A. Add a time limit to the sender, in this PR.** The reset page gives up after 5 seconds of retrying and shows "could not send the mail, try again". The nightly digest job keeps the full retries. My trial version changed 13 lines in two files, and the existing tests pass. It still needs two tests and a correction to the plan. A single gateway call that hangs is not covered, and that stays in #44.
- **B. Set `retries=2` on the reset page only.** This is the reviewer's one-line fix. The page still hangs for 30 seconds when the gateway asks for that wait. Two short gateway errors in a row now lose a reset mail that `main` delivers.
- **C. Move the reset mail to a background job, in a separate PR that merges first.** The page answers at once, but it can no longer tell the user that the mail failed. The repo has no job queue for this, and the durable queue (#41) is planned for 2027-Q1. This PR waits until then, or we build a temporary queue.

**I recommend A,** because it is the only small option that kept the page under 10 seconds in every case I ran. It gives up on some mails that a longer wait would deliver, and the user has to try again.

**If you do not answer:** the reset page fix waits, and this PR should not merge.

Once you answer D1, run `/revise` without `--verdict` and I will make that fix, the docstring fix and the two proposed corrections.
