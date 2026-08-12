# Project State

## Purpose

Project state lives at `<project>/.webfoundry/state.yaml` and is the machine-
readable record of a WebFoundry run: which workflow, which stage we are on,
what each stage resolved, how each stage verified, and how many times each
stage had to iterate. Later stages read state as well as artifacts; a resumed
run reconstructs itself from `state.yaml` alone. State mirrors the stage
clocks declared in `manifest/workflows.yaml`, so every key below has a
canonical source in the manifests.

This reference is the schema for the `webfoundry:` block. It is the home for
the v0.1.1 additions (per-stage verification, per-stage iteration tracking,
structured provider-selection rationale) and the v0.1.2 additions (independent
verification state, findings with severity + origin, remediation + regression
state, environment-aware verification).

## Top-level schema

```yaml
webfoundry:
  version: 0.1.2
  workflow: build            # id from manifest/workflows.yaml
  profile: standard          # standard | premium | conversion | immersive
  status: in-progress        # in-progress | done | failed
  current_stage: visual-direction
  iteration_count: 0         # global rework counter across stages (see below)
  stages:                    # one entry per workflow stage id
    discovery: { status: complete, artifact: artifacts/business-brief.md,
                 verification: { status: passed, method: "artifact validated" },
                 iteration_count: 1 }
  provider_selections:       # structured rationale (v0.1.1)
    visual-direction:
      selected: web-visual-direction
      reason: highest-priority installed provider for visual-direction
      alternatives: [hallmark, ui-ux-pro-max, frontend-design, impeccable]
      override: null
      override_reason: null
  environment:
    os: windows
    shell: powershell
    host: opencode
    node: "24.11.0"
    git: "2.50.1"
```

## Stage state (per stage)

Each workflow stage gets one entry under `webfoundry.stages`, keyed by the
stage `id` from `manifest/workflows.yaml`.

| Key | Meaning |
|---|---|
| `status` | `pending`, `in-progress`, `complete`, `skipped`, `failed` |
| `artifact` | relative path to the artifact this stage produced (if any) |
| `verification` | structured result of the stage's validation gate (below) |
| `iteration_count` | how many times this stage re-ran (rework) before `complete` |

### Verification state (v0.1.1)

Every stage that can be mechanically or procedurally checked records a
`verification` block. The `status` field is a controlled vocabulary:

| `verification.status` | Meaning |
|---|---|
| `passed` | the check ran and met its criteria |
| `failed` | the check ran and did not meet its criteria |
| `skipped` | the stage was not executed (optional stage not justified) |
| `environment_unavailable` | the check could NOT run because a required environment dependency (headless browser, Lighthouse, axe CLI, live server, etc.) is missing |

**Hard rule:** a check that could not run because an environment dependency
is missing MUST be recorded as `environment_unavailable`. It MUST NEVER be
recorded as `passed`, even when the underlying stage otherwise looks fine.
Recording an unrunnable check as passed is a false claim of verification and
is a P0 orchestration defect. The `method`/`commands` fields record what was
run (or would have been run) so the gap is auditable:

```yaml
verification:
  status: environment_unavailable
  method: "static WCAG AA proxy (check_a11y.py); axe CLI unavailable"
  commands: ["python .webfoundry/scripts/check_a11y.py", "npx @axe-core/cli"]
```

### Iteration state (v0.1.1)

Each stage carries its own `iteration_count`: the number of times the stage
was executed before reaching its validation gate. This shows exactly which
stage caused rework (e.g. the critique stage iterating 3 times, or
implementation iterating twice after a backward-iteration return).

The global `webfoundry.iteration_count` remains and records the total number
of stage executions minus the number of stages (i.e. total rework across the
run). It is useful as a one-line health number; the per-stage counts are the
diagnostic. Both are written to the final report.

## Independent verification state (v0.1.2)

The independent verification layer records its run under
`webfoundry.verification` and every finding under `webfoundry.findings`.
This state is produced by the `verify` workflow and by the `verification`
stage of producing workflows (build, redesign, landing-page, immersive,
polish). It preserves, never replaces, the existing stage `verification`
blocks (v0.1.1) — this is the *workflow-level* verification record, distinct
from each stage's own `verification` block.

### Workflow-level verification record

```yaml
verification:
  status: in-progress        # pending | in-progress | passed | failed
  checks:                    # one entry per check run or attempted
    - id: state-transitions
      what: "user transition reconciles hidden form state"
      why: "stale hidden state was a P1 finding class in v0.1.1 validation"
      status: passed         # passed | failed | skipped | environment_unavailable
      method: "Playwright transition + DOM/form read-back"
      commands: ["npx playwright test ..."]
      result: "month-B date present in hidden input after switch"
  environment:
    os: windows
    shell: powershell
    host: opencode
    node: "24.11.0"
    package_manager: npm
    browser_available: true
    playwright_available: true
    actual_command: "npm run build"
```

