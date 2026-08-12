---
name: Build
workflow: build
---

# Build Workflow Guide

**Purpose.** Create a brand-new website from a business description. The default
profile is `standard` (clean, performant, professional); allow the user to
override to `premium`, `conversion`, or `immersive`.

**Source of truth.** Stage ids, names, capabilities, and artifact names here are
verbatim from `manifest/workflows.yaml`. Provider priority lists come from
`manifest/capabilities.yaml`; installed providers and their coverage from
`manifest/providers.yaml`.

## Operating conventions

1. **State.** After every stage, update `.webfoundry/state.yaml` — stage status,
   artifact paths, `current_stage`, `iteration_count`, and
   `provider_selections` (capability to selected provider id, plus the
   structured rationale: selected provider, reason, alternatives considered,
   and any override/rejection — see `references/project-state.md`).
2. **Verification.** Record each stage's `verification` block: `status` one of
   `passed`, `failed`, `skipped`, or `environment_unavailable`, with the
   `method`/`commands` used. A check that could not run because an environment
   dependency is missing (headless browser, Lighthouse, axe CLI, live server)
   is recorded `environment_unavailable` — NEVER `passed`. Track each stage's
   own `iteration_count` so rework is attributable to the stage that caused it.
2. **Artifacts.** Every stage produces/updates its artifact under
   `.webfoundry/artifacts/`. Later stages read the earlier artifacts. Never rely
   on model memory for handoff.
3. **Resume.** If interrupted or asked to continue, read `.webfoundry/state.yaml`,
   find the first stage that is not `complete`, and resume there using its
   stored artifact as input. Never redo completed stages.
4. **Provider resolution.** For each stage's capability, take the ordered
   provider list in `manifest/capabilities.yaml` for that capability and select
   the first provider installed on this machine (verified in
   `manifest/providers.yaml`). If a required capability has no installed
   provider, install per bootstrap policy (ask by default) or stop with a clear
   explanation. Optional capabilities missing are recorded and skipped.
 5. **Critique loop.** Run at the `critique` stage, max 3 iterations. Severity:
    P0 critical, P1 major, P2 moderate, P3 minor. Fix P0/P1 first; P2/P3 only if
    cheap. A stage passes when no P0/P1 remains, or when 3 iterations are spent —
    then report remaining issues as known limitations in `final-report.md`.
 6. **Adaptive motion.** The `motion` stage is `adaptive: true`. Before executing
    any motion work, run the justification decision in
    `references/adaptive-motion.md` (brand fit, business goals, audience, UX
    benefit, content, performance, devices, accessibility, complexity). Choose a
    level from NO MOTION up to CINEMATIC. "No motion is justified" is a valid,
    correct outcome; record the decision in state and move on.
 7. **Backward iteration.** If an issue's root cause lives in an earlier
    artifact (e.g. visual direction misses the business), return to that stage,
    update its artifact, re-flow affected stages, and reimplement only the
    affected parts. Do not rebuild the whole site per pass.
 8. **Independent verification.** After polish, run the `verification` stage:
    state transitions, invariants, edge cases, visible-vs-hidden state,
    reduced-motion, responsive/environmental behavior, and the project's actual
    build contract — per `workflows/verify.md`. Record findings with severity +
    origin (`origin: verification` unless the defect predates this run), apply
    the smallest targeted remediation, run the targeted regression, and close
    findings only after regression passes. Conformance polish and independent
    verification are separate concerns — both run.

## Stage sequence

### Stage 1 — Business Discovery (`discovery`)
- **Capability.** `business-understanding` (required).
- **Provider resolution.** Select the first installed provider from the
  `business-understanding` list in `manifest/capabilities.yaml`
  (`ui-ux-pro-max`, `hallmark`, `impeccable`, `landing-page-craft`).
- **What to do.** Interview or derive the business: goals, target audience,
  value proposition, competitive landscape, and content requirements. Establish
  the autonomy level and any human checkpoints (meaningful decisions only).
