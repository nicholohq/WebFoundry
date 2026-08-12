# Artifact Contract

## Purpose

WebFoundry is an orchestrator built on artifacts as the memory of a project.
Every professional website is a chain of decisions - who the business is, what
the strategy is, how the site looks, what moves, what was reviewed - and if
those decisions live only in a model's conversational memory, they are
unreproducible and unreviewable, and a resumed or re-run workflow can drift
silently. The artifact contract makes those decisions explicit files that
stages write and later stages read.

Requirement language: "must" and "must not" are binding on every workflow
run. "should" marks a recommended default.

## The INPUT, SPECIALIST, ARTIFACT, VALIDATION contract

Every artifact-producing stage follows the same four-part contract described
in `SKILL.md` Section 5 (Artifact-Based Handoff):

```
INPUT        - the user's context plus the prior artifacts the stage needs
SPECIALIST   - the invoked provider for the stage's capability
ARTIFACT     - a structured document written to .webfoundry/artifacts/
VALIDATION   - the artifact exists, is complete, and satisfies its criteria
```

Consequences:

- A stage may not write its result only into the conversation and claim
  success. If the stage declares an artifact in its workflow, it writes
  that artifact and validates it before the run proceeds.
- Stages must not assume a prior stage's reasoning is still in model
  memory. They read the artifact, or validation fails.
- A workflow can be resumed by reading artifacts and `state.yaml` without
  re-running completed stages.

## The artifacts directory

Artifacts live under the project's `.webfoundry` directory, one file per
artifact type:

```
.webfoundry/artifacts/
  business-brief.md
  strategy.md
  visual-direction.md
  sitemap.md
  design-spec.md
  motion-spec.md
  implementation-plan.md
  audit.md
  critique-report.md
  final-report.md
  verification-report.md   # v0.1.2 — independent verification record
```

Within a single run an artifact is overwritten or revised in place. Historical
versions, when needed, are preserved under `.webfoundry/logs/`. Project state
(`state.yaml`) sits at the `.webfoundry/` root, alongside `artifacts/`,
`decisions/`, `lessons/`, `evaluations/`, and `logs/`.

## Artifact types

| Artifact | Producer stage | What it records |
|---|---|---|
| `business-brief.md` | Business Discovery | the business, its offer, its audience, its value proposition, competitive landscape, content needs |
| `strategy.md` | Website / Conversion Strategy | positioning, core message, conversion path, how goals and CTA hierarchy work |
| `visual-direction.md` | Visual Direction | the thesis, the chosen direction, and the aspect set: tokens, typography, colour, surfaces, imagery, icons, motion personality |
| `sitemap.md` | UX / Information Architecture | page list, hierarchy, navigation, IA decisions |
| `design-spec.md` | Interface Design | concretised layout, components, grids and their interactive states |
| `motion-spec.md` | Motion (adaptive) / Advanced Motion / 3D Evaluation | the chosen adaptive level and the supporting reasoning (or "no motion / 3D not justified") |
| `implementation-plan.md` | Frontend Implementation | build order, technology choices, how the design is to be realised |
| `audit.md` | Audit / Quality stages | findings with evidence, separated from recommendations |
| `critique-report.md` | Visual Critique | critique loop results with P0-P3 severities and outcomes |
| `final-report.md` | End-of-workflow report | the completed run: decisions, gates, remaining limitations |
| `verification-report.md` | Independent Verification (`verify` workflow / `verification` stage) | the independent verification record: what was tested, why, environment, commands, browser availability, results, findings with severity + origin, remediation + regression state |

## Naming and structure conventions

- File names are lowercase, hyphenated, with the `.md` suffix, exactly as in
  the list above. The name is stable within a run because `state.yaml` and
  later artifacts reference these paths.
- Front matter is short and header-based: workflow and stage identity, date,
  profile. The body then covers the artifact's content, then closes with an
  explicit "Open questions / limitations" section recording unresolved items.
- Each artifact is self-contained. It repeats the context it needs rather
  than assuming the reader shares conversational context.
- Artifacts are written as Markdown (prose and tables where helpful). No YAML
  and no executable code inside them.

## When each artifact is required versus optional

Which artifacts a run produces is driven by `manifest/workflows.yaml`:

- Stages whose artifact is marked `required: true` must write and validate
  that artifact.
- Stages marked `required: false` (for example Motion (adaptive) and Final
  Polish) are executed only when the context justifies them; when they are
  skipped, no empty artifact is manufactured.
- `audit.md` and `critique-report.md` are produced whenever the respective
  Audit and Critique stages run, regardless of workflow profile.
- Artifacts are never fabricated empty "for completeness". An artifact is
  written only because the stage actually produced its content.

## Validation criteria per artifact

Validation asks: is the artifact present and complete - not merely present.
It is a mechanical and structural check, not an aesthetic review.

- `business-brief.md`: must establish who the business is, who the audience
  is, and what the primary goal is, concretely enough that `strategy.md` can
  cite it.
- `strategy.md`: must record the core message and the conversion / hierarchy
  intent aligned to the brief. Recorded inconsistencies with the brief must
  be flagged before proceeding.
- `visual-direction.md`: must contain both the creative thesis and the
  concrete aspect set. A generic suggestion with no committed surfaces,
  colour, or typography does not validate.
- `sitemap.md`: must list pages, primary navigation, and hierarchy.
- `design-spec.md`: must specify layout, hierarchy, and interactive states per
  screen and responsive behaviour, workable as input to implementation
  without inventing major design decisions on the fly.
- `motion-spec.md`: must record the chosen level on the adaptive scale and
  the reasoning against the nine criteria, or record the valid "no motion"
  / "3D is not justified" outcome. (See `references/adaptive-motion.md`.)
- `implementation-plan.md`: must map each deliverable back to the design
  spec so an implementer can proceed without the designer.
- `audit.md`: must separate evidence-backed findings from recommendations.
- `critique-report.md`: must classify issues P0-P3, prioritise actions, and
  state which severities remain unresolved.
- `final-report.md`: must record the quality-gate results, the remaining
  limitations, the iteration counts, and provider selections.
- `verification-report.md` (v0.1.2): must record what was tested and why, the
  environment (OS, shell, host, Node, package manager, browser/Playwright
  availability), the actual commands executed, the result of each check
  (`passed` / `failed` / `skipped` / `environment_unavailable`), and every
  finding with `severity` + `origin` (`planned` / `implementation` /
  `verification`) plus its remediation and regression state
  (`references/project-state.md`). A check that could not run must be recorded
  `environment_unavailable`, never `passed`.

A stage whose artifact fails validation must not be reported complete; it
returns to the specialist stage to be re-produced or fixed.

## Why hidden model memory is forbidden

Relying on hidden model memory produces the same three failures every time
it is attempted:

- A resumed run improvises the next steps because the record of what was
  decided is missing.
- A later stage invents visual details that were only implied in a previous
  conversation.
- A critique loop repeats the same issue because the fix was never recorded
  in a place the next iteration reads.

The artifact contract removes all three. When in doubt whether a decision
deserves an artifact: the answer is yes - write it down, validate it, and
make it findable at its standard path.