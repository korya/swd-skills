# swd: software development skills

![The swd skills as six workbench stations covering the development cycle, with a /revise loop back](assets/hero.jpg)

swd is a plugin of skills that take a change from a fuzzy request to a merged pull request. Each skill runs one stage: spec, plan, investigate, document, rebase, submit, review, revise, test, drift check, or cleanup after the merge. Eleven skills are shipped and one is planned. The plugin runs on Claude Code, Codex CLI, and any [Agent Plugins](https://agent-plugins.org/) client.

| Skill | What it does | Say |
| --- | --- | --- |
| **[/spec](./skills/spec)** | Turns a feature request into a product spec: goals, non-goals, and acceptance criteria with stable IDs. Later skills cite the IDs. | "/spec", "spec this out", "write a product spec". |
| **[/blueprint](./skills/blueprint)** | Plans a change after it checks every assumption against the code and the specs. The plan's first two sections are enough to accept or reject it. With `--artifact` it also builds an illustrated explainer of the plan. | "/blueprint", "plan this thoroughly", "deep plan". |
| **[/rca](./skills/rca)** | Finds the root cause of a failure: a repro, a timeline, a 5-whys chain with evidence, and a sweep for siblings. It proposes a symptom fix and a cause fix, and a way to prevent the class. | "/rca", "root cause", "5 whys", "why is this failing". |
| **[/repo-docs](./skills/repo-docs)** | Creates or extends `AGENTS.md` and `docs/`, so coding agents read the project's conventions instead of guessing them. | "document the project for coding agents", "add AGENTS.md". |
| **[/rebase](./skills/rebase)** | Replays and verifies commits against a new base. A direct invocation pushes with a lease on the original remote head unless you specify `--no-push`. | "rebase this branch on X", "move these commits onto the new base". |
| **[/submit](./skills/submit)** | Prepares commits and a draft PR. Checks and any authorized corrections run again before each push. Full submission includes PR updates and CI fixes. | "/submit", "open a PR", "push this up". Use it instead of `git push` or `gh pr create`. |
| **[/examine](./skills/examine)** | Reviews code and design for production risks. A direct invocation posts one report on the PR unless you specify `--no-post`. | "/examine", "review this PR", "check my PR before merge". |
| **[/revise](./skills/revise)** | Checks feedback against evidence. A direct invocation fixes accepted findings, replies and resubmits. Use `--verdict` for assessment alone. | "/revise", "address the review", "respond to the reviewer". |
| **[/e2e-test](./skills/e2e-test)** | Tests the product the way its user does: a web app in the browser, a CLI through its binary, a library through consumer programs. It reports each case as PASS, FAILURE, or BLOCKED, and fixes nothing. | "/e2e-test", "test it as the end user", "test it in the browser". |
| **[/drift](./skills/drift)** | Finds where the product and its specs disagree. It runs every criterion in the spec set against the product through its real surface, lists behaviour no criterion covers, and reports each with the run that shows it. Which side changes is the user's call. | "/drift", "drift check", "do the specs still match the product" |
| **[/next](./skills/next)** | Verifies the merge, inventories leftovers and recommends the next task. A direct invocation or cleanup request removes proven leftovers. | "/next", "merged, clean up", "what is next?" |
| **/implement** | Runs an approved blueprint step by step, with tests per step. This one is still on the drawing board. | Nothing yet. Progress is in [#27](https://github.com/korya/swd-skills/issues/27). |

In Claude Code, type the slash command or say one of the triggers. In Codex, every skill is a namespaced mention, such as `$swd:spec` or `$swd:submit`.

## What an invocation authorizes

A direct command runs the documented workflow within any limits you give.
When your words match a skill, the agent still follows it in
[safe mode](assets/authorization.md). It does the checks and requested local work.
It skips irreversible or externally visible actions unless you requested them.

| Request | Result |
| --- | --- |
| “Review this PR” | Local report. “Review and post” adds one comment. |
| “Rebase onto main” | Local rebase and verification. “Rebase and push” adds a leased push. |
| “What do you think of this feedback?” | Local verdicts. No fixes or replies. |
| “Just push” | Check and push existing commits. Report stale PR text or CI failures without changing either. |
| “Merged. What is next?” | Check the merge and recommend a task. No cleanup. |

These limits apply to retries and handoffs between skills. A narrower request also
limits a direct command. For example, `$swd:submit` with “just commit” stops after
the commit.

## Install

**Claude Code**, in the session:

```sh
/plugin marketplace add korya/swd-skills
/plugin install swd@swd
```

**Codex CLI**, in the shell, with Codex 0.145 or later:

```sh
codex plugin marketplace add korya/swd-skills
codex plugin add swd@swd
```

The first command registers `github.com/korya/swd-skills` as a marketplace. The second installs the plugin `swd` from the marketplace `swd`. The marketplace is named `swd` in `.claude-plugin/marketplace.json`, which is why the target is `swd@swd` and not the repo name.

## Update

**Claude Code**, in the shell:

```sh
claude plugin marketplace update swd
claude plugin update swd@swd
```

The first command refreshes the marketplace listing and leaves the installed plugin at its version. The second installs the new version. Restart Claude Code to load it. Claude Code does not update a third-party marketplace by itself, unless you turn auto-update on for it in `/plugin`.

**Codex CLI:**

```sh
codex plugin marketplace upgrade swd
```

The Codex command refreshes the Git snapshot and the installed copy under `~/.codex/plugins/cache/`. It works only for an unpinned marketplace. If you added the marketplace with `--ref <sha>`, re-add it without the ref.

## Host settings

One plugin serves every host. The application identifies the host, even if it runs a
different model. The cold read and commit instructions load [the guide](assets/hosts.md)
and only the matching profile. Unknown hosts and missing profiles use the fallback.

| Application | Reader model and effort | Source for optional assistant attribution |
| --- | --- | --- |
| [Claude Code](assets/hosts/claude-code.md) | Prefer Opus 5.6 at medium effort if both settings are available | Claude Code |
| [Codex](assets/hosts/codex.md) | Prefer GPT-6.3 Astra at medium effort if both settings are available | Codex |
| Other or unknown | Leave both settings to the host | No host default |

Each profile lists the reader model, effort and co-author source as key-value pairs.
If the host cannot apply the preferred model and effort together, the reader inherits both.
These preferences apply only to the independent cold read.

Explicit user and repository attribution rules apply first. The skill omits optional
attribution when it lacks a verified identity or attribution is disabled. A missing or
conflicting required identity stops the commit. This applies to `/submit` phase 2,
including commits from `/revise`.

Resolve the guide and profile links from the file that names them. The validator
checks the routes and limits the profiles to three settings.
The [manual host checks](evals/cold-read/README.md#check-host-selection) cover what
each agent actually reads and requests.

## Other hosts

The skills are portable, and the packaging is not. OpenCode, pi, Grok Build, and Muse Code read a `SKILL.md` with YAML frontmatter, but none of them installs this plugin. The `skills` CLI from [skills.sh](https://www.skills.sh/korya/swd-skills) copies the skills into the agent's skills directory:

```sh
npx skills add korya/swd-skills
```

Add `-a <agent>` to choose the agent and `-g` to install for every project. Without the CLI, clone the repo and point the agent at `skills/`.

| Host | Reads |
| --- | --- |
| OpenCode | `.opencode/skills/`, `.claude/skills/`, `.agents/skills/`, and the same paths under `~/` |
| pi | `~/.pi/agent/skills/`, `~/.agents/skills/`, `.agents/skills/` |
| Muse Code | `~/.agents/skills/`, `.agents/skills/`, or `muse skills import --from claude` |
| Grok Build | `.claude/` skills, `AGENTS.md`, hooks, MCP |

`~/.agents/skills/` is the nearest thing to a vendor-neutral location. Symlink `skills/*` there, and most of the table is covered.

Keep the full plugin tree available. A copy of `skills/` alone can lack the shared
assets and scripts. If a required file is missing, report the missing prerequisite.
Without the review brief, report that the cold read did not run.

## Develop

### Install from a checkout

```sh
git clone https://github.com/korya/swd-skills.git
```

**Claude Code:**

```sh
/plugin marketplace add /absolute/path/to/swd-skills
/plugin install swd@swd
```

Run `/reload-plugins` after you edit a skill.

**Codex CLI:**

```sh
codex plugin marketplace add /absolute/path/to/swd-skills
codex plugin add swd@swd
```

Codex copies the plugin into `~/.codex/plugins/cache/`, so your edits are not live. Re-run `codex plugin add swd@swd` after each edit, then start a new Codex session.

### Check before you push

```sh
python3 scripts/validate.py
python3 -m unittest discover -s tests
python3 scripts/prose-lint.py --strict README.md assets skills
```

The validator checks both manifests and every skill. The tests cover validation, prose lint, the guard hook, the eval graders' lint counts, and Git leases against a temporary remote. The linter checks the README, the assets, and the skills against the writing rules. CI runs all three. It also runs each host's own validator, and a lint of the skills against the Agent Skills spec.

Codex loads at most 8,000 bytes of a `SKILL.md`, frontmatter included, and drops the rest without a warning. It also cuts a description past 1,024 characters in its catalog ([#10](https://github.com/korya/swd-skills/issues/10)). The validator prints each skill's budget, warns from 90% of a limit, and fails the build past it. Keep `SKILL.md` a skeleton of steps, and put the depth into `references/` files that the skill reads at the step that needs them.

A release bumps the version in both `plugin.json` and `.claude-plugin/marketplace.json`, in `metadata.version` and in the plugin entry. The validator fails when the two files disagree. Codex reads the installed version from `plugin.json`, so a stale value stalls updates for Codex users.

### Layout

```
plugin.json          # Agent Plugins 1.0.0 manifest, read by Codex and other AP clients
.claude-plugin/
  marketplace.json   # marketplace manifest and plugin definition, read by Claude Code
skills/
  <name>/
    SKILL.md         # the core, under 8 KB, read whole by every host
    references/      # the depth, read at the step that needs it
hooks/
  hooks.json         # the Claude Code hooks the plugin installs with itself
  guard-pr.py        # PreToolUse: refuses a bare `gh pr create` unless /submit is running
assets/
  authorization.md   # scope for direct invocations and automatic matches
  hosts.md           # how to select one profile or use host defaults
  hosts/             # reader settings and attribution source for each host
  writing.md         # the writing rules for every skill and every document it produces
  cold-read.md       # the fresh-context review that /spec and /blueprint run before sign-off
  decisions.md       # the decision card: how a skill asks the user to decide
scripts/
  validate.py        # manifest and budget checks, run by CI on every push
  prose-lint.py      # mechanical check of the writing rules, run by CI on skills and assets
tests/               # validator, linter, guard hook, eval grader and Git workflow tests
evals/               # per-skill eval fixtures and benchmarks, in the skill-creator format
LICENSE              # AGPL-3.0-or-later
```

The plugin ships a single hook, and only Claude Code runs it. `hooks/guard-pr.py` refuses a bare `gh pr create` and tells the agent to run `/submit` instead. For authorized PR creation, `/submit` sets the `swd-submit` marker and removes its own marker on exit. Other skills leave it alone.

The marker lives in the repository's common git directory, which all worktrees of the repository share. The hook accepts the command while the marker exists and is under four hours old. It looks in the repository the command runs in. That is the directory of a literal `cd <dir>` before `gh pr create`, else the session's directory. It ignores heredoc bodies.

Hosts without the hook rely on the skill instructions. The marker grants no permission to create a PR.

Each host reads its own manifest. Claude Code reads `.claude-plugin/marketplace.json` and ignores `plugin.json`. Codex reads `plugin.json` first and rejects a wrong `$schema` outright. CI runs both hosts' own validators. `scripts/validate.py` adds the checks that neither host makes:

- the two manifests name the same version
- the marketplace lists exactly the skills in `skills/`
- every reference file is named in its `SKILL.md`, and every named file exists
- shared instructions avoid known host tools, model names and provider email addresses
- both host profiles exist, each has a route, and unknown hosts have a fallback
- every `SKILL.md` fits Codex's budget

Use a `markdown model-example` fence only for sample text that names a model.
The validator still checks tool names and provider addresses inside it. It checks
all three in ordinary code blocks.

`assets/writing.md` holds the writing rules for every skill and every document a skill writes. The claim comes first, sentences stay short, and each concept has one term. `scripts/prose-lint.py` checks the mechanical half of those rules. It warns when a text is over a length rule and fails only past a wider limit. CI runs it with `--strict` on the README, the assets, and the skills, so the plugin's own text meets the rules exactly.

Every skill but `/next` has an eval under `evals/` that measures a rewrite against the previous version. `/next` is new and has none yet. The cold read has its own eval, with planted defects and a benchmark of reader models.

`assets/cold-read.md` holds the cold read. `/spec` and `/blueprint` present their document first. Then one subagent with a fresh context reads the document and the repo, while the user reads too. It checks every claim against the code and paraphrases the document last. The author gives each finding a verdict, fixes the document, and tells the user what changed.

`assets/decisions.md` holds the decision card. A skill that needs a decision from the user writes it as a card that stands alone. The card holds the question, why it matters, the options with their consequences, a recommendation, and the default. All cards go in one block at the end of the message. A user who comes back from other work can answer without reading the thread.
