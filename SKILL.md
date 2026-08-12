---
name: webfoundry
description: >-
  Portable AI website design & development orchestrator. Builds, redesigns,
  audits, polishes, verifies, and refines websites by routing workflows
  through specialized skills. Use when the user asks to build a website for a
  business, redesign/improve an existing website, audit a site without
  changing it, independently verify an implementation, create a landing page,
  or craft an immersive experience.
---

# WebFoundry — AI Website Design & Development Orchestrator

Version: **0.1.2**

WebFoundry is a **portable master skill / orchestrator**. It does not contain
every design capability itself. It understands the business, determines the
appropriate design strategy, resolves the required capabilities, routes to
specialist skills, inspects the result, critiques it, independently verifies
it, and iterates until a polished, verified production-ready result is
delivered.

> **Read `README.md` first** for the full system overview. Every file under
> `manifest/`, `workflows/`, `references/`, `adapters/`, and `bootstrap/` is
> part of the package — this SKILL.md is the orchestration brain, not the
> whole system.

---

## 1. When To Activate

Activate when the user asks to:

- **Build** a website for a business ("Build a website for this business:")
- **Redesign** an existing website ("Redesign this existing website:")
- **Audit** a website without modifying it ("Audit this website:")
- **Polish** an existing website ("Polish this website:")
- **Verify** an implementation independently ("Verify this website",
  "Check the state handling", "Does the build actually work?")
- Create a **landing page** / marketing page / campaign page
- Create an **immersive** / cinematic / 3D experience
- **Continue** a previously started WebFoundry workflow ("Continue WebFoundry")

Do **not** activate for:

- Backend-only tasks, APIs without a web frontend, or non-web software
where WebFoundry's design pipeline adds nothing
- Plain single-file bug fixes with no design context

---

## 2. Bootstrap Check (First Run In A Project)

Before starting any workflow, run the bootstrap sequence once while noting
its results. If `.webfoundry/state.yaml` already exists, skip bootstrap
(resume path, section 13). See `bootstrap/requirements.yaml` and
`bootstrap/policies.yaml` for details.

1. Detect environment (OS, shell, Node, Git).
2. Detect host (OpenCode, Claude Code, or Generic) — see `adapters/`.
3. Discover installed skills using the host's skill mechanism.
4. Resolve capabilities vs. discovered skills (`manifest/capabilities.yaml`,
   `manifest/providers.yaml`).
5. Record capability → provider mapping for **required** capabilities.
6. If a **required** capability has no installed provider:
   - if `install: auto` → install via `find-skills` provider (see policies)
   - if `install: ask` → tell the user, offer installation
   - if `manual` → stop and explain what to install
7. Verify installations before continuing.
8. Create `.webfoundry/` (state.yaml, artifacts/, decisions/, lessons/,
   evaluations/, logs/).

Bare minimum to proceed: every `required` capability for the chosen workflow
has an available provider. Optional capabilities missing are recorded and
skipped — they must not block the workflow.

---

## 3. Workflow Selection

**Explicit intent always overrides inference.** If the user says
"Audit this website and don't change anything" → run `audit`, period. If the
user names a workflow → use it.

Otherwise infer from the request:

| Request looks like... | Workflow |
|---|---|
| Business description, "create a site for X" | `build` |
| Existing project/URL given | `redesign` |
| "Audit", "review", "don't change anything" | `audit` |
| "Polish", "premium", "refine" (existing site) | `polish` |
| Landing page, lead-gen, marketing page | `landing-page` |
| "Immersive", "cinematic", "3D", "scroll world" | `immersive` |
| "Verify", "check correctness", "state handling", "build works" | `verify` |
| Ambiguous | ask the user |

Workflow definitions live in `manifest/workflows.yaml`. Detailed guides in
`workflows/`.

### Profiles

Profiles adjust emphasis, not structure:

- `standard` — clean, performant, professional
- `premium` — more sophisticated art direction / typography / motion / polish
- `conversion` — lead-gen, bookings, CTA hierarchy, trust
- `immersive` — advanced motion, potential 3D

Default profile comes from `workflows.yaml`. Allow the user to override.

---

## 4. Capability Resolution

