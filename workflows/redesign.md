---
name: Redesign
workflow: redesign
---

# Redesign Workflow Guide

**Purpose.** Redesign an existing website or project the user points at (URL or
working tree). The default profile is `standard`; profiles such as `premium` or
`conversion` adjust emphasis.

**Source of truth.** Stage ids, names, capabilities, and artifact names here are
verbatim from `manifest/workflows.yaml`. Provider priority lists come from
`manifest/capabilities.yaml`; installed providers from `manifest/providers.yaml`.

## Operating conventions

1. **State.** After every stage, update `.webfoundry/state.yaml` — stage status,
   artifact paths, `current_stage`, `iteration_count`, and
   `provider_selections` (structured rationale per
   `references/project-state.md`). Record each stage's `verification` block
   (`passed` / `failed` / `skipped` / `environment_unavailable` — a check that
   could not run because a dependency is missing is NEVER `passed`) and its own
   `iteration_count`.
2. **Artifacts.** Written under `.webfoundry/artifacts/`; later stages read
   earlier artifacts rather than relying on model memory.
3. **Resume.** On interruption or continue, read `.webfoundry/state.yaml`, find
   the first stage not `complete`, and resume there. Never redo completed stages.
4. **Provider resolution.** For each stage's capability, pick the first installed
   provider from the ordered list in `manifest/capabilities.yaml` for that
   capability, verified against `manifest/providers.yaml`. Required capabilities
   with no installed provider are installed per bootstrap policy or stop the
   workflow with a clear explanation.
5. **Critique loop.** Run at the `critique` stage, max 3 iterations. Severity:
   P0 critical, P1 major, P2 moderate, P3 minor. Fix P0/P1 first; P2/P3 only if
   cheap. Pass when no P0/P1 remains or after 3 iterations (then record the
   remainder as known limitations).
 6. **Adaptive motion.** The `motion` stage is `adaptive: true`. Run the
    justification decision in `references/adaptive-motion.md` before executing —
    brand fit, goals, audience, UX benefit, content, performance, devices,
    accessibility, complexity. NO MOTION is a valid outcome; record it.
 7. **Backward iteration.** If critique reveals a root cause in an earlier
    artifact, return to that stage, update its artifact, re-flow, and reimplement
    only the affected parts. Do not rewrite the whole site each pass.
 8. **Independent verification.** After polish, run the `verification` stage
    per `workflows/verify.md`: state transitions + invariants, edge cases,
    visible-vs-hidden state, reduced-motion, responsive/environmental behavior,
    and the project's actual build contract. Findings carry severity + origin;
    remediate with the smallest targeted fix; close only after regression
    passes.

## Stage sequence

### Stage 1 — Existing Website Inspection (`inspect`)
- **Capability:** `web-quality` (required).
- **Provider.** First installed from the `web-quality` list
  (`web-quality-audit`, `impeccable`).
- **What to do.** Inspect the existing site technically and visually: tech stack,
  structure, performance baseline, accessibility baseline, SEO, and what is
  worth keeping versus replacing. Record the "as-is" picture.
- **Artifact.** No dedicated artifact; capture findings in state and use them as
  input to the audit stage.
- **Validation gate.** You have a concrete as-is inventory: pages, stack,
  strengths, weaknesses, and existing constraints.

### Stage 2 — Audit (`audit`)
- **Capability:** `design-critique` (required).
- **Provider.** First installed from the `design-critique` list (`hallmark`,
  `impeccable`, `frontend-design`).
- **What to do.** Evaluate the existing visual design from the target customer's
  perspective; identify what fails, what is dated, and what is worth
  preserving. Classify findings by severity.
- **Artifact.** Write `.webfoundry/artifacts/audit.md`.
- **Validation gate.** Audit ranks issues by priority and names what to keep,
  what to change, and what to remove in the redesign.

### Stage 3 — Redesign Strategy (`strategy`)
- **Capability:** `business-understanding` (required).
- **Provider.** First installed from the `business-understanding` list
  (`ui-ux-pro-max`, `hallmark`, `impeccable`, `landing-page-craft`).
- **What to do.** Define the redesign's goals, positioning, and message
  hierarchy, informed by the audit. Decide scope: full visual overhaul versus
  targeted structural change.
- **Artifact.** Write `.webfoundry/artifacts/strategy.md`.
- **Validation gate.** Strategy resolves the audit's core problems and names
  measurable goals the redesign must satisfy.

### Stage 4 — Visual Direction (`visual-direction`)
- **Capability:** `visual-direction` (required).
- **Provider.** First installed from the `visual-direction` list
  (`web-visual-direction`, `hallmark`, `ui-ux-pro-max`, `frontend-design`,
  `impeccable`).
- **What to do.** Establish the new art direction, typography system, colour
  palette, surfaces, and imagery as implementation-ready tokens. Set the 
  responsive intent early so composition is not a retrofit.
- **Artifact.** Write `.webfoundry/artifacts/visual-direction.md`.
- **Validation gate.** A distinct new direction exists, is justified against the
  strategy, is implementable, and the user has approved it.

### Stage 5 — Redesign (`redesign`)
- **Capability:** `frontend-design` (required).
- **Provider.** First installed from the `frontend-design` list
  (`frontend-design`, `hallmark`, `impeccable`, `ui-ux-pro-max`,
  `landing-page-craft`).
