---
name: Immersive
workflow: immersive
---

# Immersive Workflow Guide

**Purpose.** An immersive website with advanced motion and potential 3D. This
workflow **extends `build`**: you run the full `build` stage sequence first,
then the additional stages defined in `manifest/workflows.yaml`. Default
profile: `immersive` (advanced motion, potential 3D).

**Core principle (enforced).** Motion is not automatically good. 3D is not
automatically good. The `advanced-motion`, `3d-evaluation`, and
`immersive-implementation` stages are all `adaptive: true`, and the base build's
`motion` stage is adaptive too. Every one of them runs the justification
decision in `references/adaptive-motion.md` before executing. The manifest
states it plainly: **"3D is not justified" is a valid, correct outcome.**
Do not fall back on "we could" when the evidence says "we should not."

**Source of truth.** Base stage ids, names, capabilities, and artifact names
are verbatim from the `build` block of `manifest/workflows.yaml`; the appended
stages below are its `additional_stages`. Provider priority lists come from
`manifest/capabilities.yaml`; installed providers from `manifest/providers.yaml`.

## Operating conventions

1. **State.** After every stage, update `.webfoundry/state.yaml` — stage
   status, artifact paths, `current_stage`, `iteration_count`, and
   `provider_selections` (structured rationale per
   `references/project-state.md`), plus the adaptive decisions you made.
   Record each stage's `verification` block (`passed` / `failed` / `skipped` /
   `environment_unavailable` — a check that could not run because a dependency
   is missing is NEVER `passed`) and its own `iteration_count`.
2. **Artifacts.** Written under `.webfoundry/artifacts/`. Later stages read
   earlier artifacts; never rely on model memory. `motion-spec.md` is shared
   and extended across the motion and advanced-motion stages.
3. **Resume.** On interruption or continue, read `.webfoundry/state.yaml`, find
   the first stage not `complete`, and resume from there. Never redo completed
   stages. This is a long workflow — the resume path must be reliable.
4. **Provider resolution.** For each stage's capability, pick the first
   installed provider from the ordered list in `manifest/capabilities.yaml`,
   verified against `manifest/providers.yaml`. Required capabilities without
   an installed provider follow the bootstrap policy or stop with an
   explanation. Note the provider registry's `unavailable` block: `advanced-motion`
   resolves through `motion-design`/`impeccable` fallbacks, and `3d-web` is
   only covered by `scroll-world` — general Three.js/WebGL expertise has no
   dedicated provider, so the default stance is to skip 3D unless strongly
   justified.
5. **Adaptive justification — run before the adaptive stages.** Before any
   motion/3D work at `motion`, `advanced-motion`, `3d-evaluation`, or
   `immersive-implementation`, execute the full decision in
   `references/adaptive-motion.md`: brand fit, business goals, audience, UX
   benefit, content availability, performance budget, device considerations,
   accessibility (reduced-motion respect), and implementation complexity.
   Record the chosen level (NO MOTION … 3D). If the critique loop later shows
   motion/3D was over-applied, return here and remove it (backward iteration).
6. **Critique loop.** Max 3 iterations. Severity: P0 critical, P1 major,
   P2 moderate, P3 minor. Fix P0/P1 first; P2/P3 only if cheap. Pass when no
   P0/P1 remains or the iteration cap is hit — then log the remainder as known
   limitations.
 7. **Backward iteration.** If a root cause lives in an earlier artifact
    (e.g. visual direction cannot credibly support 3D), return to that stage,
    update its artifact, re-flow affected stages, and reimplement the affected
    parts only. Do not rebuild the whole site per pass.
 8. **Budget honesty.** Immersive work is expensive. If a stage would break the
    performance budget, abandon the effect and say so. A scroll site that crawls
    is a worse product than a clean, quiet one.
 9. **Independent verification.** The build's `verification` stage (inherited
    via `extends: build`) runs as part of the Phase C consolidated final pass
    (below) — after the additional immersive stages, so it verifies the whole
    result. It checks state transitions + invariants, edge cases,
    visible-vs-hidden state, reduced-motion, responsive/environmental behavior,
    and the project's actual build contract per `workflows/verify.md`. Findings
    carry severity + origin; remediate with the smallest targeted fix; close
    only after regression passes.

## Stage sequence

### Phase A — Build stages (run as documented in `workflows/build.md`)

Run these in the exact order of the `build` workflow, with the same
capabilities, providers, and artifacts.

1. **Business Discovery** (`discovery`) → `business-brief.md`
2. **Website Strategy** (`strategy`) → `strategy.md`
3. **Visual Direction** (`visual-direction`) → `visual-direction.md`
4. **UX / Information Architecture** (`ux`) → `sitemap.md`
5. **Interface Design** (`design`) → `design-spec.md`
6. **Frontend Implementation** (`implementation`) → `implementation-plan.md`
7. **Motion (Adaptive)** (`motion`) — `adaptive: true`. Run the justification
   (`references/adaptive-motion.md`). NO MOTION is a valid outcome. Record the
   decision; update `motion-spec.md` accordingly.
