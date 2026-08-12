# Quality Gates

> **Canonical source:** the machine-readable definition of the gates — ids,
> categories, minimum bar, extended set — lives in
> `manifest/quality-gates.yaml` (added v0.1.1; verification category added
> v0.1.2). This reference documents the intent and how to run the gates; the
> manifest is the data that verification and the final report consume. Keep the
> two in sync.

## Purpose

Quality gates are the mechanical check that a run may be called complete.
Every build, redesign, and landing-page workflow must pass the minimum bar
before it is reported done, and should evaluate the extended set so that the
final report gives a fair picture of what was delivered. The gates match
`SKILL.md` Section 8 (Quality Gates) and `manifest/quality-gates.yaml`
(canonical) and are recorded in the `final-report.md` artifact as a checklist.

## Scope

- Minimum bar: required. Any failing item is a blocker for "complete".
- Extended set: the full evaluation used to sanity-check the result and to
  feed the final report; failures noted, not necessarily blocking.
- Subjective scoring: complementary, not the gate that decides completion.

## The minimum bar

Every build, redesign, and landing-page result must pass all of these before
the run is considered done:

- [ ] Functional - all features work. Links navigate, forms submit, nav
  collapses, no dead ends.
- [ ] Responsive - the site works on mobile, tablet, and desktop viewports,
  with no broken layouts at standard breakpoints.
- [ ] Accessible - meets WCAG AA minimum for semantics, keyboard operation,
  contrast, and screen-reader content.
- [ ] Business-aligned - serves the goals recorded in `strategy.md`; the
  visitor understands the offer and intended action.
- [ ] Clear primary CTA - on each entry view the primary call to action is
  visible in the page structure and the visitor knows the next step.
- [ ] No obvious visual defects - no misalignment, missing assets, clipped
  text, or broken layers that a normal visitor would notice.
- [ ] No critical performance problems - no blocking render work or
  oversized payloads; the page loads a usable state promptly.

Pass/fail note on the minimum bar: a failing item is recorded in the final
report as a known limitation, and no run is reported complete while a
minimum-bar item fails. `audit.md` and the audit / quality stage are the
place the evidence is recorded.

## The extended evaluation set

Beyond the minimum bar the run should evaluate, and record the outcome of,
the extended set:

- **Business alignment** - does the page believe what the business wants
  a visitor to believe? Does it materially change visitor behaviour?
- **UX** - is orientation, legibility, interaction predictability, and
  cognitive load appropriate to the task?
- **Visual design** - hierarchy in service of content, visual breath, focus,
  and space quality.
- **Typography** - the type pairing, hierarchy, and readability across states
  and viewports.
- **Composition** - alignment, grid behaviour, and balance on every screen.
- **Conversion path** - the primary and secondary CTAs, the trust signals,
  and the intended user flow map to the strategy.
- **Responsive behaviour** - behaviour across fluid widths, not just the
  breakpoints.
- **Accessibility** - extended, beyond the minimum: empty states, focus
  order, reduced-motion handling, verified against a reference.
- **Motion against the spec** - if `motion-spec.md` exists, motion matches
  its chosen level and honours reduced-motion.
- **Technical quality** - lazy loading, semantic structure, no syntax or
  runtime errors, stable asset references.
- **Consistency** - components, spacing, and states are consistent
  throughout the site, no style drift from the design decisions.

Each item gets a pass / fail / n/a notation in the final report, with a
short note explaining the evidence. The extended set is recorded thoroughly
even when none of the items would block the completion.

## The verification gates (v0.1.2)

