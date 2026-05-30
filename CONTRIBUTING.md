# Contributing

Thanks for your interest in relational-insight. A few things specific to this project:

## The two hard rules

1. **Never commit real people's data.** Only the synthetic `people/_example/` is tracked;
   all other `people/<alias>/` are git-ignored. Check `git status` before committing. PRs
   containing real names, real chat logs, or real reports will be rejected.
2. **Don't weaken the boundary guard.** `shared/boundary_rules.md` is the safety core.
   Changes that make it bypassable, or that add manipulation / pressure / surveillance
   capabilities, are out of scope (see `ETHICS.md`).

## Before you open a PR

```bash
pip install -r requirements.txt
python tools/validate_model_files.py    # expect: validate: OK
python -m pytest tests -q                # expect: all pass
```

## Conventions

- Conventional Commits: `type(scope): description`.
- Keep the framework **tool-free**: the run path must not require any external plugin,
  MCP server, or multi-model tool (those may only ever be optional enhancements).
- Theory cards cite **published literature only**; per-person observations stay in
  `people/<alias>/hypotheses.yml`, never in shared cards.
- Probabilistic language and competing hypotheses are non-negotiable framework norms.

## Good first contributions

- New theory cards (with `version`/`sources` frontmatter + `references.yml` entries).
- New signal tags (with taxonomy definitions).
- Doc translations.
- Adapters for other chat-export formats in `tools/prepare_context.py`.
