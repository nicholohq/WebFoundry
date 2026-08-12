# Visual Direction

## Purpose

The Visual Direction stage decides how the website will look, feel, and
communicate at a glance. It is the first concrete design output after business
discovery and strategy, and it is the reference that Interface Design and
Frontend Implementation build against. Everything later in the workflow
inherits its choices, so the stage must be deliberate, evidence-based, and
specific to the business.

## The visual-direction capability

The `visual-direction` capability (declared in `manifest/capabilities.yaml`)
is required for the build, redesign, landing-page, and immersive workflows,
and optional for polish. It is satisfied by an ordered provider list -
currently `web-visual-direction`, `hallmark`, `ui-ux-pro-max`,
`frontend-design`, and `impeccable` - with the highest-priority installed
provider selected according to the resolution algorithm in `SKILL.md` and
invoked through the host skill mechanism. The orchestrator routes to the
provider; it does not copy the provider's capability into itself.

## Gathering enough context before choosing

The visual direction must never be produced cold. Before the provider is
invoked, the orchestrator gathers sufficient context from the artifact chain:

1. The `business-brief.md` artifact, for the business, its audience, and
   its competitive landscape.
2. The `strategy.md` artifact, for positioning and conversion goals.
3. The workflow's active profile (`standard`, `premium`, `conversion`,
   `immersive`), which adjusts the ambition of the art direction.

"Enough" means the stage can answer, concretely: who is the visitor, what
must they believe, what should they feel, and what should they do. If these
answers do not exist in earlier artifacts, the discovery and strategy stages
must establish them before invoking the visual provider. A visual direction
developed without business context is the most direct route to generic
output - and a direct violation of the first design principle.

## The visual thesis workflow

The stage works through an explicit thesis rather than free-form styling:

1. Synthesise from the business signal a one-paragraph creative premise:
   what the business stands for and the visual statement that premise
   suggests.
2. Propose a small set of distinct directions - typically two or three that
   differ in underlying intent (editorial-luxury, modern-architectural,
   cinematic-industrial), not merely in accent colour.
3. Evaluate each direction against the business brief, the audience, and the
   strategy, not against subjective taste.
4. Commit to one recommendation with recorded reasoning.
5. Hand the chosen direction off as a concrete aspect set for the Interface
   Design stage to execute.

The output is written to the `visual-direction.md` artifact so that later
stages read the direction from the filesystem rather than from model memory.
This is what makes the workflow reproducible and reviewable.

## Evaluating options before choosing

Each candidate direction is a scoring question, not a mood board:

- Does it fit the business's position in its market?
- Does it speak to the target customer described in the brief?
- Does it serve the conversion goal from the strategy?
- Does it survive mobile and tablet breakpoints?
- Can it be delivered within the workflow's performance and length budgets?

Directions that fail are eliminated; the survivors become the alternatives at
the human checkpoint (see `references/human-checkpoints.md`), always shown as
a small set with a clear recommendation rather than an open menu.

## Distinctive versus generic-AI

A distinctive direction has a point of view: it is a creative argument that
would look misplaced on a different business's website. A generic-AI
direction is a dataset average: muted gradients, stock imagery, geometric
shadowed cards, generic motion presets. To tell the two apart, apply the
"swap test" - place the direction beside a neighbouring business in the same
market. If it still reads as the intended business, it is distinctive; if it
reads as any business (or as "a website"), it is generic.

When the chosen direction fails the swap test, the orchestrator must not
accept it. Reflect, re-invoke the provider, or raise the concern to the user
as a visual direction choice. The workflow's ninth design principle
(`references/design-principles.md`) treats distinctiveness as a primary
quality.

## How the direction hands its aspects on to the next stages

The direction is not handed off as a mood board; it is handed off as a set of
concrete, named aspects that the Interface Design and Frontend
Implementation stages read and execute:

- Tokens - spacing, radii, elevation, breakpoint behaviour, and the value
  system of scales.
- Typography: the type system with roles, pairings, hierarchy, and the
  rationale for the choice.
- Colour: the palette including its reasoning, contrast values, and the
  roles each colour scales to.
- Surfaces: backgrounds, shapes, borders, treatments for cards, panels,
  and imagery containers.
- Imagery: the style of photography, illustration, or asset approach, with
  instructions for extending.
- Iconography: the icon style and the rules for their use.
- Motion: the motion personality and level (from the adaptive motion decision)
  that is consistent with the direction.

Each aspect is described in terms of purpose and constraint, so that later
stages can make small decisions that are consistent with the direction rather
than contradicting it.

## Freedom and responsibility

The provider brings freedom, and the orchestrator keeps the freedom aimed at
the business. The provider is expected to be opinionated and distinctive
rather than merely clean or safe. The orchestrator's responsibility is to
keep that freedom aligned: every delivered aspect must trace back to the
business brief and the strategy, and none may drift into spectacle. When a
direction looks impressive but does not serve the brief, the obligation to
root-cause and return to the business context is the same as any other stage
(see `references/design-principles.md`, principle 8).