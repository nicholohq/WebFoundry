# Issue Severity (P0–P3) and Finding Origin

## Purpose

WebFoundry classifies every issue found during a critique, audit, quality, or
**independent verification** pass on a fixed severity scale so that fixes are
prioritized deterministically. Severity is defined in `SKILL.md` §7 and
applied in the Visual Critique stage, the audit workflows, the quality gates
(`manifest/quality-gates.yaml`), and the independent verification layer
(`workflows/verify.md`).

Every issue also carries an **origin** (below) that records *where* it was
discovered. Severity and origin are orthogonal: severity says how bad it is,
origin says how it was found. An issue keeps its severity no matter its origin.

## The scale

| Level | Name | Meaning | Gate behavior |
|---|---|---|---|
| **P0** | Critical | Broken functionality, inaccessible, major UX failure, a false verification claim, a data/content loss | Must fix before the run may be reported complete |
| **P1** | Major | Significant design, UX, or conversion problem that materially hurts the business goal or a primary flow | Must fix before the run may be reported complete |
| **P2** | Moderate | Visual/UX inconsistency or suboptimal execution that a careful reviewer would notice | Fix if cheap; otherwise record as known limitation |
| **P3** | Minor | Polish niceties; no impact on the business goal or primary flows | Record and deprioritize; do not gold-plate while P0/P1 remains |

## Priority rule

Always prioritize P0 → P1 → P2 → P3. Never fix a P3 while a P0/P1 UX problem
remains. The critique loop (max 3 iterations) requires fixing P0/P1 before
re-verifying; P2/P3 are fixed only if cheap. After the iteration cap is
reached, remaining issues are reported as known limitations in
`final-report.md` — they are not hidden.

P0/P1 findings from the independent verification layer take precedence over
unrelated polish work (`workflows/verify.md`, remediation loop).

## Finding origin

Every finding records an `origin` value so artifacts and state can attribute
issues to the process that discovered them. Allowed values:

| `origin` | Meaning |
|---|---|
| `planned` | The issue was already present in the approved specification or implementation plan (known/accepted before work began). |
| `implementation` | The issue was discovered while implementing, polishing, designing, or performing normal quality work (the conformance path). |
| `verification` | The issue was specifically discovered by the independent verification workflow (`workflows/verify.md`) — e.g. stale hidden state, a transition/invariant violation, an un-emulated reduced-motion case, or a failing actual build contract. |

Rules:

- `origin` is required on every recorded finding and is one of the three
  values above — no other values.
- `origin` is distinct from `severity`. Do not replace P0–P3 with origin.
  Example: a stale-date field discovered by the verification layer is
  `severity: P1, origin: verification`, not just "verification".
- Origin is usable in state and artifacts: `references/project-state.md`
  defines the `finding` schema (id, severity, origin, status, remediation,
  regression); `workflows/verify.md` and `references/artifact-contract.md`
  record origin in `verification-report.md`.
- A `verification`-origin finding is the strongest evidence a defect was
  missed by the conformance pass — remediate it (targeted fix), then close it
  only after regression verification succeeds.

## Examples

- **P0** — hero image fails to load on the booking page and the fallback is
  broken; primary CTA is unreachable by keyboard; a verification check that
  could not run was recorded as passed; the project's actual `npm run build`
  fails on the developer's platform (`origin: verification`).
- **P1** — the primary CTA is below the fold on every viewport; a section
  overflows horizontally on mobile, breaking the layout; a page 404s from
  primary navigation; a user transition changes the visible UI but leaves
  hidden/submitted state stale (`origin: verification`).
- **P2** — heading hierarchy is off by one level in two sections; a card grid
  has inconsistent spacing between breakpoints; a `.reveal`-style element still
  runs spatial motion under `prefers-reduced-motion: reduce` (`origin:
  verification`).
- **P3** — a button shadow is one value off the design token; alt text could
  be more descriptive.

## Relationship to quality gates

The quality gates in `manifest/quality-gates.yaml` define the minimum bar; a
gate failure is treated as a P0/P1-level blocker for reporting completion
(see `references/quality-gates.md`). Severity here and the gate levels there
are two views of the same rule: a run is complete only when no P0/P1 issue
remains and every minimum-bar gate passes.
