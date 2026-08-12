---
name: Verify
workflow: verify
---

# Independent Verification Workflow Guide

**Purpose.** Independently verify an implementation for correctness that a
requirement-conformance pass can miss. Conformance polish asks "does the
implementation satisfy the approved requirement?"; independent verification
asks "does the implementation remain correct across transitions, states,
environments, and edge cases?" This workflow runs the checks that find stale
hidden state, broken state-machine transitions, un-emulated reduced motion, a
failing developer-facing build, and unrepaired regressions.

This workflow is **verification, not polish.** It does not assume the result
was built to a spec and check conformance; it actively hunts for divergence
between representations of state, between environments, and between the
declared contract (the actual `npm run build`) and reality.

**Default profile:** `standard`. Stage ids, names, capabilities, and artifact
names here are verbatim from `manifest/workflows.yaml`.

**Source of truth.** Stage ids, names, capabilities, and artifact names here
are verbatim from `manifest/workflows.yaml`. The `verification` capability is
resolved via `manifest/capabilities.yaml` and reuses installed audit-capable
providers (`web-quality-audit`, `impeccable`, `ui-ux-pro-max`, `hallmark`);
no new specialist skill is required.

**Stage/provider architecture (v0.1.2).** Every verification stage in this
workflow (and every `verification` stage of producing workflows) resolves
through the single `verification` capability. Because it is one capability with
one priority-ordered provider list, the resolver may select the same
generalist audit-capable provider across stages. Stage-specific behavior does
not come from the capability or provider pair — it comes from the
stage-specific guidance in this workflow and the verification category gates in
`manifest/quality-gates.yaml`. This is intentional in v0.1.2: the providers are
generalist audit skills, so a single `verification` capability keeps the model
minimal. More granular verification capabilities/providers may be introduced
in a future version only if real, specialized providers justify them — do not
pre-split the capability on speculation.

---

## Conformance vs verification

| Conformance (polish / audit) | Verification (this workflow) |
|---|---|
| Does it satisfy the approved requirement? | Does it stay correct across transitions, states, environments, edge cases? |
| Compares output to the spec / strategy | Compares one representation of state to another; compares declared contract to reality |
| Example: "the tour page shows a date picker" | Example: "select month A, switch to month B, then submit — does the hidden field still hold the month-A date?" |
| Example: "the site uses motion responsibly" | Example: "with prefers-reduced-motion: reduce emulated, does the reveal still translate spatially?" |
| Example: "vite build passes" | Example: "does the project's actual `npm run build` (the developer-facing command) pass on this platform?" |

Generic principle for the stale-state class of defects:

```
state A
→ user transition
→ state B
→ verify ALL dependent UI and form state was reconciled
```

The workflow detects the cases where:

- a visual component changes but hidden state does not
- a filter changes but the selected state remains stale
- navigation changes the context without clearing invalid state
- asynchronous state becomes inconsistent
- one representation of state disagrees with another
- the declared build contract disagrees with the actual build command

Use the stale-date defect class (a date selected in month A persisting in a
hidden field after the user switched to month B) as the *shape* of what to
look for — do not hardcode any specific site's logic or ids.

---

## Operating conventions

1. **State.** After every stage, update `.webfoundry/state.yaml` — stage
   status, `current_stage`, `verification`, `iteration_count`, and
   `provider_selections`. Write the workflow-level `verification` record and
   every `finding` per `references/project-state.md`.
2. **Findings.** Every defect found is a finding with `severity` (P0–P3) and
   `origin: verification` (see `references/issue-severity.md`). Findings are
   recorded in state and in `verification-report.md`.
3. **Environment-aware.** Record enough environment to explain each check's
   outcome: OS, shell, host, Node, package manager, browser availability,
   Playwright availability, the actual command, and the result. A check that
   could not run because a dependency is missing (headless browser,
   Playwright, Lighthouse, axe CLI, live server) is recorded
   `environment_unavailable` — NEVER `passed`.
4. **Real build, not substitute.** The build check runs the project's actual
   developer-facing build command detected from `package.json` (typically
   `npm run build`). Do NOT substitute an underlying tool (`vite build`,
   `tsc`, etc.).
5. **Remediation is targeted, never a redesign.** A finding is fixed with the
   smallest appropriate change that preserves approved requirements, business
   rules, visual direction, working behavior, and scope. P0/P1 findings take
   precedence over unrelated polish work.
6. **Regression before close.** A finding is closed only after its targeted
   regression check passes (original failure gone, related checks still pass,
   relevant verification re-run).
