---
name: Polish
workflow: polish
---

# Polish Workflow Guide

**Purpose.** Polish an existing, functioning website without performing a full
redesign. Default profile: `premium` (more sophisticated art direction,
typography, imagery, motion, and finish). The `no_redesign: true` rule (from
`manifest/workflows.yaml`) means: refine in place, do not reinvent the site.

**Source of truth.** Stage ids, names, capabilities, and artifact names here are
verbatim from `manifest/workflows.yaml`. Provider priority lists from
`manifest/capabilities.yaml`; installed providers from `manifest/providers.yaml`.

## The no-redesign rule

- This workflow works **in place**: adopt the existing structure, content, and
  core design language, and elevate the execution. Do not rebuild the
  information architecture, swap the brand palette wholesale, or rewrite the
  copy without explicit user approval.
- Polish is about tightening, refining, and hardening. When a change would
  cross into redesign territory, flag it and ask the user; if they agree, that
  is the moment to point at the `redesign` workflow instead.

## Operating conventions

1. **State.** After every stage, update `.webfoundry/state.yaml` — stage
   status, `current_stage`, `iteration_count`, and `provider_selections`
   (structured rationale per `references/project-state.md`). Record each
   stage's `verification` block (`passed` / `failed` / `skipped` /
   `environment_unavailable` — a check that could not run because a dependency
   is missing is NEVER `passed`) and its own `iteration_count`.
2. **Artifacts.** Motion polish writes `motion-spec.md` only if motion is applied;
   the quality stage writes `audit.md`.
3. **Resume.** On interruption or continue, read `.webfoundry/state.yaml`, find
   the first stage not `complete`, and resume there. Never redo completed stages.
4. **Provider resolution.** For each stage's capability, pick the first installed
   provider from the ordered list in `manifest/capabilities.yaml`, verified
   against `manifest/providers.yaml`. Required capabilities without an installed
   provider are installed per bootstrap policy or stop with an explanation.
 5. **Critique loop.** Polish keeps the P0–P3 severity scale (P0 critical,
    P1 major, P2 moderate, P3 minor) and uses the same discipline: fix P0/P1,
    consider P2/P3 only if cheap. Because this workflow is refinement-focused,
    iterate on the site in place up to 3 rounds, then report remainder as known
    limitations.
 6. **Adaptive motion.** The `motion-polish` stage is `adaptive: true`. Run the
    justification decision in `references/adaptive-motion.md` before adding motion.
    A quiet, polished site with NO MOTION is a perfectly good outcome.
 7. **Independent verification.** After quality, run the `verification` stage
    per `workflows/verify.md`: state transitions + invariants, edge cases,
    visible-vs-hidden state, reduced-motion, responsive/environmental behavior,
    and the project's actual build contract. Findings carry severity + origin;
    remediate with the smallest targeted fix (respecting the no-redesign rule);
    close only after regression passes.

## Stage sequence

### Stage 1 — Inspect (`inspect`)
- **Capability:** `web-quality` (required).
- **Provider.** First installed from the `web-quality` list
  (`web-quality-audit`, `impeccable`).
- **What to do.** Take a fresh, honest look at the current site: load it, walk
  the key pages, and note the areas that feel unfinished — spacing rhythm,
  edge states (hover/focus/error/empty), breakpoints, loading behaviour, and
  any broken interactions. Baseline the current quality gates pass rate.
- **Artifact.** No dedicated artifact; record findings as input to
  `.webfoundry/artifacts/audit.md`.
- **Validation gate.** You have a concrete "polish backlog" of specific
  weaknesses at specific locations, ranked by severity.

### Stage 2 — Visual Polish (`visual-polish`)
- **Capability:** `final-polish` (required).
- **Provider.** First installed from the `final-polish` list
  (`impeccable`, `hallmark`, `landing-page-craft`). This machine has no
  dedicated polish skill (`manifest/providers.yaml`), so the fallback chain
  resolves as usual.
- **What to do.** Refine visual execution in place: tighten spacing and
  alignment, sharpen typography and contrast, fix rough edges, regularise
  colour usage, and harden component states. Keep the existing direction.
