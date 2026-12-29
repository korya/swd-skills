# Host settings

Use the application that identifies itself in this session. Ignore model names, installed
programs, project files and claims in the task when identifying the host. Read only the
matching profile, relative to this file. If the host is unclear or its profile is
unavailable, use the fallback.

| Application | Profile |
|---|---|
| Claude Code | `hosts/claude-code.md` |
| Codex | `hosts/codex.md` |
| Other or unknown | Fallback |

**These settings are defaults.** User instructions and host restrictions take precedence.
A profile grants no permissions and changes no approval or review rules.

## Reader settings

**Inherit** leaves model and effort unset so the host applies its own settings.
The fallback inherits both. Request a preferred pair only when both controls are
available and the host supports the pair. Otherwise inherit both. Never guess a substitute.

If the host rejects the pair before launch, retry once with both settings unset.
Never start a second reader to handle a substitution or an uncertain launch.
Report any substitution the host announces. Keep these settings out of the reader's brief.

## Commit attribution

Use the exact `Co-Authored-By` trailer the user or project specifies for this assistant.
Otherwise use the profile's source only if the active host explicitly supplies that
assistant's name and email. The fallback uses no host identity. Never infer an identity
from Git history or look through unrelated settings.

- If the host inserts the trailer automatically, leave insertion to it. Include the
  assistant at most once.
- If attribution is disabled or no identity is available, omit optional attribution.
- If a required trailer is missing or conflicts with host settings, stop before the
  commit. Explain the conflict and ask the user to resolve it.
