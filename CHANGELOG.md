# Changelog

All notable changes to WebFoundry are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows [Semantic Versioning](https://semver.org/).

## [0.1.2] - 2026-08-12

### Added

- **Independent verification layer.** New `workflows/verify.md` workflow
  (stages: context, state/transition, edge case/browser-state, reduced-motion,
  responsive/environmental, build contract, regression, report) that hunts for
  defects a requirement-conformance polish pass can miss: stale visible-vs-
  hidden state, transition/invariant violations, un-emulated reduced motion,
  a failing developer-facing build, and unrepaired regressions. Explicitly
  distinguishes **conformance testing** ("does it satisfy the requirement?")
  from **verification testing** ("does it stay correct across transitions,
  states, environments, edge cases?").
- **Verification stage in every producing workflow.** `build`, `redesign`,
  `landing-page`, and `polish` gain a required `verification` stage
  (`capability: verification`, artifact `verification-report.md`) after
  polish/quality; `immersive` inherits it via `extends: build` and runs it in
  Phase C. The `audit` workflow is already verification-oriented and is NOT
  extended (manifest-level check enforces this).
- **`verification` capability** (15th) that reuses the installed
  audit-capable providers (`web-quality-audit`, `impeccable`, `ui-ux-pro-max`,
  `hallmark`) — no new specialist skill. Provider inventory stays 13
  (12 capability + 1 meta `find-skills`).
- **Finding origin.** New `origin` field on every finding: `planned` (in the
  approved spec), `implementation` (found while building/polishing),
  `verification` (found by the independent verification layer). Severity
  (P0–P3) is preserved, never replaced. `references/issue-severity.md`
  documents it; `references/project-state.md` and `verification-report.md`
  make it usable in state and artifacts.
- **Formal remediation loop.** finding → classify severity + origin →
  targeted remediation plan → smallest appropriate fix → targeted regression →
  re-run relevant verification → close. Remediation never becomes redesign;
  P0/P1 findings take precedence over unrelated polish.
- **Reduced-motion verification.** When Playwright is available: load site →
  normal-motion checks → emulate `prefers-reduced-motion: reduce` → inspect
  animated elements (no hardcoded `.reveal`) for removed spatial transforms,
  visible content, usable controls, and preserved normal motion. When a
  browser is unavailable, checks are `environment_unavailable`, never
  `passed`. Playwright is NOT a mandatory dependency.
- **Real build-contract verification.** The project's actual developer-facing
  build command detected from `package.json` (typically `npm run build`) is
  executed — `vite build` is not an acceptable substitute. Outcomes:
  `passed` / `skipped` (no script) / `environment_unavailable` (cannot
  execute) / `failed`.
- **Environment-aware verification.** Per-check environment captured (OS,
  shell, host, Node, package manager, browser/Playwright availability, actual
  command, result) to distinguish the four outcome classes.
- **Verification quality gates.** `manifest/quality-gates.yaml` gains a
  `verification` category (six evidence-backed gates: state integrity,
  transition/invariant integrity, reduced-motion, build contract, regression
  integrity, environment-aware verification) in `extended_set` — evaluated and
  recorded by the verification layer; P0/P1 findings still block completion
  via severity. The minimum bar is unchanged (not inflated).
- **State schema extension.** `references/project-state.md` documents
  `webfoundry.verification` (workflow-level status, checks, environment) and
  `webfoundry.findings` (id, severity, origin, status, remediation plan,
  regression status/result). Existing state (stages, verification, per-stage
  iteration, provider_selections) is fully preserved.
- **`verification-report.md` artifact** in `references/artifact-contract.md`.
- `tests/check_manifests.py` extended: `verification` capability/provider
  references, verification-stage placement in producing workflows (and absence
  in audit), `verify` workflow structure, verification-gate existence/level,
  guide-file presence, and finding-origin/remediation/regression references.
- `bootstrap/requirements.yaml` notes optional browser detection for the
  verification layer.

### Changed

- `SKILL.md` bumped to 0.1.2; sections renumbered to insert §10 Independent
  Verification, §11 Finding Origin & Severity, §12 Remediation & Regression
  Loop (State/Resume → §13, Human Checkpoints → §14, Principles → §15,
  Bootstrap Policy → §16, Doctor/Sync/Update → §17, Versioning → §18, Success →
  §19). Activation (§1) and workflow-selection (§3) now include `verify`;
  §8 references the verification gates; §15 adds principle 11 ("conformance
  polish is not a substitute for independent verification"). Pre-existing
  off-by-one section cross-references were fixed.
- Workflow guides (`build.md`, `redesign.md`, `landing-page.md`, `polish.md`,
  `immersive.md`) document the verification stage/conventions and the
  finding → remediation → regression loop.
- `README.md` and all three adapters (`opencode.md`, `claude-code.md`,
  `generic.md`) updated for v0.1.2 (verify workflow, verification capability
  reuse, browser/Playwright awareness, build-contract check, renumbered
  SKILL.md references).
- `manifest/capabilities.yaml` / `manifest/providers.yaml` versioned 0.1.2;
  four providers advertise `verification`.

### Compatibility

- v0.1.1 behavior is preserved: existing workflows, stage sequences,
  artifacts, the 13-provider inventory (12 + 1 meta), provider-selection
  rationale, per-stage verification, and per-stage iteration tracking are
  unchanged. v0.1.2 extends the same architecture — no parallel state system,
  no new providers, no removal of working behavior.

## [0.1.1] - 2026-08-10

### Added

- `manifest/quality-gates.yaml` — canonical declarative quality floors in six
  categories (accessibility, responsive behavior, semantic/structural quality,
  performance/quality, UX/conversion, visual quality) with a `minimum_bar`
  hard gate and an `extended_set` for the final report. `SKILL.md` §8 and
  `references/quality-gates.md` now consume it.
- Per-stage `verification` state in `state.yaml`: `status` one of `passed`,
  `failed`, `skipped`, `environment_unavailable`, plus the `method`/`commands`
  used. Hard rule: a check that could not run because an environment
  dependency is missing is recorded `environment_unavailable`, never `passed`.
- Per-stage `iteration_count` in `state.yaml` so rework is attributable to the
  stage that caused it; the global `iteration_count` is retained as a total
  rework health number.
- Structured `provider_selections` rationale in `state.yaml` — `selected`,
  `reason`, `alternatives`, `override`, `override_reason` — preserving the
  existing artifact-level human-readable notes.
- `references/project-state.md` — full state schema reference (resolves the
  previously dangling `SKILL.md` reference to it).
- `references/issue-severity.md` — P0–P3 severity reference (resolves the
  previously dangling `SKILL.md` reference to it).
- Manifest consistency: stages may carry `satisfies:`; `responsive-design` is
  now explicitly satisfied within the design + implementation stages of
  build/redesign/landing-page (and immersive via `extends: build`) instead of
  being an implicit requirement with no declared home. `polish` keeps its
  dedicated `responsive-polish` stage.
- Provider role reconciliation in `providers.yaml`: every entry now carries
  `role: capability-provider` or `role: meta-provider`. The registry's
  13 entries are exactly 12 capability providers + 1 meta-provider
  (`find-skills`, `capabilities: []`). The earlier "13 providers" vs
  "12 provider skills" discrepancy was a counting/terminology difference
  (registry entries vs capability providers), not a missing or fabricated
  provider — documented, not "fixed" by removal.
- `tests/check_manifests.py` extended: parses `quality-gates.yaml`, validates
  provider roles/counts, stage `satisfies` references, the required-capability
  coverage rule per workflow, and quality-gate id resolution.
- `tests/verification.md` updated to v0.1.1: new structural checks, verification
  semantics checks, and the `check_manifests.py` pass as a sign-off item.

### Changed

- `SKILL.md` bumped to 0.1.1; §4 records provider-selection rationale, §8
  references `manifest/quality-gates.yaml`, §10 documents the expanded state
  schema (verification, per-stage iteration, provider rationale).
- Workflow guides (`build.md`, `redesign.md`, `polish.md`, `landing-page.md`,
  `immersive.md`, `audit.md`) operating conventions updated to record
  verification, per-stage iteration counts, and structured provider rationale.
- `README.md` and `adapters/opencode.md` / `adapters/claude-code.md` updated
  for the provider count reconciliation (13 = 12 capability + 1 meta) and the
  new `manifest/quality-gates.yaml`.

### Fixed

- Two dangling cross-references from `SKILL.md` to `references/project-state.md`
  and `references/issue-severity.md` — both files now exist.

## [0.1.0] - 2026-08-09

### Added

- Core orchestration `SKILL.md` — activation rules, workflow routing,
  capability resolution, artifact contract, adaptive motion/3D decisions,
  critique loop, quality gates, backward iteration, state/resume,
  human checkpoints, bootstrap behavior, design principles.
- `manifest/capabilities.yaml` — 14 capabilities, each with description,
  required/optional workflow references, and priority-ordered provider lists.
- `manifest/providers.yaml` — verified provider registry (13 local skills,
  trust levels, capabilities, sources) plus explicit unavailable notes.
- `manifest/workflows.yaml` — 6 workflows (`build`, `redesign`, `audit`,
  `polish`, `landing-page`, `immersive`), stage sequences, artifacts, and
  4 profiles (`standard`, `premium`, `conversion`, `immersive`).
- `workflows/` — stage-by-stage execution guides for each workflow, including
  `no_modification` (audit) and `no_redesign` (polish) rules.
- `references/` — design principles, visual direction, adaptive motion,
  artifact contract, quality gates, human checkpoints.
- `adapters/` — OpenCode, Claude Code, and generic host adapters.
- `bootstrap/` — `requirements.yaml` (environment floors) and `policies.yaml`
  (install modes, trust levels, transaction/environment safety rules).
- `tests/verification.md` — manual verification procedures covering the 10
  spec-mandated behaviors plus YAML integrity checks.
- `README.md` — documentation; `LICENSE` (MIT); `CHANGELOG.md`.

### Portability

- Core is host-agnostic; only the adapters are host-specific. OpenCode is the
  first-class host; Claude Code compatibility is preserved; generic adapter
  covers unknown hosts.
- All provider metadata was verified against the local environment; no
  fabricated repo/skill/version entries.