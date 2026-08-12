---
name: Landing Page
workflow: landing-page
---

# Landing Page Workflow Guide

**Purpose.** Create a conversion-focused landing or marketing page. Default
profile: `conversion` — heavy emphasis on lead generation, bookings, sales,
CTA hierarchy, and trust. This is a single-page or campaign-page workflow, not
a full multi-page build.

**Source of truth.** Stage ids, names, capabilities, and artifact names here are
verbatim from `manifest/workflows.yaml`. Provider priority lists from
`manifest/capabilities.yaml`; installed providers from `manifest/providers.yaml`.

## Operating conventions

1. **State.** After every stage, update `.webfoundry/state.yaml` — stage status,
   artifact paths, `current_stage`, `iteration_count`, and `provider_selections`
   (structured rationale per `references/project-state.md`). Record each
   stage's `verification` block (`passed` / `failed` / `skipped` /
   `environment_unavailable` — a check that could not run because a dependency
   is missing is NEVER `passed`) and its own `iteration_count`.
2. **Artifacts.** Written under `.webfoundry/artifacts/`; later stages read the
   earlier artifacts. Never rely on model memory for handoff.
3. **Resume / continue.** Read `.webfoundry/state.yaml`, find the first stage
   not `complete`, resume there; never redo completed stages.
4. **Provider resolution.** For each stage's capability, take the ordered list
   in `manifest/capabilities.yaml` and pick the first installed provider
   (matched in `manifest/providers.yaml`). Required capabilities without an
   installed provider follow the bootstrap install policy or stop the workflow.
5. **Critique loop.** Run at the `critique` stage — a conversion-plus-visual
   critique — max 3 iterations. Classify P0 critical, P1 major, P2 moderate,
   P3 minor. Fix P0/P1 first; keep P2/P3 only if cheap. Stop when no P0/P1
   remains or after 3 rounds (then log the remainder as known limitations).
 6. **Adaptive motion.** The `motion` stage is `adaptive: true`. Before motion,
    run the justification in `references/adaptive-motion.md` (brand fit, goals,
    audience, UX benefit, content, performance, devices, accessibility,
    implementation cost). NO MOTION is a valid outcome on a conversion page.
 7. **Lean-up rule.** A landing page earns its keep by converting. If a section
    does not serve conversion, trust, or proof of value, cut it. Conversion
    density beats decoration.
 8. **Independent verification.** After polish, run the `verification` stage
    per `workflows/verify.md`: state transitions + invariants, edge cases
    (especially form/submission edge cases), visible-vs-hidden state,
    reduced-motion, responsive/environmental behavior, and the project's actual
    build contract. Findings carry severity + origin; remediate with the
    smallest targeted fix; close only after regression passes.

## Stage sequence

### Stage 1 — Business Discovery (`discovery`)
- **Capability:** `business-understanding` (required).
- **Provider.** First installed from the `business-understanding` list
  (`ui-ux-pro-max`, `hallmark`, `impeccable`, `landing-page-craft`).
- **What to do.** Establish the offer, target visitor, the single most
  important action (lead / booking / sale / sign-up), the value proposition,
  and the proof (testimonials, numbers, logos).
- **Artifact.** Write `.webfoundry/artifacts/business-brief.md`.
- **Validation gate.** Brief must crisply answer: who is the visitor, what do
  they want, what do we ask them to do, and why should they trust us?

### Stage 2 — Conversion Strategy (`conversion-strategy`)
- **Capability:** `conversion` (required).
- **Provider.** First installed from the `conversion` list
  (`landing-page-craft`, `ui-ux-pro-max`, `hallmark`, `impeccable`).
- **What to do.** Build the conversion plan: CTA hierarchy (primary CTA
  unmistakable), message hierarchy, evidence map, proof placement, form
  structure and length, and trust signals. Draft the required copy angles.
- **Artifact.** Write `.webfoundry/artifacts/strategy.md`.
- **Validation gate.** Strategy names the primary and secondary conversion
  actions, where each piece of proof appears, and what the visitor must feel
  to act. Reject vague "drive sales" goals that do not state a measurable
  action.

### Stage 3 — Visual Direction (`visual-direction`)
- **Capability:** `visual-direction` (required).
- **Provider.** First installed from the `visual-direction` list
  (`web-visual-direction`, `hallmark`, `ui-ux-pro-max`, `frontend-design`,
  `impeccable`).
- **What to do.** Set a distinctive, credible art direction: typography,
  colour, imagery, and layout rhythm that makes the offer feel believable and
  pressure-motivated. Visuals serve trust — the CTA must stand out without
  looking like a banner.
- **Artifact.** Write `.webfoundry/artifacts/visual-direction.md`.
- **Validation gate.** Token system set; the direction explicitly supports the
  CTA hierarchy; user has approved it.

### Stage 4 — Landing Page Design (`design`)
- **Capability:** `frontend-design` (required).
- **Provider.** First installed from the `frontend-design` list
  (`frontend-design`, `hallmark`, `impeccable`, `ui-ux-pro-max`,
  `landing-page-craft`).
- **What to do.** Lay out the single page end-to-end: above-the-fold structure,
  section order, CTA placement and repetition strategy, form, proof blocks,
  and mobile-first behaviour. Every element maps to a strategy goal.
- **Artifact.** Write `.webfoundry/artifacts/design-spec.md`.
- **Validation gate.** Design covers the full fold-to-submit journey; every
  section has a stated conversion job; no layout exists just to look busy.