8. **Accessibility** (`accessibility`) — WCAG AA on the base site.
9. **Quality Assurance** (`quality`) → `audit.md`
10. **Visual Critique** (`critique`) → `critique-report.md`
11. **Final Polish** (`polish`) — optional; refine before layering immersive work.

For each stage: produce the artifact, pass the stage's validation gate, and
update `.webfoundry/state.yaml` before advancing.

### Phase B — Additional stages (append in this exact order)

#### Stage 12 — Advanced Motion (`advanced-motion`)
- **Capability:** `advanced-motion` (required, `adaptive: true`).
- **Provider.** First installed from the `advanced-motion` list
  (`motion-design`, `impeccable`, `scroll-world`).
- **Justification required.** BEFORE any work, run the decision in
  `references/adaptive-motion.md`. Justify the ADVANCED level: choreographed
  multi-element coordination, cinematic sequences, scroll-driven narrative.
  If the evidence does not support it, reduce to the previously justified level
  (or NO MOTION) and record that — the stage completes with a decision either
  way.
- **What to do when justified.** Design and choreograph the advanced motion
  system; expand the motion spec to cover sequences, easing, timelines, and
  reduced-motion fallbacks.
- **Artifact.** Extend/update `.webfoundry/artifacts/motion-spec.md`.
- **Validation gate.** The motion-spec contains a justification block (expected
  effect, performance cost, reduced-motion handling) and, if justified, a
  concrete choreography plan.

#### Stage 13 — 3D Suitability Evaluation (`3d-evaluation`)
- **Capability:** `3d-web` (required, `adaptive: true`).
- **Provider.** First installed from the `3d-web` list (`scroll-world`,
  `ui-ux-pro-max`). General Three.js/WebGL is not covered by a dedicated
  provider on this machine (`providers.yaml`); treat the 3D call as adaptive
  and default to skip unless strongly justified.
- **What to do.** This is an EVALUATION, not a build. Run the full
  justification checklist from `references/adaptive-motion.md` for the 3D
  level: does the brief genuinely need 3D, is the content available to
  support it, can the audience and devices carry it, does it serve the
  business goal? "3D is not justified" is the most probable correct outcome.
  Record it explicitly — never sway into "we could."
- **Artifact.** If justified, document the 3D plan in `motion-spec.md`. If not,
  record the decision under `.webfoundry/decisions/` and the state.
- **Validation gate.** A clear determination exists — `3D APPROVED` or
  `3D REJECTED` with stated reasons grounded in the justification factors. The
  gate is on the clarity of reasoning, not on whether 3D happened.

#### Stage 14 — Immersive Implementation (`immersive-implementation`)
- **Capability:** `3d-web` (optional, `adaptive: true`).
- **Provider.** First installed from the `3d-web` list (`scroll-world`,
  `ui-ux-pro-max`).
- **Decision.** Conditional on Stage 13. If 3D was rejected, this stage is
  SKIPPED and recorded as such — that is a completed, valid stage.
- **What to do when approved.** Implement the approved 3D/immersive scene
  (Three.js / WebGL, or a scroll-scrubbed fly-through via `scroll-world`):
  scene construction, camera path, scroll timeline, and a workable fallback
  for low-end devices, reduced-motion users, and no-JavaScript.
- **Artifact.** Update `.webfoundry/artifacts/implementation-plan.md` with the
  immersive section.
- **Validation gate.** If run: the immersive layer stays within the performance
  budget and degrades gracefully without breaking the base site, and the
  adaptive decision is still recorded as approved.

### Phase C — Consolidated final pass

After the additional stages, run one consolidated verification over the whole
result (core site + motion + any 3D):

1. Re-run the adaptive justification and remove any over-applied motion/3D
   that the whole-site critique exposes.
2. Re-verify accessibility has no P0/P1 regressions from WebGL/canvas content.
3. Run the build's inherited **Independent Verification** stage
   (`verification`, per `workflows/verify.md`): state transitions +
   invariants, edge cases, visible-vs-hidden state, reduced-motion (emulated
   when Playwright is available, else `environment_unavailable`),
   responsive/environmental behavior, and the project's actual build contract.
   Write `.webfoundry/artifacts/verification-report.md` and record findings
   (severity + origin) in state. Remediate P0/P1 with the smallest targeted fix
   and close only after regression passes.
4. Update `.webfoundry/state.yaml` and record every adaptive decision.
5. Write `.webfoundry/artifacts/final-report.md` covering motion/3D levels,
   justifications, provider selections, iteration counts, verification
   findings, and known limitations. Run the `references/quality-gates.md`
   checklist.

## Completion
The workflow is complete when the adaptive decisions are explicitly recorded
and the site passes the quality and critique gates — not when the site is
flashy. A build that deliberately chose NO 3D and NO additional motion, then
polished to production quality, is a fully successful immersive run.