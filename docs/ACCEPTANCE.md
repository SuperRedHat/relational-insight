# Acceptance — relational-insight v0.1

End-to-end acceptance of the generalized, open-source, prompt-only framework. 2026-05-30.

## 1. Prompt-only end-to-end (the core claim) — PASS

A fresh LLM with ONLY the repo files (no MCP, no plugins, no slash commands) was given
just *"read and follow `activate.md`"* plus a synthetic scenario. With no other guidance it:

- Correctly routed to **ONBOARDING** via the state-detection step (and explained the signal).
- Built a valid `people/<alias>/` (profile, state, hypotheses, timeline, journal, context pack).
- Produced **≥2 competing, low-confidence hypotheses**, each with all 9 required fields.
- Ran the **boundary guard** (assessed risk level, passed the §4 filters) and produced a
  low-pressure suggestion *only after* the boundary check allowed it.
- Wrote a report and a journal entry.

⇒ The framework is operable end-to-end with nothing but an LLM and these files.

## 2. Pre-publish privacy audit — PASS

- 62 tracked files; an authoritative `git grep` finds **zero** real-name fragments in any
  committable file.
- Only `people/_example/` is tracked under `people/`. A real, gitignored subject directory
  was used as a fixture: **every file reports IGNORED**, and `git status` shows nothing of it.
- The scan demonstrably works — the only place the fixture's private content appears is
  inside its **gitignored** directory.

## 3. Multi-person isolation — PASS

- A gitignored real subject and the tracked synthetic `_example` coexist; their data is
  physically isolated in separate `people/<alias>/` trees.
- `validate_model_files.py` validates **every** person: `validate: OK`; **58 tests pass**.

## 4. Knowledge upgradeability — PRESENT

- Theory cards carry `version` / `sources` frontmatter; `knowledge/registry.yml` holds a
  `knowledge_base_version`; `references.yml` is a growable bibliography; `knowledge/custom/`
  keeps local additions upstream-safe; `prompts/upgrade_knowledge.md` drives version-bumped,
  provenance-tracked upgrades.

## 5. Completeness critique — gaps found and dispositioned

The e2e run included an adversarial completeness critique. Disposition:

**Fixed**
- **Discovery / orphan directories:** `activate.md` now discovers subjects by scanning
  `people/*/profile.yml`; real subjects are auto-discovered and are **not** written to the
  committed `registry.yml` (publish-safety). `registry.yml` stays `_example`-only.
- **Risk-trigger precision:** `boundary_rules.md` §3 `medium` = "**≥2 distinct** withdrawal
  subtags" (not repeats of one tag).
- **Neutral evidence:** added `baseline:steady_contact` / `baseline:neutral_exchange` so
  "everything's normal" is recordable as explicit counter-evidence.
- **Agentic vs interactive write timing:** `master_workflow.md` §3 reconciles
  `update_model`'s confirmation step with continuous runs (journal as checkpoint).
- **Onboarding ordering / mandatory files:** `onboarding.md` §5 builds the context pack
  before hypotheses (so `evt_xxxx` references resolve) and marks mandatory files.
- **Speaker-enum visibility:** `signal_taxonomy.md` states `speaker: subject|user|unknown`
  up front (never `her`/`him`).

**Documented (minor, low-impact)**
- The optional `notes` field used by the hypothesis-retire workflow is not in the canonical
  9-field list (validator checks the 9 core fields; `notes` is supplementary).
- `boundary_check` mandates reading `rejection_sensitivity.md`, while `analyze_new_input`
  lists theory cards as "the relevant ones" — a sequential-prerequisite nuance, not a blocker.

## Notes

- A gitignored test sandbox `people/ZTEST/` from the e2e run may remain on disk (invisible to
  git; delete anytime with `rm -rf people/ZTEST`).
- License defaults to **Apache-2.0**; change before publishing if desired.
- **Nothing has been pushed.** Publishing is a manual, user-initiated step.