### Stage 5 — Implementation (`implementation`)
- **Capability:** `frontend-design` (required).
- **Provider.** Same as Stage 4: first installed from the `frontend-design`
  list (`frontend-design`, `hallmark`, `impeccable`, `ui-ux-pro-max`,
  `landing-page-craft`).
- **What to do.** Build the page from the design spec and strategy: markup,
  styling, forms, and interactions. If Tailwind v4 applies, resolve the
  optional `tailwind` capability (`tailwind-css`, `ui-ux-pro-max`). Keep the
  strategy's copy and CTA hierarchy intact through implementation.
- **Artifact.** Write `.webfoundry/artifacts/implementation-plan.md` as the
  build log.
- **Validation gate.** The page renders per the spec, forms and links work, and
  the strategy's copy is applied. Confirm with a screenshot or local run
  wherever the environment allows.

### Stage 6 — Motion (Adaptive) (`motion`)
- **Capability:** `motion` (optional, `adaptive: true`).
- **Provider.** First installed from the `motion` list (`motion-design`,
  `ui-ux-pro-max`, `hallmark`, `impeccable`).
- **What to do.** Run the justification first (`references/adaptive-motion.md`).
  If justified, apply micro-interactions and motion that draw attention to the
  CTA/story (reduced-motion respected). Otherwise record NO MOTION — on a
  conversion page, quiet is a competitive edge.
- **Artifacts.** Write `.webfoundry/artifacts/motion-spec.md` when motion is
  applied; otherwise record the decision.
- **Validation gate.** Any motion is CTA-directed and provably
  aims-to-convert; premature motion was removed.

### Stage 7 — Accessibility (`accessibility`)
- **Capability:** `accessibility` (required).
- **Provider.** First installed from the `accessibility` list
  (`accessibility`, `web-quality-audit`, `hallmark`, `ui-ux-pro-max`,
  `impeccable`).
- **What to do.** WCAG AA audit: form labels, focus states, keyboard
  operability, contrast, reduced-motion respect, and screen-reader flow of the
  entire conversion path.
- **Artifact.** No separate artifact; record findings in
  `.webfoundry/artifacts/audit.md`.
- **Validation gate.** The end-to-end (to CTA) path is keyboard-operable and
  passes axe-style scanning without P0/P1 issues.

### Stage 8 — Quality (`quality`)
- **Capability:** `web-quality` (required).
- **Provider:** First installed from the `web-quality` list
  (`web-quality-audit`, `impeccable`).
- **What to do.** Run the quality gates: functional, responsive, accessible,
  business-aligned, clear primary CTA, no visual defects, no critical
  performance problems. Measure LCP/CLS/INP as part of the pass.
- **Artifact.** Write `.webfoundry/artifacts/audit.md`.
- **Validation gate.** All gates pass; only P3 niceties remain; Core Web Vitals
  within budget for the adopted motion.

### Stage 9 — Conversion + Visual Critique (`critique`)
- **Capability:** `design-critique` (required).
- **Provider:** First installed from the `design-critique` list (`hallmark`,
  `impeccable`, `frontend-design`).
- **What to do.** Critique as the target user and the business owner: does the
  page read as credible, does it make the CTA obvious, does the proof land,
  does it convert on the coldest possible skin? Assign P0–P3, fix P0/P1,
  iterate up to 3 times.
- **Artifact.** Write `.webfoundry/artifacts/critique-report.md`.
- **Validation gate.** No P0/P1 remains; the critique report states exactly
  what was verified (CTA, proof, form, trust) and any outstanding limitations.

### Stage 10 — Final Polish (`polish`)
- **Capability:** `final-polish` (optional).
- **Provider:** First installed from the `final-polish` list
  (`impeccable`, `hallmark`, `landing-page-craft`); fallbacks win on this
  machine.
- **What to do.** Finetune copy, spacing, CTA contrast, and interaction feel;
  verify across devices; re-measure. Confirm with the user before budget-only
  P2/P3 work.
- **Artifacts.** Update state; write `.webfoundry/artifacts/final-report.md` if
  known limitations remain.
- **Validation gate.** Page is production-ready, conversions
  are clearly signalled, and the final-report logs iteration counts,
  provider selections, and any open limitations.

### Stage 11 — Independent Verification (`verification`)
- **Capability:** `verification` (required).
- **Provider:** First installed from the `verification` list
  (`web-quality-audit`, `impeccable`, `ui-ux-pro-max`, `hallmark`).
- **What to do.** Run the independent verification checks per
  `workflows/verify.md`: state transitions + invariants, edge cases (especially
  form/submission edge cases and double-submit), stale visible-vs-hidden state,
  reduced-motion (emulated when Playwright is available, else
  `environment_unavailable`), responsive/environmental behavior, and the
  project's actual build contract. Record outcomes and every finding (severity
  + origin) in state and `verification-report.md`.
- **Artifact.** Write `.webfoundry/artifacts/verification-report.md`.
- **Validation gate.** Verification ran (or honestly recorded
  `environment_unavailable`). P0/P1 findings remediated with the smallest
  targeted fix and closed only after regression verification passes.

## Completion
Mark the workflow `done` in `.webfoundry/state.yaml`. The page is judged by
the primary CTA: whether a visitor with intent would naturally move to submit.
That is the metric of success, above any aesthetic flourish. The `final-report`
confirms no open P0/P1 issues, including any from the independent verification
stage.