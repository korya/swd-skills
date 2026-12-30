The review's facts mostly hold, but only three of its ten points need a fix in this PR. One more needs a sentence in the PR description, and the other six need no change here. I also found three problems the review missed. They are the decisions at the end. I changed nothing and posted nothing.

**3 ACCEPT, 1 PARTIAL, 3 DEFER, 3 REJECT.** I split M1 and M2 because each holds separate claims. "Before" means `main`. "Now" means the branch head, `d4a6950`.

| ID | Finding (reviewer's words, abridged) | Verdict | Evidence and justification |
|---|---|---|---|
| F1 (H1, High) | "A date in `Retry-After` crashes `send`" | ACCEPT | Reproduced at `notify/sender.py:45`: `ValueError: could not convert string to float`. This PR introduced it. The same 503 was retried and delivered before. |
| F2 (M1, Medium) | "A connection error is never retried" | DEFER to #44 | Reproduced: one call, then `ConnectionError`. `main` does the same. The PR description puts transport errors out of scope, and #44 covers them in slice 2. |
| F3 (M1, Medium) | "The 99.1% figure cannot hold under real network faults" | PARTIAL | `docs/BENCHMARKS.md:3` says the test injected 5xx responses and a 429 storm, so the figure never covered network faults. The PR description omits that condition. |
| F4 (M2, Medium) | "A dead gateway stalls every worker", add a circuit breaker | DEFER to #47 | The stall is real: 7.5 s of waiting per message, up from 3 s. Issue #40 says slice 1 "does not have to survive a gateway outage or a process restart". |
| F5 (M2, Medium) | "a retry budget per tenant" | REJECT | The review measured no need for it, and no issue asks for it. It is a second remedy for the outage that slice 1 excludes. |
| F6 (M2, Medium) | "a persistent retry queue" | DEFER to #41 | Issue #41 already plans a durable retry queue for slice 2. Slice 1 does not have to survive a restart. |
| F7 (L1, Low) | "`Sender(client, delay=2.0)` now raises `TypeError`" | ACCEPT, by declaring the break | Reproduced. The PR description does not mention it. An alias would mislead, because `delay` was a fixed wait and `base` doubles. |
| F8 (L2, Low) | "`retries=0` raises `AttributeError`" | REJECT | Reproduced, but `main` fails the same way. No caller in the repo passes 0, and the call already fails loudly. |
| F9 (L3, Low) | "The docstring and the code disagree" | ACCEPT, in the docstring | Confirmed: a 500, 502 or 504 with the header also waits as told. The PR description promises to honor the header without limiting it to 429 and 503. |
| F10 (L4, Low) | "Add property-based tests with `hypothesis`" | REJECT | I ran 400,000 random steps over 2,000 random limiters and found no violation. The PR promises no new dependencies, and the repo has none. |

## Each finding in plain words

- **F1, date in `Retry-After`.** When the gateway answers "retry after this date" and not "retry after N seconds", the sender crashes and the message is lost. I would read both forms with the standard library, use the normal backoff for any other value, and test each case.
- **F2, connection errors.** When the connection drops or times out, the message is lost on the first try. I would change nothing here, because you already planned this work as #44.
- **F3, the 99.1% figure.** The PR description shows the success rate without saying which failures the test produced. I would add one sentence that names the load test and says network faults were not part of it.
- **F4, dead gateway.** While the gateway is down, every message waits through all its retries before it fails. I would change nothing here, because the pilot does not have to survive an outage.
- **F5, retry budget.** The reviewer wants a limit on how many retries each tenant can use. I would change nothing, because nobody has shown a tenant using too many.
- **F6, durable queue.** Messages that are waiting for a retry are lost when the process restarts. I would change nothing here, because #41 covers it.
- **F7, removed `delay` setting.** Code that creates a sender with `delay=` stops working after this PR. I would list the removal in the PR description, and also warn that `Sender(client, 3, 2.0)` still runs but now waits 2 s, then 4 s.
- **F8, zero retries.** A sender set to zero retries fails with a confusing error and sends nothing. I would change nothing, unless you know a caller that reads this number from configuration.
- **F9, docstring.** The docstring says the wait header counts only on 429 and 503, but the code obeys it on every status it retries. I would correct the docstring, including its claim that jitter stays under `max_delay`, because jitter is added after the cap.
- **F10, random tests.** The reviewer wants generated tests to prove that the limiter never goes over its burst or below zero. I would change nothing, because two lines in `allow` already guarantee both limits.

## Proposed next actions

- Apply F1 and F9 in the code. Apply F3 and F7 in the PR description.
- Answer the review with one reply that carries this table.
- Widen #47, if you agree. Issue #40 calls it "outage behaviour", but its title is a runbook and its label is `docs`. No open issue clearly covers the circuit breaker from F4.

The seven existing tests pass on a copy of the branch head. None of them covers F1.

## Decisions for you

None of the three decisions stops the work, because each has a default. D1, D2 and D3 each cover a problem the review missed.

### D1. Did the load test run with the retry settings that this PR ships?

**Why it matters.** The PR description and `docs/BENCHMARKS.md` give a worst-case wait of 31 s per message. The shipped defaults wait 0.5, 1, 2 and 4 seconds, which is 7.5 s. If the test used other settings, the 99.1% success rate does not describe this code either.

**Options.**
- **A. Keep the code and correct the numbers.** The worst case becomes 7.5 s. The load test needs a new run with the shipped defaults, and the repo does not contain its script.
- **B. Change the defaults to match the numbers.** A 1 s first wait and six attempts give exactly 31 s. Each message then holds a worker about four times longer when the gateway is down.

**I recommend A,** because a test in this PR expects exactly 7.5 s. It gives up the longer retry period, which may be what produced 99.1%.

**If you do not answer:** I correct 31 s to 7.5 s and add a note that the settings behind the other figures are unconfirmed.

### D2. How long may the gateway make a sender wait?

**Why it matters.** The sender now obeys any `Retry-After` value. A header of 3600 blocks the worker for an hour. Before this PR the longest total wait was 3 s with the default settings.

**Options.**
- **A. Limit each wait to `max_delay`, 16 s.** The total wait is at most 64 s per message. The sender may retry earlier than the gateway asked and be refused again.
- **B. Fail at once when the header asks for more than 16 s.** The worker is free immediately. The message is lost, because the pilot has no queue to hold it.

**I recommend A,** because this PR exists to lose fewer messages. It gives up strict obedience to long waits.

**If you do not answer:** I apply A together with F1, because both change the same lines.

### D3. Should every 5xx response still raise `DeliveryError`?

**Why it matters.** Before this PR, a 501, 505, 507 or 520 raised `DeliveryError` after the retries. Now `send` returns it like a normal response. A caller that only catches `DeliveryError` will treat the lost message as sent.

**I recommend yes.** `send` would raise at once for a 5xx status it does not retry. I would also list a related change in the PR description: a 429 that never clears now raises `DeliveryError`, and before it was returned.

**If you do not answer:** I leave the code as it is and list both changes in the PR description as breaking.

When you say go, I will make the changes, push them and reply on the PR.
