# Decisions: a question the reader can answer cold

A skill reads this file before it asks the user to decide anything. `/spec`, `/blueprint`,
`/revise`, `/rca`, `/examine`, and `/next` do.

The user starts a skill and then works on something else. They come back to a question an
hour later, with none of the context in their head. A question that needs the
conversation to make sense gets a question back, not an answer. So each decision is
written as a card that stands alone.

## What counts as a decision

A decision is a choice the user owns. Product behavior, priorities, money, the risk they
accept, and anything irreversible or visible to other people are theirs.

A question that the repo, the docs, or a cheap experiment can answer is not a decision.
Answer it yourself and report what you found.

## The card

```markdown
### D1. <The decision as one plain question>

**Why it matters.** <What breaks, what it costs, or what changes for the user. One to
three sentences.>

**Options.**
- **A. <Name>.** <What the user will see if this is chosen. Its cost and its risk.>
- **B. <Name>.** <The same, for this option.>

**I recommend A,** because <the evidence>. <What A gives up.>

**If you do not answer:** <the option the work proceeds on, or "the work waits here">
```

- **The card stands alone.** A reader who sees only this card can answer it. Restate the
  problem in the card. Never write "the third route", "as discussed", or "see above".
- **An ID never travels alone.** `F3`, `Q1`, or `BILL-007` comes with its meaning in a few
  words, every time.
- **Use the user's words.** Define a term in the card at its first use, or use a plainer
  one.
- **Consequences are concrete.** Say what the user will see, what it costs in time or
  money, and what becomes hard to change later. "More flexible" is not a consequence.
- **Always recommend.** "Your call" with no recommendation hands the work back. If you
  cannot choose, name the fact that would decide it.
- **Say the default.** The user must know which questions stop the work.
- **Do not pad a small decision.** A yes or no question keeps the question, why it
  matters, the recommendation, and the default. It needs no option list.

## Where the cards go

- **One block, at the end of the message,** under the heading "Decisions for you". The
  user reads the end first when they come back. After the block comes one line that says
  what happens next, and nothing else.
- **Open the block with the count** and with which cards stop the work. For example:
  "Three decisions. D1 stops the build. D2 and D3 have defaults."
- **Order the cards.** The ones that stop the work come first. Then order by how much
  rework a late answer would cost.
- **Keep the numbers.** The user answers "D1: A, D2: yes". A later round continues the
  count and never reuses a number.
- **Ask again in full.** When a card is still open in a later message, repeat the whole
  card. "D3 is still open" sends the user back up the thread.
- **Say so when nothing is open.** Write "No decision is needed from you", and then state
  where the work stands. For example: "The plan is ready to build on your word."

## When the answers come back

Record each answer where the work lives: the plan step, the spec criterion, or the verdict.
A merged document carries no open decision. When an answer is one word and changes
something the user may not expect, say what you now do, in one line.