- **Artifact.** Write `.webfoundry/artifacts/business-brief.md`.
- **Validation gate.** Brief covers business, audience, proposition, competitors,
  and content needs; gaps recorded as open questions before moving on.

### Stage 2 — Website Strategy (`strategy`)
- **Capability:** `business-understanding` (required). Same resolution as Stage 1.
- **What to do.** Define goals, positioning, message hierarchy, primary and
  secondary CTAs, and page-level intent. Map the brief to an agreed strategy
  that the visual work must serve.
- **Artifact.** Write `.webfoundry/artifacts/strategy.md`.
- **Validation gate.** Strategy states measurable site goals, target outcomes,
  and the core CTA story; it is explicitly tied to the business brief.

### Stage 3 — Visual Direction (`visual-direction`)
- **Capability:** `visual-direction` (required).
- **Provider.** First installed from the `visual-direction` list
  (`web-visual-direction`, `hallmark`, `ui-ux-pro-max`, `frontend-design`,
  `impeccable`).
- **What to do.** Establish art direction, typography system, colour palette,
  surfaces, composition, and imagery approach as implementation-ready tokens.
  In the `frontend-design` and `impeccable` skills, run their
  explore/plan phases. Do not start implementation before this is set.
- **Artifact.** Write `.webfoundry/artifacts/visual-direction.md`.
- **Validation gate.** Tokens (colour, type, surface, spacing), a distinct
  art direction, and responsive intent exist; direction is justifiable against
  the strategy, and the user has approved the direction.

### Stage 4 — UX / Information Architecture (`ux`)
- **Capability:** `ux-information-architecture` (required).
- **Provider.** First installed from the `ux-information-architecture` list
  (`ui-ux-pro-max`, `impeccable`, `hallmark`, `frontend-design`).
- **What to do.** Structure content, navigation, and hierarchy; map pages and
  key flows; ensure findability and usability per strategy.
- **Artifact.** Write `.webfoundry/artifacts/sitemap.md`.
- **Validation gate.** Sitemap covers all pages, primary navigation,
  conversion paths, and content ownership per page.

### Stage 5 — Interface Design (`design`)
- **Capability:** `frontend-design` (required).
- **Provider.** First installed from the `frontend-design` list
  (`frontend-design`, `hallmark`, `impeccable`, `ui-ux-pro-max`,
  `landing-page-craft`).
- **What to do.** Design the visual/interface spec: layout, components, states,
  typography tokens, colour application, responsive behaviour at each breakpoint.
- **Artifact.** Write `.webfoundry/artifacts/design-spec.md`.
- **Validation gate.** Spec is implementable, distinct, responsive-aware, and
  aligned to the visual direction and sitemap. No empty pages.

### Stage 6 — Frontend Implementation (`implementation`)
- **Capability:** `frontend-design` (required). Same provider as Stage 5.
- **What to do.** Build the frontend from the design spec. Tailwind v4 is
  optional — if used, resolve the optional `tailwind` capability from its list
  (`tailwind-css`, `ui-ux-pro-max`). Turn the design spec into a running site.
- **Artifact.** Write `.webfoundry/artifacts/implementation-plan.md` recording
  what was built and any deviations.
- **Validation gate.** Site is running, every designed page/section exists, and
  the build matches the design spec's tokens and structure.

### Stage 7 — Motion (Adaptive) (`motion`)
- **Capability:** `motion` (optional, `adaptive: true`). Requirement: run the
  justification decision in `references/adaptive-motion.md` before executing.
- **Provider.** First installed from the `motion` list (`motion-design`,
  `ui-ux-pro-max`, `hallmark`, `impeccable`).
- **What to do.** If justified, apply micro-interactions, transitions, or
  scroll-triggered animations. If not justified, record NO MOTION and skip.
- **Artifact.** Write `.webfoundry/artifacts/motion-spec.md`.
- **Validation gate.** Decision recorded (justified/not), chosen level matches
  the justification, motion respects `prefers-reduced-motion`, and nothing is
  animated merely because animation is available.