- **Artifact.** No new artifact; compute decisions into the site.
- **Validation gate.** Visual defects from the inspect pass are closed and the
  interface reads as deliberately finished — still recognisably the same site.

### Stage 3 — Responsive Polish (`responsive-polish`)
- **Capability:** `responsive-design` (required).
- **Provider.** First installed from the `responsive-design` list
  (`responsive-design`, `ui-ux-pro-max`, `hallmark`, `impeccable`).
- **What to do.** Verify and repair behaviour across the breakpoint matrix:
  mobile, tablet, desktop. Fix overflow, reflow, touch targets, navigation
  collapse, and container queries/fluid type where appropriate.
- **Artifact.** Update `.webfoundry/artifacts/audit.md` with the sub-pass
  findings and fixes.
- **Validation gate.** Every primary screen renders correctly at mobile,
  tablet, and desktop, with no horizontal scroll or broken components.

### Stage 4 — Motion / Interaction Polish (`motion-polish`)
- **Capability:** `motion` (optional, `adaptive: true`).
- **Provider.** First installed from the `motion` list (`motion-design`,
  `ui-ux-pro-max`, `hallmark`, `impeccable`).
- **What to do.** Run the adaptive justification first
  (`references/adaptive-motion.md`). If justified, add or refine
  micro-interactions, transitions, and scroll feedback so they feel intentional
  and match the existing brand. If not, record NO MOTION and finish.
- **Artifact.** Write `.webfoundry/artifacts/motion-spec.md` if motion is
  applied; otherwise record the skipped decision.
- **Validation gate.** Motion (reduced or added) is purposeful, respects
  reduced-motion preferences, and feels deliberate — never gratuitous.

### Stage 5 — Accessibility (`accessibility`)
- **Capability:** `accessibility` (required).
- **Provider.** First installed from the `accessibility` list
  (`accessibility`, `web-quality-audit`, `hallmark`, `ui-ux-pro-max`,
  `impeccable`).
- **What to do.** Bring the finished site to WCAG AA: contrast, focus,
  keyboard navigation, semantic structure, ARIA, and screen-reader flow.
- **Artifact.** Update `.webfoundry/artifacts/audit.md`.
- **Validation gate.** Accessibility scan is clean of P0/P1 findings, and the
  site is navigable by keyboard alone.

### Stage 6 — Quality (`quality`)
- **Capability:** `web-quality` (required).
- **Provider.** First installed from the `web-quality` list
  (`web-quality-audit`, `impeccable`).
- **What to do.** Final quality gate: functional, responsive, accessible,
  business-aligned, clear CTA, no visual defects, no critical performance
  problems. Run Core Web Vitals and a final visual sweep.
- **Artifact.** Update the `audit.md` with the closing results; then write
  `.webfoundry/artifacts/final-report.md` if any limitations are worth logging.
- **Validation gate.** All required gates pass; the site is confirmed polished
  and production-ready with only P3 niceties potentially outstanding.

### Stage 7 — Independent Verification (`verification`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list
  (`web-quality-audit`, `impeccable`, `ui-ux-pro-max`, `hallmark`).
- **What to do.** Run the independent verification checks per
  `workflows/verify.md`: state transitions + invariants, edge cases, stale
  visible-vs-hidden state, reduced-motion (emulated when Playwright is
  available, else `environment_unavailable`), responsive/environmental
  behavior, and the project's actual build contract. Record outcomes and every
  finding (severity + origin) in state and `verification-report.md`. All
  remediations respect the no-redesign rule.
- **Artifact.** Write `.webfoundry/artifacts/verification-report.md`.
- **Validation gate.** Verification ran (or honestly recorded
  `environment_unavailable`). P0/P1 findings remediated with the smallest
  targeted fix and closed only after regression verification passes.

## Completion
Mark the workflow done in `.webfoundry/state.yaml`. The definition of done:
the existing site is noticeably but quietly better, performs to standard, and
still looks like itself — with no open P0/P1 issues from the independent
verification stage.