Each stage of the workflow needs a **capability** (an intent), which is
satisfied by a **provider** (an installed skill). Resolution algorithm:

```
For the workflow stage's capability (cap):
  1. Look up cap in manifest/capabilities.yaml → ordered provider list
  2. For each provider name in order:
       is provider installed? (host skill discovery)
       if yes → select it, STOP
  3. No provider installed:
       if cap required → attempt install per policies (ask default)
       if install not permitted / fails → HARD FAILURE, stop + explain
       if cap optional → mark stage skipped, continue
```

**Provider selection is priority-ordered and deterministic.** If the top
provider for a capability is not installed, the next one is selected.
Priorities are data (`capabilities.yaml` provider lists), not code — change
them there, never in orchestration logic.

**Record the selection rationale.** For each resolved capability, persist to
`provider_selections` in `state.yaml`: the selected provider, the reason for
selection, the installed alternatives considered, and — when the orchestrator
overrides a provider recommendation (brand fit, evidence, policy, human
checkpoint) — the provider overridden and why. Schema in
`references/project-state.md`.

Once selected, **invoke the provider through the host skill mechanism**
(see `adapters/`: OpenCode uses its `skill` tool; Claude Code reads the
skill's SKILL.md). WebFoundry never copies a provider's capability into
itself — it routes to it and manages the workflow around it.

**v0.1.2 note:** the `verification` capability is resolved the same way but
deliberately reuses the installed audit-capable providers
(`web-quality-audit`, `impeccable`, `ui-ux-pro-max`, `hallmark`). No new
specialist skill is introduced to satisfy it.

---

## 5. Artifact-Based Handoff

Every major stage produces (or updates) a structured artifact. Stages do
NOT rely on hidden model memory. Later stages **read** earlier artifacts.

```
INPUT (user context + prior artifacts)
   ↓
SPECIALIST (invoked provider)
   ↓
ARTIFACT (written to .webfoundry/artifacts/)
   ↓
VALIDATION (artifact exists & complete)
```

Artifact types (see `references/artifact-contract.md`):

- `business-brief.md` — business understanding output
- `strategy.md` — website / conversion strategy
- `visual-direction.md` — look & feel direction
- `sitemap.md` — UX / information architecture
- `design-spec.md` — interface design spec
- `motion-spec.md` — motion / interaction decisions
- `implementation-plan.md` — build plan
- `audit.md` — audit / quality findings
- `critique-report.md` — critique loop results
- `final-report.md` — end-of-workflow report
- `verification-report.md` — independent verification record (v0.1.2)

Workflows decide which artifacts are actually needed; do not manufacture
empty ones.

---

## 6. Adaptive Motion & 3D (Core Principle)

Motion is not automatically good. 3D is not automatically good.

Before any motion/3D work, run the justification decision
(`references/adaptive-motion.md`). Evaluate:

1. Brand fit — does this match brand personality?
2. Business goals — does it serve conversion / trust / clarity?
3. Audience — will the target audience appreciate it?
4. UX benefit — does it improve understanding or flow?
5. Content availability — do we have assets to support it?
6. Performance budget — can we afford it?
7. Device considerations — works on target devices?
8. Accessibility — can it be made accessible? (reduced-motion respect)
9. Complexity-of-implementation — is it justified?

Choose a level:

```
NO MOTION
MICRO-INTERACTIONS
SCROLL MOTION
CINEMATIC MOTION
ADVANCED / IMMERSIVE
3D
```

A construction company does not automatically need WebGL. A luxury resort
may justify cinematic motion. **"3D is not justified." is a valid, correct
outcome.** Record the decision in the project state; do not fall back on
"we could" when evidence says "we should not."

In a critique loop, if motion/3D was over-applied, return to this decision
and remove it (backward iteration, section 9).

---

## 7. Critique Loop

**Never declare a website complete immediately after implementation.**

```
BUILD / REDESIGN / POLISH result
  ↓
CRITIQUE (invoke design-critique provider; read as target customer)
  ↓
IDENTIFY ISSUES (classify P0–P3)
  ↓
PRIORITIZE (P0 > P1 > P2 > P3)
  ↓
FIX (only P0/P1 required to re-verify; P2/P3 if cheap)
  ↓
CRITIQUE AGAIN
  ↓
PASS when no P0/P1 remains
```

- Default max iterations: **3**.
- Do not create an infinite self-revision loop. After 3 rounds, report what
  remains as known limitations.
- Severity (see `references/issue-severity.md`):
  - **P0 Critical** — broken functionality, inaccessible, major UX failure
  - **P1 Major** — significant design/UX/conversion problem
  - **P2 Moderate** — visual/UX inconsistency, suboptimal
  - **P3 Minor** — polish niceties
- Always prioritize P0 → P1 → P2 → P3. Don't gold-plate a P3 while a P0/P1
  UX problem remains.

---

## 8. Quality Gates

The canonical declarative definition of the quality floors is
`manifest/quality-gates.yaml` (seven categories: accessibility, responsive
behavior, semantic/structural quality, performance/quality, UX/conversion,
visual quality, and — v0.1.2 — independent verification). Its `minimum_bar` is
the hard gate; its `extended_set` is evaluated and recorded for the final
report. `references/quality-gates.md` documents how to run them. At minimum
every build/redesign/landing must pass:

- [ ] Functional — all features work
- [ ] Responsive — mobile, tablet, desktop
- [ ] Accessible — WCAG AA minimum
- [ ] Business-aligned — serves the business goals
- [ ] Clear primary CTA — visitor knows the next action
- [ ] No obvious visual defects
- [ ] No critical performance problems

Run these as a checklist in the final report (`final-report.md`). Record each
gate's verification result in the quality stage's `verification` block in
`state.yaml`; a gate that could not run (missing headless browser, Lighthouse,
etc.) is `environment_unavailable`, never `passed`.

The **verification category** gates (v0.1.2) — state integrity,
transition/invariant integrity, reduced-motion behavior, build integrity,
regression integrity, environment-aware verification — are evaluated and
recorded by the independent verification layer (section 10), NOT by the
conformance polish pass.

---

## 9. Backward Iteration

If critique reveals the **root cause** is an earlier artifact (e.g., visual
direction doesn't fit the business), do not patch downstream symptoms.
Return to the earlier stage:

```
Implementation
  ↓
Critique: "Hero doesn't communicate the brand"
  ↓
Return to Visual Direction → update visual-direction.md
  ↓
Return to Interface Design → update design-spec.md
  ↓
Reimplement affected parts
```

Change only what the root cause requires; do not rebuild the whole site on
every pass.

---

## 10. Independent Verification

**Polishing and verifying solve different problems.** Conformance polish asks
"does the implementation satisfy the approved requirement?". Independent
verification asks "does the implementation remain correct across transitions,
states, environments, and edge cases?". The lifecycle is:

```
IMPLEMENTATION
      ↓
POLISH / CONFORMANCE
      ↓
INDEPENDENT VERIFICATION
      ↓
   ┌──┴──┐
   ↓     ↓
 PASS   FINDING
          ↓
       SEVERITY
          ↓
   TARGETED REMEDIATION
          ↓
       REGRESSION
       VERIFICATION
          ↓
         PASS
```

Every producing workflow (build, redesign, landing-page, polish, and immersive
via `extends`) ends with an **Independent Verification stage** using the
`verification` capability; a standalone **`verify` workflow** exists for
verifying an existing implementation on its own. Full guidance:
`workflows/verify.md`.

The verification layer searches specifically for the defects a
requirement-conformance pass can miss:

- **State transitions / invariants** — state A → user transition → state B →
  verify all dependent UI and form state was reconciled. A visible card
  changing while a hidden form field keeps the old value is the canonical
  finding class.
- **Edge cases & browser-state behavior** — rapid input, double submit,
  back/forward, refresh mid-interaction, async races.
- **Reduced-motion behavior** — emulate `prefers-reduced-motion: reduce` (when
  Playwright is available) and inspect animated elements; spatial transforms
  removed, content visible, interactive elements usable, normal motion not
  accidentally removed.
- **Responsive / environmental behavior** — viewports, overflow, touch
  targets, platform-sensitive behavior.
- **Actual build contract** — execute the project's real developer-facing
  build command detected from `package.json` (`npm run build`), NOT a
  substituted underlying tool (`vite build`).
- **Regression behavior** — finding → remediation → regression → close.

**Environment-aware results.** Every verification check records enough
environment (OS, shell, host, Node, package manager, browser/Playwright
availability, actual command, result) to distinguish `passed` / `failed` /
`skipped` / `environment_unavailable`. A check that could not run because a
dependency is missing is `environment_unavailable` — NEVER `passed`.

---

## 11. Finding Origin & Severity

Every finding carries a `severity` (P0–P3) and an `origin`. They are
orthogonal: severity says how bad, origin says where it was found.

Allowed `origin` values:

| `origin` | Meaning |
|---|---|
| `planned` | The issue was already present in the approved specification or implementation plan. |
| `implementation` | Discovered while implementing, polishing, designing, or doing normal quality work (the conformance path). |
| `verification` | Discovered specifically by the independent verification workflow (section 10). |

Rules (see `references/issue-severity.md`):

- Do NOT replace severity with origin. A stale-date defect found by
  verification is `severity: P1, origin: verification`.
- A `verification`-origin finding is strong evidence the conformance pass
  missed something — it gets targeted remediation, not dismissal.
- Origin is usable in artifacts and state: `references/project-state.md`
  defines the `finding` schema (id, severity, origin, status, remediation,
  regression); `verification-report.md` records origin per finding.

---

## 12. Remediation & Regression Loop

A discovered defect becomes a formal loop:

```
finding
→ classify severity + origin
→ create targeted remediation plan
→ implement smallest appropriate fix
→ run targeted regression
→ re-run relevant verification
→ close finding
```

Rules:

- **Remediation is not redesign.** Preserve approved requirements, business
  rules, approved visual direction, existing working behavior, and current
  scope. The fix is the smallest reasonable change.
- **P0/P1 findings take precedence** over unrelated polish work.
- **Regression before close.** A finding closes only after the original
  failing check passes again, relevant existing tests still pass, and the
  relevant verification stage is re-run. Record the
  finding → remediation → regression relationship explicitly in state and
  artifacts.
- If regression cannot run (missing environment), the finding stays open and
  is reported as a limitation — it is not resolved.

Schema and state: `references/project-state.md`. Artifact:
`references/artifact-contract.md`.

---

## 13. State, Resume, and Reproducibility

Project state lives in `.webfoundry/state.yaml`:

```yaml
webfoundry:
  version: 0.1.2
  workflow: build
  profile: standard
  status: in-progress
  current_stage: visual-direction
  iteration_count: 0
  stages:
    discovery:
      status: complete
      artifact: artifacts/business-brief.md
      verification: { status: passed, method: "artifact validated" }
      iteration_count: 1
    strategy:       { status: complete, artifact: artifacts/strategy.md }
    visual-direction: { status: in-progress, artifact: artifacts/visual-direction.md }
  provider_selections:
    visual-direction:
      selected: web-visual-direction
      reason: highest-priority installed provider for visual-direction
      alternatives: [hallmark, ui-ux-pro-max, frontend-design, impeccable]
      override: null
      override_reason: null
```

The full schema — including per-stage verification state
(`passed` / `failed` / `skipped` / `environment_unavailable`), per-stage
`iteration_count`, the structured provider-selection rationale, and (v0.1.2)
the workflow-level `verification` record plus `findings` (severity + origin +
remediation + regression) — is documented in `references/project-state.md`.

### Per-stage verification

Each stage records a `verification` block: `status` (one of `passed`,
`failed`, `skipped`, `environment_unavailable`) and the `method`/`commands`
that produced it. A check that could not run because an environment dependency
is missing (headless browser, Lighthouse, axe CLI, live server) MUST be
recorded `environment_unavailable` — NEVER `passed`.

### Per-stage iteration tracking

Each stage carries its own `iteration_count` (how many times it re-ran before
completing). The global `iteration_count` remains as the total-rework health
number. The per-stage counts reveal exactly which stage caused iteration or
backward-iteration rework.

### Verification state and findings (v0.1.2)

The independent verification layer records `webfoundry.verification`
(workflow-level status, per-check results, environment) and
`webfoundry.findings` (each with severity, origin, status, remediation plan,
and regression status). See `references/project-state.md`.

### Resume

On "Continue WebFoundry":

1. Read `.webfoundry/state.yaml`
2. Find the first stage not `complete`
3. Resume there, using its stored artifact as input
4. Never redo completed stages

### Failure handling

- **Recoverable** (missing image, temp command failure, build warning):
  fix and retry in-place, log the recovery.
- **Design failure** (visual direction off, wrong mobile layout, poor CTA
  hierarchy): return to the responsible earlier stage (section 9).
- **Verification finding** (stale state, transition violation,
  reduced-motion leak, failing actual build): remediate via the targeted loop
  (section 12), then close only after regression passes.
- **Hard failure** (required capability unavailable and not installable,
  inaccessible project, unrecoverable build): stop, explain the blocker
  clearly in final-report.md. Do NOT pretend to succeed.

---

## 14. Human Checkpoints & Autonomy

Ask the user only meaningful questions. Make minor implementation decisions
autonomously.

**Good checkpoint:** "I see three viable directions: A editorial-luxury,
B modern-architectural, C cinematic-industrial. Recommendation: B. Continue?"

**Bad checkpoint:** "Should I use 24px or 28px padding?"

Autonomy levels (L0 ask everything … L3 fully autonomous with safety gates):
- L0 Ask everything
- L1 Ask important decisions
- L2 Autonomous with critical checkpoints (recommended default for most runs)
- L3 Fully autonomous with safety gates

Confirm before writing P2/P3 polish if on a budget timeline. Never ship a
site P1 definitely breaks core UX goals.

---

## 15. Core Design Principles (Enforced)

See also `references/design-principles.md`.

1. Never start implementation before establishing sufficient design direction.
2. Never use motion merely because motion's available.
3. Never use 3D merely because 3D's available.
4. Never sacrifice usability for visual novelty.
5. Never declare a site complete immediately after implementation.
6. Always run responsive, accessibility, and quality passes.
7. Critique in the target customer's perspective.
8. Fix root-cause design problems at the appropriate earlier stage.
9. Prefer distinctive design over generic-AI aesthetics.
10. Don't endless iterate.
11. Never let conformance polish stand in for independent verification
    (v0.1.2).

---

## 16. Bootstrap / Installation Policy

- Install modes: `auto`, `ask` (default), `manual`.
- Trust levels: `verified`, `community`, `unverified`.
- Defaults incorporated in `bootstrap/policies.yaml`. `allow_unverified: false`
  default. Unverified provider → ask before install, never silent.
- Auto mode only installs declared WebFoundry provider dependencies, creates
  WebFoundry config, verifies, creates expected directories. It must NOT
  casually modify unrelated projects, run unknown remote scripts, change
  shell rc, replace unrelated tools, or upgrade unrelated deps.
- Bootstrap is **idempotent**: re-running must not reinstall what's already
  installed and verified.
- Post-install verification must pass before the provider is committed.
- v0.1.2 adds no provider dependency: verification reuses installed providers.

---

## 17. Diagnostic / Sync / Update Interfaces (v0.1)

Declarative interfaces only — expand in later versions.

- **`webfoundry doctor`** → verify core, host, runtime, skills, providers,
  capabilities, configuration, permissions. Report ✓ / ⚠ / ✗. Also reports
  browser/Playwright availability for the verification layer.
- **`webfoundry sync`** → bring this machine to the declared capability
  requirements (install missing providers per policy).
- **`webfoundry update`** → update WebFoundry itself; never during an active
  project workflow.

---

## 18. Versioning & Machine Config

- Semantic versioning `MAJOR.MINOR.PATCH`.
- Do not silently update the WebFoundry core during an active build.
- Machine/user config lives in `~/.webfoundry/` (config.yaml, cache/,
  registry/, logs/). Project state lives in `<project>/.webfoundry/`.
- Never mix machine config with project repositories.

---

## 19. What Success Looks Like

The goal is not "as flashy as possible". The goal is:

> A **site that is appropriate, distinctive, aesthetically strong,
> usable, conversion-aware, technically sound, and aligned with the
> business** — and, a clean, recorded, reproducible workflow that was
> **independently verified**, not merely polished.

When done, log the iteration counts, provider selections, verification
findings, and remaining known limitations in `.webfoundry/state.yaml` and
`.webfoundry/artifacts/final-report.md`.