`manifest/quality-gates.yaml` gained a `verification` category (six
evidence-backed gates). These are evaluated and recorded by the **independent
verification layer** — the `verify` workflow and the `verification` stage of
producing workflows (`workflows/verify.md`) — NOT by the conformance polish
pass. They exist because conformance ("does it satisfy the requirement?") and
verification ("does it remain correct across transitions, states,
environments, and edge cases?") solve different problems.

- **`verify-state-integrity`** — a user transition must reconcile all
  dependent state, including hidden/submitted values. A visible card changing
  while a hidden form field keeps the old value fails this gate.
- **`verify-transition-invariants`** — state-machine transitions preserve
  invariants: navigation clears invalid state, filters do not leave stale
  selections, asynchronous state cannot disagree with the visible UI.
- **`verify-reduced-motion`** — with `prefers-reduced-motion: reduce`
  emulated, spatial transforms are removed/disabled where required, content
  stays visible, interactive elements stay usable, and normal-motion behavior
  was not accidentally removed.
- **`verify-build-contract`** — the project's actual developer-facing build
  command (`npm run build`, detected from `package.json`) executes
  successfully. A substituted underlying tool (`vite build`) is not an
  acceptable substitute.
- **`verify-regression-integrity`** — each remediated finding has a targeted
  regression check confirming the original failure is gone before the finding
  is closed.
- **`verify-environment-aware`** — verification records enough environment
  (OS, shell, host, Node, package manager, browser/Playwright availability,
  actual command, result) to distinguish `passed` / `failed` / `skipped` /
  `environment_unavailable`. A check that could not run is never `passed`.

All six live in the `extended_set`: they are recorded for the final report and
a P0/P1 finding from any of them still blocks completion via the severity
system (`references/issue-severity.md`). They do not inflate the minimum bar.

## When a verification gate fails (v0.1.2)

A failed verification gate means a defect was found — it becomes a formal
finding that flows through the remediation lifecycle, it does not stop at the
gate. The canonical mechanics live in `workflows/verify.md` (Stage 7 —
Regression Verification, and the operating conventions) and
`references/project-state.md` (the `findings` schema); this section summarizes
the flow so a gate failure has a defined outcome:

```
finding detected
→ severity + origin recorded   (P0–P3; origin: planned / implementation / verification)
→ targeted remediation plan    (smallest appropriate fix; not a redesign)
→ implement the fix
→ regression verification      (original failure gone; related checks still pass)
→ re-run the relevant verification check
→ finding resolved only after regression passes
```

Rules carried through from the existing documentation:

- **Severity first.** Severity (P0–P3) is recorded and never replaced by
  origin (`references/issue-severity.md`).
- **P0/P1 block completion.** A P0/P1 finding from a verification gate blocks
  the run being reported complete, per the severity system
  (`references/issue-severity.md`) — even though the gates themselves live in
  the `extended_set`.
- **Targeted, not redesign.** The remediation is the smallest appropriate fix
  that preserves approved requirements, business rules, visual direction,
  working behavior, and scope (`workflows/verify.md`).
- **Regression before resolve.** A finding reaches `status: resolved` only
  after `regression.status: passed`. `regression.status:
  environment_unavailable` means the finding stays open and is reported as a
  limitation — it is not resolved on that basis. See `references/project-state.md`.

The finding → remediation → regression relationship is recorded explicitly in
`.webfoundry/state.yaml` (`webfoundry.findings`) and `verification-report.md`,
so every verification gate outcome is auditable end to end.

## How the gates are run

- The quality gate is run by the run's Quality Assurance stage / audit, not
  by hoping. The result is recorded as a checklist; the evidence is kept.
- The minimum bar is checked strictly and objectively. If the gate fails,
  do not declare the run done: route the failing item into the critique /
  pending fixes at the appropriate stage (root-cause, not symptom).
- The extended set is evaluated at the same time and reported as notes, so
  the user reading `final-report.md` sees what to prioritise next.

## Scoring, and what it is for

WebFoundry deliberately does not give the site a subjective score out of ten
that acts as the primary gate. Instead:

- The authoritative gate is the minimum bar - a hard, objective checklist.
- The extended set is the complement and sanity check: it catches the
  polish items that are not blockers but would embarrass a professional run.
- Subjective judgment (taste, "does this look great?") has a role, but it
  is a reviewing input, never the pass/fail signal. That follows the design
  principles: distinctiveness is preferred, but distinctiveness belongs in
  the analysis and the visual direction, not in a final confidence call.

A run is "complete" when the minimum bar passes and the extended set has
been evaluated and recorded - with the gaps visible in the final report.
Anything stronger ("it's ready, all good") is the domain of the Visual
Critique stage which must still run before completion is claimed
(`references/design-principles.md` principle 5).