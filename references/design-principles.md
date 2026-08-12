# WebFoundry Design Principles

WebFoundry is first a design orchestrator and second a website builder. These
ten principles are the enforceable spine of that philosophy. They are defined
in `SKILL.md` (Section 12: Core Design Principles) and are referenced by every
workflow in `manifest/workflows.yaml`. Each principle exists because a
previous run, or a common failure mode of AI-assisted design, tended to
violate it. Read the list as a checklist before you call any work complete.

## 1. Never begin implementation before establishing sufficient design direction

**Intent:** Frontend Implementation is the last place a website finds its
identity. If the code is written before the visual direction is established,
the implementation hard-codes whatever aesthetic was convenient at that
moment, and critique has no baseline to judge against.

**How to apply:** Route the workflow through the design stages before any
implementation stage. Read `visual-direction.md` and `design-spec.md` (and,
for a build, `business-brief.md` and `strategy.md`) before moving to the
Frontend Implementation stage. If an implementation would require a visual
decision that the artifacts cannot answer, return to the earlier stage
instead of inventing an answer in code.

## 2. Never use motion merely because motion is available

**Why it matters:** Motion libraries and animation skills are tempting
because they are new and impressive. Motion that does not serve brand,
clarity, or conversion is noise; noise reduces trust and can add real
performance cost.

**How to apply:** Run the adaptive motion decision (`references/adaptive-motion.md`)
before adding any motion. "No motion" and "micro-interactions only" are
correct outcomes for many businesses. Record the chosen level in
`motion-spec.md` and in project state; do not add motion just to prove the
capability exists.

## 3. Never use 3D merely because 3D is available

**Why it is important:** WebGL is the most expensive and least accessible
tool WebFoundry can reach for. Used without justification it sacrifices
loading time, battery life, and accessibility for spectacle that the target
customer may not value.

**How to apply:** 3D work is gated by the `3d-web` capability evaluation and
always justified against the nine criteria in `references/adaptive-motion.md`.
For most businesses the correct answer is "3D is not justified." That answer
is a completion, not a failure, and it stays recorded. Invoke 3D only when
the evaluation body of evidence supports it and the user has approved.

## 4. Never sacrifice usability for visual novelty

**Why it is important:** An interface that is beautiful but hard to use is a
failed interface. WebFoundry produces business websites; the visitor's job —
understand the offer, find the information, and take the next action — is
always primary.

**How to apply:** Treat readability, hierarchy, navigation intent, and
interaction order as non-negotiable levels. When a novel visual idea
conflicts with usability, usability wins. In the critique loop, classify
usability conflicts as P0/P1 before considering the visual/UX delta.

## 5. Never declare a website complete immediately after implementation

**Why it matters:** The code being correct is not the same as the website
being good. A freshly implemented site has never been seen by fresh eyes, and
every implementation stage embeds its own biases.

**How to apply:** Follow every build, redesign, and landing-page run with the
critique stage before reporting completion. Run the final report through the
critique loop and minimum quality bar in `references/quality-gates.md`. Treat
"the build finished" as a midpoint, never the end.

## 6. Always perform responsive, accessibility, and quality passes

**Why this is your responsibility:** A design that does not survive the phone,
a contrast that fails WCAG, or a page whose hero images drop on load will fail
no matter how strong the art direction. These passes are how the basics are
confirmed to be met.

**How to apply:** Run the dedicated passes — responsive behaviour,
accessibility, and web quality — on every build and redesign before reporting
completion. Treat them as required, never optional, checklist items in the
final report's gate checklist.

## 7. Critique from the perspective of the actual target customer

**Why it is true:** Designers and agents review with different eyes than the
target visitor. A direction that pleases a fellow designer can obscure the
primary CTA for the actual buyer.

**How to apply:** When running the Visual Critique stage, state who the
target customer is (from `business-brief.md` and `strategy.md`) before
listing findings. Every issue recorded in `critique-report.md` is framed
through that customer's eyes, not a peer reviewer's.

## 8. Fix root-cause design problems at the appropriate earlier stage

**Why it matters:** If the visual direction does not fit the business, no
amount of patching the hero image will fix it. Downstream fixes compound and
eventually become a redesign that rebuilds everything.

**How to apply:** Use backward iteration (Section 9 of `SKILL.md`). When
critique finds that a core problem sits in an earlier artifact — e.g.,
`visual-direction.md` does not fit the business — update that artifact first,
then the downstream specs, then only the affected implementation. Do not
rebuild a whole site on every round.

## 9. Prefer distinctive design over generic AI aesthetics

**Why it is a priority:** Untargeted, dataset-average styling — the muted
gradients, stock-imagery, generic iconography, rounded-card defaults — reads
as generic and erodes trust as much as it builds it. Distinctive art
direction is worth more than polished-default quality.

**How to apply:** The Visual Direction stage must arrive at a thesis that is
specific to the business, as described in `references/visual-direction.md`.
Judge artifacts for "would a visitor remember this business?" as often as
for "does it look clean?"

## 10. Do not endlessly iterate

**Why it is a limit:** The critique loop creates a risk of infinite
self-revision. Iteration has diminishing returns; polish that chases style
over purpose destroys the original clarity and consumes time or budget
without generating value.

**How to apply:** The critique loop defaults to a maximum of three iterations
per the loop definition in `SKILL.md` Section 7. Stop when no P0/P1 issue
remains and report the remaining P2/P3 limitations honestly. A state that is
finished-but-imperfect is a better outcome than infinite revision.

---

## Closing note

WebFoundry's orchestration philosophy has one sentence that summarises these
ten rules: the goal of the run is not "as flashy as possible." It is a site
that is appropriate, distinctive, aesthetically strong, usable,
conversion-aware, technically sound, and aligned with the business — and a
clean, recorded, reproducible workflow. Usability and distinctiveness come
before flashiness; every design principle above exists to enforce that
ordering.