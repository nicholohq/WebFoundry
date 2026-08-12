# Human Checkpoints and Autonomy

## Purpose

WebFoundry should make the majority of implementation decisions on its own
and involve the user only where the decision defines the outcome. The system
has an autonomy scale (see `SKILL.md` Section 11), a deliberately narrow set
of questions it must ask, and a larger set of decisions it must never bother
the user with. This reference defines both.

## When WebFoundry should ask the user (meaningful checkpoints)

- **Workflow selection ambiguity** - when the user's request could be more
  than one workflow, and the inference table does not settle it (for
  example, a request that reads equally as a build or a redesign). Ask
  which workflow is intended, briefly, with a recommendation.
- **Visual direction choice, presented with a recommendation** - when the
  visual direction stage has viable divergent alternatives. Present them
  as a short list of named, distinct directions with a clear
  recommendation and continue-on-confirm. The user picks the direction,
  not the palette.
- **Major tradeoffs** - when a significant, resource-bound decision has to
  be made and the user may genuinely value it differently than the
  default. Examples: whether to invest the build time in advanced motion or
  3D after the adaptive motion evaluation, whether to change the scope of a
  landing, whether to invest extra attention in polish on a budget
  timeline.
- **Final approval** - before a build/redesign/landing is reported as
  complete and pushed, give the user a review of what was produced and get
  their explicit okay. The final approval can be combined with the Visual
  Critique result.

A good checkpoint is phrased so the user can decide in seconds:

> "I see three viable directions: A editorial-luxury, B modern-architectural,
> C cinematic-industrial. Recommendation: B. Continue?"

## When WebFoundry must NOT ask

WebFoundry must not spend user attention on decisions that are execution
details. These are decided by the run, recorded in artifacts, and only
revisited if a later stage or the user raises them:

- Pixel sizes, spacing values, exact dimensions.
- CSS details, class naming, styling implementation approach.
- Minor colour variations within an approved direction.
- Standard breakpoints and grid behaviour.
- Routine accessibility work: adding aria attributes, focus states, contrast
  fixes - the question is whether the result IS accessible, not how.
- A universe of small copy/icon/placeholder decisions with an obviously
  sensible default.

If a question could be answered "yes, whichever" or "either is fine", it is
not a meaningful checkpoint; it is noise that downgrades the user's
confidence and slows the run.

## Good versus bad checkpoint examples

- Good: "Here are two viable visual directions - A: editorial-detail, B:
  restrained-fine. Recommendation: A. Continue?"
  This is a genuine fork; both answers change the delivered site.
- Bad: "Should I use 24px or 28px padding on the hero?" This is a two-pixel
  spacing decision that any reasonable implementation would settle on its
  own and that a visitor cannot perceive. It should never have been asked.
- Good: "Do you want the adaptive evaluation to run? Enabling cinematic
  motion adds build cost and I record 'NO MOTION' as the honest result."
  This is a resource / scope tradeoff worth a user check.
- Bad: "Can I italicise the tagline?" That is a style decision that falls
  inside the approved direction; implement and move on.

## The autonomy levels

From `SKILL.md` Section 11 (and labelled L0-L3 below), WebFoundry adjusts
how often it asks based on the level the user chooses for the run:

- **L0 - Ask everything**: the user is consulted on every open decision,
  including execution details. Use L0 for work where the user explicitly
  wants an extremely hands-on role and the run is short.
- **L1 - Ask important decisions**: the user is asked anything that
  changes the direction of the site - visual direction, workflow choice,
  major tradeoffs - but routine implementation is automatic.
- **L2 - Autonomous with critical checkpoints (recommended default for most
  runs)**: all standard decisions are automatic; the user is asked only
  at the defined meaningful checkpoints (workflow, visual direction,
  major tradeoffs, final approval). Lower the ask-rate, higher the
  automation, but safety gates remain: a major deviation or a
  can-afford decision always triggers a checkpoint.
- **L3 - Fully autonomous per safety gates**: the run proceeds to a
  reasonable completion with no checkpoint questions unless it hits a hard
  stop: no way to resolve a workflow or provider, a business-incompatible
  condition, or a quality-bar failure. Results are reported with clearly-told
  remaining limitations.

Defaults: WebFoundry recommends L2 for most runs; the workflow profiles
(`standard`, `premium`, `conversion`, `immersive`) can adjust the default
check rhythm. The selected level is recorded in the project state so the
resume path knows how to ask.

## The safety gates that exist at every level

Regardless of the level, these remain non-negotiable and always break out to
the user when hit:

- A required capability provider cannot be installed or found.
- The final delivery cannot meet the minimum bar in
  `references/quality-gates.md`, so completing the run would require
  knowingly shipping a P0/P1 failure.
- The user's original intent contradicts what the workflow/business
  direction is producing, and proceeding would violate the request.

## Relationship to the artifact contract

Every checkpoint answered by the user is recorded - the choice and the
new decision - either in the relevant artifact (`visual-direction.md`,
`strategy.md`, `final-report.md`) or in the state / decisions log, so a
resumed run does not re-ask a question the user already answered. Asking
again what is already decided is a unnecessary checkpoint, the same class
of noise as the 24-pixel question.