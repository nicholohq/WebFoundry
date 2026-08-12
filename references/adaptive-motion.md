# Adaptive Motion and 3D

## Purpose

Motion and 3D are not automatically good. Both are expensive in performance,
accessibility, and attention, and both are frequently added merely because
the tooling exists. The adaptive motion decision exists so that every
motion-related stage selects its level on evidence, before any work happens,
and records the reasoning. This is the reference for the capability
`motion` and the adaptive stages defined in `manifest/workflows.yaml`:
the Motion stage of build, redesign, and landing-page workflows, the Motion
/ Interaction Polish stage of the polish workflow, and the Advanced Motion
and 3D Suitability Evaluation stages of the immersive workflow.

Parallel: `SKILL.md` Section 6 (Adaptive Motion and 3D) and the two design
principles in `references/design-principles.md` that forbid gratuitous motion
and gratuitous 3D.

## The nine evaluation criteria

Before choosing a level, evaluate the proposed motion or 3D work against all
nine criteria. A criterion answered "no", "weak", or "unknown" is a mark
against the level - it does not alone veto, but it must be outweighed by the
others, and the weighing must be explicit.

1. Brand fit - does the motion match the brand's personality and the visual
   direction established in `visual-direction.md`? A playful spring for a
   toddler toy is on-brand; the same motion for a law firm is off-brand.
2. Business goals - does it visibly serve conversion, trust, comprehension,
   or clarity as stated in `strategy.md`?
3. Audience - will the actual target customer appreciate it, or will it
   read as gimmick?
4. UX benefit - does it improve understanding, orientation, or flow, rather
   than decorating an existing flow?
5. Content availability - do we have the assets (film, 3D models, coherent
   imagery) to support it? A cinematic hero needs material to be cinematic
   with.
6. Performance budget - can the page afford the payload (script, textures,
   shaders) within its Core Web Vitals target?
7. Device considerations - does it hold up on the target devices, including
   low-end mobile and slow networks?
8. Accessibility - can the motion be made accessible, including respect for
   reduced-motion and pause preferences? Motion that cannot be made
   accessible is motion that should not ship.
9. Complexity-of-implementation - is the added build and maintenance cost
   justified by the value gained?

## The level scale

The decision produces a level on a defined scale, low to high:

- NO MOTION - no animation, transitions kept to the necessary minimum (e.g.
  hover state changes). Appropriate for content-heavy utilitarian sites.
- MICRO-INTERACTIONS - small, purposeful feedback, button states, focus
  states, spinners, accordions. This is a responsible baseline for almost
  every site.
- SCROLL MOTION - scroll-triggered reveals, parallax, sticky sections,
  attention guidance tied to the reading flow.
- CINEMATIC MOTION - choreographed multi-element animations, held sequences,
  a film-like narrative pace.
- ADVANCED / IMMERSIVE - sustained animation systems, full-screen scene
  transitions, deep storytelling, heavy involvement of the scroll.
- 3D - three-dimensional scenes, WebGL / Three.js experiences, physically
  moving space.

Levels are cumulative in ambition and cost. Typically a higher level requires
a stronger pass on the nine criteria; 3D requires the entire evaluation to
be explicit in writing.

## "3D is not justified" is a valid outcome

A frequent mistake is expecting the highest level to be the expected
outcome. That is wrong. The correct outcome is the lowest level that
honest answers to the nine criteria permit. The reasoning is recorded and
"3D is not justified." is a complete, correct result - not a failure and
not a placeholder. It is what most businesses should receive. The decision
is enrolled in the state; the workflow proceeds under that level, and a
later critique loop may not reintroduce 3D or motion above the recorded
level without new evidence.

## Worked example sketches

- Construction company: a service business with hard, task-driven visitors
  (project photos, budgets, enquiries). NO MOTION or MICRO-INTERACTIONS is
  right; the 3D evaluation calls "3D is not justified" because nothing in
  brand, audience, or budget warrants heavy WebGL.
- Luxury resort: brand and imagery carry an experience story; a premium
  booking page. SCROLL MOTION to CINEMATIC MOTION is defensible, using
  owned film and photography. 3D only if the resort has an actual space to
  show and the audience accepts it; otherwise still "not justified".
- Creative studio: the studio's product is its process; a portfolio site
  where the claim of the business is inventiveness. 3D is possible here -
  and a 3D flagship piece can be a distinctive statement - provided the
  performance budget and accessibility are handled.
- Local services (plumbers, accountants): clarity is the product. The
  visitor wants booking and trust. NO MOTION or light micro-interactions;
  heavy 3D would actively cost conversion. "3D is not justified" is the
  correct outcome.

## Accessibility and reduced-motion

Whatever level is chosen, accessibility is non-negotiable:

- Respect `prefers-reduced-motion` and scale the experience back to
  micro-interaction (or nothing) for those users.
- Provide pause / stop / hide motion for anything sustained (WCAG 2.2.2).
- Never use motion to convey the only meaning; static equivalents must exist.
- Keyboards and screen readers must work identically in a static state.

## Where the decision is recorded

The outcome of the decision is written to the motion specification, the
`motion-spec.md` artifact in `.webfoundry/artifacts/`. The chosen level,
date, and the weighing of the nine criteria are also recorded in
`.webfoundry/state.yaml` for the relevant stage. Critics and later stages
read the decision from these records, never from model memory. If the level
later needs to change, the change is recorded with its rationale and must be
justified against the same criteria.