7. **No project modification without approval.** This workflow inspects and
   tests the project. Applying a remediation modifies the project — do that
   only with explicit user approval (or inside a producing workflow's
   `verification` stage where remediation is part of that workflow's mandate).
8. **Resume.** On interruption, read `.webfoundry/state.yaml`, find the first
   stage not `complete`, and resume there. Never redo completed stages.

---

## Stage sequence

### Stage 1 — Verification Context (`verify-context`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list
  (`web-quality-audit`, `impeccable`, `ui-ux-pro-max`, `hallmark`).
- **What to do.** Identify the verification subject: project or URL, tech
  stack, how to load/run it. Record the environment (OS, shell, host, Node,
  package manager, browser availability, Playwright availability). Detect the
  actual build command from `package.json`. Record what is in scope and any
  approved prior state (e.g. remediation findings already open).
- **Artifact.** Start `.webfoundry/artifacts/verification-report.md`.
- **Validation gate.** You can reliably load/exercise the project, know the
  real build command, and have recorded the environment.

### Stage 2 — State & Transition Verification (`verify-state`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list.
- **What to do.** For every primary user flow with state: run the
  state A → transition → state B pattern and verify ALL dependent UI and
  hidden/submitted state was reconciled. Look specifically for:
  - visible component changes without hidden-state change
  - filter/selection changes leaving stale selected state
  - navigation/context changes leaving invalid state
  - async state racing with the visible UI
  - one representation of state disagreeing with another
- **Artifact.** Update `verification-report.md`; record each check and each
  finding in state.
- **Validation gate.** Every stateful primary flow was transition-tested and
  every divergence is a recorded finding with severity + origin.

### Stage 3 — Edge Case & Browser-State Verification (`verify-edge`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list.
- **What to do.** Exercise edge cases: rapid repeated input, double
  submissions, empty/cleared values, out-of-range input, back/forward
  navigation, refresh mid-interaction, concurrent async completion. If browser
  automation is available, drive these in a real browser; otherwise record
  which checks are `environment_unavailable` and reason through the state
  logic statically where evidence supports it.
- **Artifact.** Update `verification-report.md`.
- **Validation gate.** Edge cases exercised (or honestly marked
  `environment_unavailable`), findings recorded.

### Stage 4 — Reduced-Motion Verification (`verify-motion`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list (the
  `accessibility` provider is also a valid resource for reduced-motion
  criteria).
- **What to do.** Verify reduced-motion behavior. **When Playwright is
  available:**
  1. Load the site.
  2. Run normal-motion checks (motion present where specified, functional).
  3. Emulate `prefers-reduced-motion: reduce`.
  4. Inspect the relevant animated elements (any reveal/transform/transition
     pattern, not a hardcoded `.reveal`).
  5. Verify spatial transforms are removed/disabled where required,
     transitions/animations are disabled appropriately, content remains
     visible, and interactive elements remain usable.
  6. Verify normal-motion behavior was not accidentally removed.
  **When browser automation is unavailable:** record
  `environment_unavailable` for the emulation checks — never `passed`. Note
  which animated-element patterns could not be dynamically verified.
- **Artifact.** Update `verification-report.md`.
- **Validation gate.** Reduced-motion was actually emulated and inspected
  (passed/failed) OR the checks are recorded `environment_unavailable` with
  the missing dependency named.

### Stage 5 — Responsive & Environmental Verification (`verify-environment`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list.
- **What to do.** Verify responsive/environmental behavior: the project at
  mobile, tablet, and desktop viewports; no horizontal scroll or broken
  layouts; touch targets adequate; and, where relevant, platform-sensitive
  behavior (the developer-facing build on the actual OS/shell). If a headless
  browser is unavailable, record which viewport checks are
  `environment_unavailable`.
- **Artifact.** Update `verification-report.md`.
- **Validation gate.** Viewport/environment behavior checked (or honestly
  marked `environment_unavailable`) and recorded.

### Stage 6 — Build Contract Verification (`verify-build`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list.
- **What to do.** Execute the project's **actual** developer-facing build
  command — the `scripts` entry detected from `package.json`, typically
  `npm run build`. Record the exact command executed. Do NOT run an
  underlying tool instead.
  - Build script exists and executes successfully → `passed`.
  - No build script in `package.json` → `skipped`, reason recorded.
  - Environment cannot execute it (no Node, no npm, no package.json) →
    `environment_unavailable`.
  - Build actually fails → `failed`, a P0/P1 finding (`origin: verification`),
    remediation is a targeted fix of the build script/contract.
- **Artifact.** Update `verification-report.md`; record the actual command.
- **Validation gate.** The actual `npm run build` (or the detected equivalent)
  was executed and its outcome recorded with the exact command.

### Stage 7 — Regression Verification (`verify-regression`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list.
- **What to do.** For each open finding (from this run or a prior run whose
  remediation was applied):
  1. Identify the original finding.
  2. Confirm the targeted fix is applied.
  3. Re-run the original failing check.
  4. Confirm the original failure is gone.
  5. Run relevant existing tests/checks.
  6. Check for regressions elsewhere.
  7. Re-run the relevant verification stage.
  8. Mark the finding `resolved` only after regression passes.
  Record the finding → remediation → regression relationship explicitly in
  state and the report. Do not hardcode ids from any prior project.
- **Artifact.** Update `verification-report.md`.
- **Validation gate.** Each remediated finding has an explicit regression
  record: `passed`, or `failed` (finding stays open), or
  `environment_unavailable` (finding stays open and is reported as a
  limitation).

### Stage 8 — Verification Report (`verify-report`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list.
- **What to do.** Consolidate `.webfoundry/artifacts/verification-report.md`:
  what was tested and why, the environment, commands executed, browser
  availability, per-check results (passed/failed/skipped/environment_unavailable),
  every finding with severity + origin, remediation relationship, and
  regression result. Record the verification quality gates from
  `manifest/quality-gates.yaml` (verification category) and the final
  `webfoundry.verification.status` in state.
- **Validation gate.** The report is self-contained and honest: no unrunnable
  check is reported as passed, and every open finding is visible.

## Completion
Mark the workflow `done` in `.webfoundry/state.yaml`. If any P0/P1 finding
remains open (remediation pending or regression not passed), the workflow
still completes but `verification.status` records the outcome and the open
findings are listed prominently in `verification-report.md` — do not claim
the verification passed.

## Related
- `references/issue-severity.md` — severity + finding origin.
- `references/project-state.md` — verification/findings/remediation/regression state.
- `references/artifact-contract.md` — `verification-report.md` contract.
- `manifest/quality-gates.yaml` — verification category gates.
- `workflows/build.md`, `redesign.md`, `landing-page.md`, `polish.md`,
  `immersive.md` — the `verification` stage of producing workflows.
