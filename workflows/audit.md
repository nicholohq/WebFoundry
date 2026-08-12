---
name: Audit
workflow: audit
---

# Audit Workflow Guide

**Purpose.** Audit a website without modifying it, unless the user explicitly
requests changes. Default profile: `standard`. This workflow is read-only by
design — the `no_modification: true` rule (from `manifest/workflows.yaml`,
mirrored in `SKILL.md` section 1) is unconditional unless the user says otherwise.

**Source of truth.** Stage ids, names, capabilities, and artifact names here are
verbatim from `manifest/workflows.yaml`. Provider priority lists from
`manifest/capabilities.yaml`; installed providers from `manifest/providers.yaml`.

## The no-modification rule

- This workflow MUST NOT modify the project. You inspect, test, and report —
  you do not edit source files, change layout, or "improve" anything.
- Modes of the audit (visual, UX, conversion, accessibility, performance) all
  run against the existing site exactly as it is.
- If the user asks for a change during the run, stop and confirm scope: either
  switch to `polish`/`redesign`, or take the requested change as an explicit
  override and record it in state before proceeding.
- If you cannot resist overstepping, treat any modification urge as a
  violation. Findings are recommendations only.

## Operating conventions

1. **State.** After every stage, update `.webfoundry/state.yaml` — stage
   status, `current_stage`, and `provider_selections` (structured rationale
   per `references/project-state.md`). Record each stage's `verification`
   block (`passed` / `failed` / `skipped` / `environment_unavailable` — a
   check that could not run because a dependency is missing is NEVER
   `passed`) and its own `iteration_count`. Stored findings are the only
   thing kept between stages.
2. **Artifacts.** Written under `.webfoundry/artifacts/`. The `audit` stage
   collectively produces `audit.md`; the final stage produces `final-report.md`.
   Do not create empty artifacts for sub-stages that add nothing.
3. **Resume.** On interruption, read `.webfoundry/state.yaml`, find the first
   stage not `complete`, and resume there. Never redo completed stages.
4. **Provider resolution.** For each stage's capability, pick the first
   installed provider from the ordered list in `manifest/capabilities.yaml`,
   verified against `manifest/providers.yaml`. Required capabilities without an
   installed provider are installed per bootstrap policy or stop the workflow
   with a clear explanation.
5. **Critique loop.** Audit does not include the usual fix-iterate critique, but
   findings still use the P0–P3 severity scale (P0 critical, P1 major,
   P2 moderate, P3 minor). Prioritise the final recommendations P0 → P3 so the
   user knows exactly what to fix first.
6. **Autonomy.** Because this workflow is read-only, weigh the `audit`
   recommendations based on probability of being actionable, and tell the user
   which ones conflict with each other when framing the report.

## Stage sequence

### Stage 1 — Inspection (`inspect`)
- **Capability:** `web-quality` (required).
- **Provider.** First installed from the `web-quality` list
  (`web-quality-audit`, `impeccable`).
- **What to do.** Set up the audit subject: URL or working tree, tech stack,
  what is being assessed, and the baseline environment. Run a fast technical
  pass (load, crawl surface, and gather candidate URLs / screens).
- **Artifact.** None; feed the picture into your state.
- **Validation gate.** You can reliably load and exercise the site and have
  real measurements rather than guesses.

### Stage 2 — Visual Audit (`visual-audit`)
- **Capability:** `design-critique` (required).
- **Provider.** First installed from the `design-critique` list (`hallmark`,
  `impeccable`, `frontend-design`).
- **What to do.** Attend visuals from the target customer's perspective: layout,
  typography, colour, imagery, hierarchy, responsiveness. Find defects and
  score them P0–P3.
- **Artifact.** Write `.webfoundry/artifacts/audit.md` (accumulate findings here).
- **Validation gate.** Visual findings recorded with specificity (where, why,
  severity) — not "header is ugly" but "header text overlaps the logo at
  375px".

### Stage 3 — UX Audit (`ux-audit`)
- **Capability:** `ux-information-architecture` (required).
- **Provider.** First installed from the `ux-information-architecture` list
  (`ui-ux-pro-max`, `impeccable`, `hallmark`, `frontend-design`).
- **What to do.** Assess hierarchy, findability, navigation, information
  architecture, and key flows; check interaction state coverage.
- **Artifact.** Update `.webfoundry/artifacts/audit.md`.
- **Validation gate.** UX findings are tied to real flows (for real user
  goals) and each carries a severity.

### Stage 4 — Conversion Audit (`conversion-audit`)
- **Capability:** `conversion` (required).
- **Provider.** First installed in `manifest/capabilities.yaml` order for
  `conversion` (`landing-page-craft`, `ui-ux-pro-max`, `hallmark`,
  `impeccable`).
- **What to do.** Evaluate CTA hierarchy, trust signals, value clarity,
  lead-gen friction, and conversion path. Note persuasive weaknesses with
  the actual goal in mind.
- **Artifact.** Update `.webfoundry/artifacts/audit.md`.
- **Validation gate.** You can name the single most money-left-on-the-table
  issue on the site; every conversion gap is prioritised.

### Stage 5 — Accessibility Audit (`a11y-audit`)
- **Capability:** `accessibility` (required).
- **Provider.** First installed from the `accessibility` list
  (`accessibility`, `web-quality-audit`, `hallmark`, `ui-ux-pro-max`,
  `impeccable`).
- **What to do.** WCAG AA audit: semantic structure, keyboard navigation, ARIA,
  focus, contrast, screen-reader flow. Run an automated scan (axe-core style)
  and hand-check critical paths.
- **Artifact.** Update `.webfoundry/artifacts/audit.md`.
- **Validation gate.** Every accessibility failure has a location, a WCAG
  reference, and a severity, and P0/P1 are cleanly separated.

### Stage 6 — Performance / Quality Audit (`perf-audit`)
- **Capability:** `web-quality` (required).
- **Provider.** First installed from the `web-quality` list
  (`web-quality-audit`, `impeccable`).
- **What to do.** Core Web Vitals, loading performance, SEO, best practices,
  security surface, and technical debt; check responsive behaviour at key
  breakpoints.
- **Artifact.** Append to `.webfoundry/artifacts/audit.md`.
- **Validation gate.** Real measurements (lab or field) recorded, with
  recommended fixes that map to each P0/P1 finding.

### Stage 7 — Recommendations (`recommendations`)
- **Capability:** `design-critique` (required).
- **Provider.** First installed from the `design-critique` list (`hallmark`,
  `impeccable`, `frontend-design`).
- **What to do.** Consolidate all findings into a final report: prioritised
  recommendations P0 → P3, quick wins, cost of effort, and expected impact.
  Frame in the target customer's perspective. Recommend a follow-on workflow
  (e.g. `polish` for in-place fixes, `redesign` for an overhaul) but do not
  run it unless the user asks.
- **Artifact.** Write `.webfoundry/artifacts/final-report.md`. Keep
  `audit.md` as the detailed findings journal.
- **Validation gate.** The final report is self-contained: a senior reviewer
  could act on it without redoing your work, and it makes an explicit
  recommendation paragraph about what to do next.

## Completion
Mark the workflow done in `.webfoundry/state.yaml`. Report only what you
found — and reaffirm no project files were changed.