The `environment` block captures what distinguishes the outcome classes:
`passed` / `failed` / `skipped` / `environment_unavailable`. When a check
needs a capability the environment lacks (headless browser, Playwright,
Lighthouse, axe CLI, live server), the check MUST be recorded
`environment_unavailable` with the missing dependency named in `method` —
never `passed`.

### Findings, origin, remediation, regression (v0.1.2)

Each finding is keyed by its id under `webfoundry.findings`. Severity follows
`references/issue-severity.md` (P0–P3); `origin` is one of `planned`,
`implementation`, or `verification` (see issue-severity.md). Every finding
carries its remediation and regression state so the relationship
finding → remediation → regression is explicit:

```yaml
findings:
  F-001:
    severity: P1
    origin: verification
    status: open               # open | in-progress | resolved
    title: "stale hidden date after month switch"
    evidence: "visible card updated; hidden input kept month-A value"
    checks: [state-transitions]   # verification checks that surfaced it
    remediation:
      status: planned          # planned | in-progress | applied
      plan: "reconcile hidden input on the same handler that updates the card"
      commands: ["npm run build", "npx playwright test ..."]
    regression:
      status: pending          # pending | passed | failed | environment_unavailable
      result: null
```

Rules:

- `severity` is one of `P0`, `P1`, `P2`, `P3`; it is preserved and never
  replaced by `origin`.
- `origin` is one of `planned`, `implementation`, `verification`.
- `status` transitions: `open` → `in-progress` → `resolved`. A finding is
  `resolved` ONLY after its `regression.status` is `passed` (or the finding
  is explicitly accepted as `P3`/known limitation and reported).
- `remediation.status`: `planned` → `in-progress` → `applied`. The
  remediation targets the smallest appropriate fix and must not become a
  redesign (preserve approved requirements, business rules, visual direction,
  working behavior, and scope — see `workflows/verify.md`).
- `regression.status`: `pending` → `passed` / `failed` /
  `environment_unavailable`. `environment_unavailable` means the regression
  check could not run (no browser, no build, etc.) — the finding is NOT
  resolved on that basis; report it as an open limitation.
- P0/P1 findings take precedence over unrelated polish work.

## Provider selection rationale (v0.1.1)

`webfoundry.provider_selections` maps capability name → structured resolution:

```yaml
provider_selections:
  <capability>:
    selected: <provider-id>          # the provider that was invoked
    reason: <why it was selected>    # e.g. highest-priority installed provider
    alternatives: [<provider-id>, ...]  # installed alternatives considered (optional)
    override: null                   # set to a provider-id when the orchestrator
                                     # overrode the top recommendation
    override_reason: null            # why it was overridden (brand fit, evidence, etc.)
```

Rules:

- `selected` MUST always be present for a resolved capability.
- `reason` SHOULD be recorded; at minimum "first installed provider in
  `manifest/capabilities.yaml` order".
- `alternatives` are the installed providers that were skipped in priority
  order; record when the selection was not the priority-1 provider, or when
  more than one provider was installed.
- `override`/`override_reason` record when the orchestrator deliberately did
  NOT take the top priority-ordered provider (or the provider's own
  recommendation) because of brand fit, evidence, policy, or a human
  checkpoint. The Northstar smoke test's "ui-ux-pro-max returned an off-brand
  default; orchestrator overrode it" is the canonical example.
- Preserve human-readable provider notes in the artifact
  (`business-brief.md` Provider Note, `motion-spec.md` justification, etc.).
  This block is structured state that complements, and never replaces, those
  artifact-level notes.

## Lifecycle

1. Bootstrap creates `.webfoundry/state.yaml` with `webfoundry.version`,
   `environment`, and every stage of the chosen workflow as `pending`.
2. Each stage flips `status`, writes its artifact path, records
   `verification`, and increments its own `iteration_count` when it re-runs.
3. Provider resolution writes `provider_selections`.
4. Resume reads `state.yaml`, finds the first stage not `complete`, and
   resumes there using the stored artifact — never redoing completed stages.
5. On the `verification` stage / `verify` workflow, write
   `webfoundry.verification` and `webfoundry.findings` (v0.1.2).

## Failure handling

- **Recoverable** (missing image, temp command failure, build warning): fix
  and retry in-place, log the recovery; the stage's `iteration_count` and
  `verification` reflect the retry.
- **Design failure** (visual direction off, wrong mobile layout, poor CTA
  hierarchy): return to the responsible earlier stage (backward iteration),
  re-run that stage and the affected downstream stages, and bump those stages'
  `iteration_count`.
- **Verification finding (v0.1.2)** — an independent verification check finds
  a defect (stale state, transition violation, reduced-motion leak, failing
  actual build): record the finding with severity + origin, apply the smallest
  targeted remediation, run the targeted regression, re-run the relevant
  verification check, and close the finding only after regression passes
  (`workflows/verify.md`).
- **Hard failure** (required capability unavailable and not installable,
  inaccessible project, unrecoverable build): stop, set `status: failed`,
  explain the blocker in `final-report.md`. Do NOT pretend to succeed.