- **What to do.** Produce the design spec for the redesigned interface —
  reworked layout, components, states, responsive behaviour — that resolves the
  audit issues while preserving what was good. This stage also carries the
  workflow's `ux-information-architecture` requirement (declared via
  `satisfies:` in `manifest/workflows.yaml`): the reworked hierarchy and
  navigation are settled here, embedded rather than split into a separate stage.
- **Artifact.** Write `.webfoundry/artifacts/design-spec.md`.
- **Validation gate.** Spec addresses every P0/P1 issue noted in the audit and
  is implementable end-to-end, including the reworked information architecture.

### Stage 6 — Implementation (`implementation`)
- **Capability:** `frontend-design` (required). Same provider as Stage 5.
- **What to do.** Implement the redesigned frontend. If Tailwind v4 is in play,
  resolve the optional `tailwind` capability (`tailwind-css`, `ui-ux-pro-max`).
  Preserve business-critical content and behaviour during the swap.
- **Artifact.** Write `.webfoundry/artifacts/implementation-plan.md` covering
  what changed and what was preserved.
- **Validation gate.** The running redesign matches the design spec, resolves
  audit findings, and old content/functionality is not lost.

### Stage 7 — Motion (Adaptive) (`motion`)
- **Capability:** `motion` (optional, `adaptive: true`).
- **Provider.** First installed from the `motion` list (`motion-design`,
  `ui-ux-pro-max`, `hallmark`, `impeccable`).
- **What to do.** Run the adaptive justification (`references/adaptive-motion.md`)
  first. If justified, add transitions and scroll or micro-interactions; if not,
  record NO MOTION and skip.
- **Artifact.** Write `.webfoundry/artifacts/motion-spec.md`.
- **Validation gate.** Justification decision recorded; motion (if any) is
  purposeful, matches the brand, respects reduced-motion, and is not decorative
  cruft.

### Stage 8 — Accessibility (`accessibility`)
- **Capability:** `accessibility` (required).
- **Provider.** First installed from the `accessibility` list
  (`accessibility`, `web-quality-audit`, `hallmark`, `ui-ux-pro-max`,
  `impeccable`).
- **What to do.** Ensure the redesigned site hits WCAG AA: semantics, keyboard
  navigation, ARIA, contrast, screen-reader flow.
- **Artifact.** No standalone artifact; feed findings into
  `.webfoundry/artifacts/audit.md`.
- **Validation gate.** Accessibility scan reports no P0/P1 issues.

### Stage 9 — Quality (`quality`)
- **Capability:** `web-quality` (required).
- **Provider.** First installed from the `web-quality` list
  (`web-quality-audit`, `impeccable`).
- **What to do.** Run the quality gates: functional, responsive, accessible,
  business-aligned, clear primary CTA, no visual defects, no critical
  performance problems.
- **Artifact.** Update `.webfoundry/artifacts/audit.md`.
- **Validation gate.** All required gates pass; remaining issues are at worst
  P3.

### Stage 10 — Critique (`critique`)
- **Capability:** `design-critique` (required).
- **Provider.** First installed from the `design-critique` list (`hallmark`,
  `impeccable`, `frontend-design`).
- **What to do.** Critique the result as the target customer would; classify
  P0–P3, fix P0/P1, and iterate up to 3 times until clean.
- **Artifact.** Write `.webfoundry/artifacts/critique-report.md`.
- **Validation gate.** No P0/P1 remains; if the 3-iteration cap is hit, the
  remainder is listed as known limitations.

### Stage 11 — Polish (`polish`)
- **Capability:** `final-polish` (optional).
- **Provider.** First installed from the `final-polish` list for the capability
  (`impeccable`, `hallmark`, `landing-page-craft`); note that this machine has
  no dedicated polish skill, so the fallback wins.
- **What to do.** Final refinement: visual polish, hardening, responsive
  verification, and production readiness. Confirm before P2/P3-only work on a
  tight budget.
- **Artifact.** Update state; write `.webfoundry/artifacts/final-report.md`
  with iteration counts, provider selections, and remaining limitations.
- **Validation gate.** Production ready and recorded; final report lists all
  required quality and critique gates as passed.

### Stage 12 — Independent Verification (`verification`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list
  (`web-quality-audit`, `impeccable`, `ui-ux-pro-max`, `hallmark`).
- **What to do.** Run the independent verification checks per
  `workflows/verify.md`: state transitions + invariants, edge cases, stale
  visible-vs-hidden state, reduced-motion (emulated when Playwright is
  available, else `environment_unavailable`), responsive/environmental
  behavior, and the project's actual build contract. Record outcomes and every
  finding (severity + origin) in state and `verification-report.md`.
- **Artifact.** Write `.webfoundry/artifacts/verification-report.md`.
- **Validation gate.** Verification ran (or honestly recorded
  `environment_unavailable`). P0/P1 findings remediated with the smallest
  targeted fix and closed only after regression verification passes.

## Completion
Mark the workflow `done` in `.webfoundry/state.yaml` and confirm the
`final-report.md` carries no open P0/P1 issue requiring remediation — including
any P0/P1 findings from the independent verification stage.