### Stage 8 — Accessibility (`accessibility`)
- **Capability:** `accessibility` (required).
- **Provider.** First installed from the `accessibility` list
  (`accessibility`, `web-quality-audit`, `hallmark`, `ui-ux-pro-max`,
  `impeccable`).
- **What to do.** WCAG AA pass: semantic HTML, keyboard navigation, ARIA,
  contrast, screen reader support.
- **Artifact.** No standalone artifact; fold findings into `.webfoundry/artifacts/audit.md`.
- **Validation gate.** Site passes your testing tools scanning with no P0/P1
  accessibility issues remaining.

### Stage 9 — Quality Assurance (`quality`)
- **Capability:** `web-quality` (required).
- **Provider.** First installed from the `web-quality` list
  (`web-quality-audit`, `impeccable`).
- **What to do.** Run the quality gates from `manifest/quality-gates.yaml`
  (canonical minimum bar + extended set) and `references/quality-gates.md`
  (how-to): functional, responsive, accessible, business-aligned, clear
  primary CTA, no visual defects, no critical performance problems
  (Core Web Vitals). Record each gate's result in the stage's
  `verification` block in `state.yaml`.
- **Artifact.** Write `.webfoundry/artifacts/audit.md`.
- **Validation gate.** All required quality gates pass; only minor/P3 items
  remain.

### Stage 10 — Visual Critique (`critique`)
- **Capability:** `design-critique` (required).
- **Provider.** First installed from the `design-critique` list (`hallmark`,
  `impeccable`, `frontend-design`).
- **What to do.** Critique the site as the target customer would see it,
  classify issues P0–P3, prioritise by severity, and fix (only P0/P1 must be
  re-verified). Re-run up to 3 iterations until no P0/P1 remains.
- **Artifact.** Write `.webfoundry/artifacts/critique-report.md`.
- **Validation gate.** No P0/P1 issues remain after the final pass; if the
  iteration limit is hit, open issues are listed as known limitations.

### Stage 11 — Final Polish (`polish`)
- **Capability:** `final-polish` (optional).
- **Provider.** First installed from the `final-polish` list (`impeccable`,
  `hallmark`, `landing-page-craft`). On this machine `final-polish` has no
  dedicated skill — treat these fallbacks as the provider resolution per
  `manifest/providers.yaml`.
- **What to do.** Refinement pass: visual polish, hardening, responsive
  verification, production readiness. Confirm with the user before writing
  non-required P2/P3 polish on a tight budget.
- **Artifact.** No new artifact; update state, then write
  `.webfoundry/artifacts/final-report.md` recording iteration counts, provider
  selections, and remaining known limitations.
- **Validation gate.** Site is production-ready, responsive, accessible, and
  listed as such in the final-report.

### Stage 12 — Independent Verification (`verification`)
- **Capability:** `verification` (required).
- **Provider.** First installed from the `verification` list
  (`web-quality-audit`, `impeccable`, `ui-ux-pro-max`, `hallmark`).
- **What to do.** Run the independent verification checks per
  `workflows/verify.md`: state transitions + invariants, edge cases, stale
  visible-vs-hidden state, reduced-motion (emulated when Playwright is
  available, else `environment_unavailable`), responsive/environmental
  behavior, and the project's actual build contract (`npm run build` — not a
  substituted underlying tool). Record each check's outcome and every finding
  with severity + origin in state and `verification-report.md`.
- **Artifact.** Write `.webfoundry/artifacts/verification-report.md`.
- **Validation gate.** Verification ran (or honestly recorded
  `environment_unavailable` for unrunnable checks). P0/P1 findings are
  remediated with the smallest targeted fix and closed only after regression
  verification passes; P2/P3 findings are recorded as known limitations.

## Completion
When the last stage is complete, mark the workflow `status: done` in
`.webfoundry/state.yaml`, log iteration counts and provider selections, and the
`final-report.md` states that all required quality and critique gates passed
with no open P0/P1 issues — including any P0/P1 findings from the independent
verification stage.