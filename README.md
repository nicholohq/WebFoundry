# WebFoundry

**Version 0.1.2**

> Portable AI Website Design & Development Orchestrator

WebFoundry is a portable "master skill / orchestrator" that takes a
**business description** and produces a production-ready website — or takes an
**existing website** and improves, redesigns, audits, polishes, or
**independently verifies** it.

It does not try to contain every design capability itself. Instead it
orchestrates specialized skills: it understands the business, determines the
appropriate design strategy, resolves the required capabilities, routes to
specialist skills, then inspects, critiques, iterates, and delivers a polished
result — and (v0.1.2) independently verifies that result across state
transitions, environments, and edge cases.

> **How to invoke:** In an agent host, activate the **WebFoundry** skill and
> say e.g. “Build a website for this business: …”, “Redesign this existing
> website: …”, “Audit this website without modifying it: …”, “Polish this
> website.”, or “Verify this website: does the state handling hold up?”. The
> rest is orchestrated by the skill itself.

## Why WebFoundry Exists

Generic "build me a website" prompts produce generic AI slop. A single
catch-all skill front-to-back is either too shallow in each design discipline
or too heavy to maintain.

WebFoundry's position:

- **Design is orchestrated, not crammed into one skill.**
- The system decides *which* skills are warranted per project and *in what
  order*, then follows a workflow, produces artifacts, critiques, and iterates
  with a hard maximum (3 rounds) so it never loops forever.
- It is **restraint-aware**: motion and 3D are used only when justified.
  "3D is not justified." is a valid, correct outcome.

## Architecture

```
WebFoundry
│
├── SKILL.md            Master orchestration skill
├── README.md           This document
├── LICENSE
├── CHANGELOG.md
│
├── manifest/           Structured data that drives the resolver
│   ├── capabilities.yaml  15 capabilities + priority-ordered providers
│   ├── providers.yaml     Verified provider registry (13 = 12 capability + 1 meta)
│   ├── workflows.yaml     7 workflows + profiles
│   └── quality-gates.yaml Canonical quality floors (7 categories)
│
├── workflows/          Human-executable stage-by-stage guides
│   ├── build.md        New website from a business description
│   ├── redesign.md     Redesign an existing site
│   ├── audit.md        Audit (no modification by default)
│   ├── polish.md       Polish an existing site in place
│   ├── landing-page.md Conversion-focused landing pages
│   ├── immersive.md    Build + advanced motion + adaptive 3D
│   └── verify.md       Independent verification (v0.1.2)
│
├── references/         Orchestration knowledge
│   ├── design-principles.md
│   ├── visual-direction.md
│   ├── adaptive-motion.md
│   ├── artifact-contract.md
│   ├── quality-gates.md
│   ├── project-state.md
│   ├── issue-severity.md
│   └── human-checkpoints.md
│
├── adapters/           Host-specific behavior (core stays host-agnostic)
│   ├── opencode.md
│   ├── claude-code.md
│   └── generic.md
│
├── bootstrap/          Environment/setup policy
│   ├── requirements.yaml
│   └── policies.yaml
│
├── scripts/            Helper scripts (extensible; v0.1 reserves the space)
└── tests/verification.md   Manual verification procedures
```

The **core is host-agnostic.** Only the adapters are host-specific: we run
first on OpenCode, stay compatible with Claude Code, and fall back to a
generic adapter everywhere else.

## Installation

WebFoundry is a portable skill package. There is no binary; it runs inside an
agent host that can load skills.

**For agent skills (recommended):** place the repository (or a symlink) into
your host's skill directory. On OpenCode the user skill directory is
`~/.agents/skills/` (e.g. copy `WebFoundry` to
`~/.agents/skills/WebFoundry/SKILL.md`, keeping the same internal layout).
The orchestrator skill will then be discoverable as **WebFoundry**.

**For local use:** clone and keep it anywhere; point an agent at `SKILL.md`.

### Requirements

- A skill-capable agent host (OpenCode recommended; Claude Code compatible)
- Node.js ≥ 18, npm ≥ 9, Git ≥ 2.30 (see `bootstrap/requirements.yaml`)
- The installed skills referenced by `manifest/providers.yaml`
  (the v0.1.1 default registry points at the 13 verified entries under
  `~/.agents/skills/` — 12 capability providers + 1 bootstrap meta-provider
  `find-skills`; install them via your host's/`find-skills`).

## OpenCode Usage

The OpenCode host loads WebFoundry as a skill and invokes it through its
`skill` tool. See `adapters/opencode.md`.

```
"Build a website for this business:"   [paste business]
"Redesign this existing website:"      [project]
"Audit this website without modifying it:"  [URL / project]
"Polish this website and make it feel more premium:" [project]
```

The orchestrator will:

1. Run **bootstrap** (environment + skill discovery + capability resolution).
2. Pick the right **workflow** (`build` for a business, `redesign` for an
   existing site, `verify` for independent verification, …; explicit intent
   always wins).
3. Run the workflow stage by stage, resolving each capability to the
   highest-priority **installed** provider, writing **artifacts** to
   `.webfoundry/artifacts/`, and updating **state** in `.webfoundry/state.yaml`
   (including per-stage `verification` blocks, per-stage `iteration_count`,
   structured `provider_selections` rationale, and — v0.1.2 — workflow-level
   verification state + findings; schema in `references/project-state.md`).
4. Run the **critique loop** (max 3 iterations, P0–P3 severity).
5. Run **independent verification** (v0.1.2) — state transitions, invariants,
   edge cases, reduced-motion, responsive/environmental behavior, and the
   project's actual build contract — recording findings with severity +
   origin and driving targeted remediation + regression.
6. Deliver a final report + quality-gate checklist.

Say "**Continue WebFoundry**" to resume an interrupted workflow.

## Claude Compatibility

The WebFoundry core is host-agnostic; Claude Code loads the same `SKILL.md`
and its skills/plugins model (see `adapters/claude-code.md`). Nothing in the
core depends on OpenCode-specific APIs.

## Capability System

`manifest/capabilities.yaml` declares 15 capabilities:

`business-understanding`, `visual-direction`, `frontend-design`,
`ux-information-architecture`, `conversion`, `design-critique`,
`responsive-design`, `motion`, `advanced-motion`, `3d-web`, `tailwind`,
`accessibility`, `web-quality`, `final-polish`, `verification` (v0.1.2).

Each is: description, `required_for` workflows, `optional_for` workflows, and
a **priority-ordered provider list** (deterministic fallback). Resolver
rules: pick the highest-priority **installed** provider; only consider install
if none is usable; verify after install; fall back otherwise.

The `verification` capability (v0.1.2) deliberately **reuses** the installed
audit-capable providers (`web-quality-audit`, `impeccable`, `ui-ux-pro-max`,
`hallmark`) — no new specialist skill is required. It powers the `verify`
workflow and the independent verification stage of producing workflows.

## Provider System

`manifest/providers.yaml` is the **verified** registry for this machine. All
13 entries were validated during implementation (v0.1.0) — each maps to an
actually-installed local skill under `~/.agents/skills/`. **13 entries =
12 `role: capability-provider` skills** (each advertises ≥ 1 capability and is
selectable by the resolver) **+ 1 `role: meta-provider`** (`find-skills`,
`capabilities: []`, used only by bootstrap to fill gaps). The v0.1.1 count
reconciliation: "13 providers" and "12 provider skills" were both correct
counts of the same inventory — the difference was counting the meta-provider
or not. Providers are distinct from capabilities: capabilities are intents
(`capabilities.yaml`); providers are installed skills that satisfy them.
Trust levels: `verified` / `community` / `unverified`; default policy allows
`verified` auto-install and **asks** before anything else
(`bootstrap/policies.yaml`).

If you add providers, verify the repo/source first — do not invent entries.

## Workflows

| Workflow | Default profile | What it does |
|---|---|---|
| `build` | standard | Business → strategy → visual direction → UX → design → implementation → adaptive motion → a11y → quality → critique → polish → **verification** |
| `redesign` | standard | inspect → audit → strategy → direction → redesign → impl → … → polish → **verification** |
| `audit` | standard | visual/UX/conversion/a11y/performance audits + recommendations. **No modifications** unless requested. |
| `polish` | premium | inspect → visual → responsive → motion → a11y → quality → **verification**; **no redesign**. |
| `landing-page` | conversion | Discovery → conversion strategy → direction → design → impl → … → polish → **verification** |
| `immersive` | immersive | Build + advanced motion + adaptive 3D evaluation + **verification** (Phase C) |
| `verify` | standard | Independent verification: state transitions, invariants, edge cases, reduced-motion, responsive/environmental behavior, build contract, regression |

Every producing workflow ends with an **Independent Verification** stage
(v0.1.2); the standalone `verify` workflow verifies an existing implementation.
The `audit` workflow is already verification-oriented and is not extended.

## Profiles

`standard` / `premium` / `conversion` / `immersive` adjust emphasis, not
structure. The default profile is set per workflow in `workflows.yaml` and
can be overridden.

## Bootstrap & Configuration

- **Bootstrap flow:** detect environment → detect host → detect skill system →
  discover skills → resolve capabilities → find missing providers → install
  (if permitted) → verify → ready.
- **Install modes:** `auto`, `ask` (default), `manual`.
- **Machine config:** `~/.webfoundry/` (`config.yaml`, `cache/`, `registry/`,
  `logs/`).
- **Project state:** `<project>/.webfoundry/` (`state.yaml`, `artifacts/`,
  `decisions/`, `lessons/`, `evaluations/`, `logs/`).
- **Idempotent:** re-running bootstrap must not reinstall what's already
  installed + verified.
- **Interfaces (v0.1 declarative):** `webfoundry doctor`, `webfoundry sync`,
  `webfoundry update` — schema/interface only; expanded later.

## Design Philosophy

The goal is **not** "make it as flashy as possible." It is: *appropriate,
distinctive, aesthetically strong, usable, conversion-aware, technically
sound, and business-aligned.* A construction company does not need WebGL; a
luxury resort might justify cinematic motion; a creative studio might justify
3D; a local service business needs clarity and trust over animation. The
orchestrator decides — see `references/adaptive-motion.md`.

Always: distinctive over generic-AI aesthetics; usability over novelty;
restraint over spectacle; never endless iteration.

## Independent Verification (v0.1.2)

Polish and verification solve different problems. **Conformance polish** asks
"does the implementation satisfy the approved requirement?"; **independent
verification** asks "does it remain correct across transitions, states,
environments, and edge cases?". The v0.1.2 lifecycle:

```
IMPLEMENTATION → POLISH → INDEPENDENT VERIFICATION → PASS / FINDING
      FINDING → SEVERITY + ORIGIN → TARGETED REMEDIATION
      → REGRESSION VERIFICATION → PASS (close)
```

- **Finding origin** — every finding records how it was found:
  `planned` (in the approved spec), `implementation` (found during
  building/polishing), or `verification` (found by the verification layer).
  Severity (P0–P3) is preserved and never replaced by origin.
- **Reduced-motion verification** — when Playwright is available the site is
  loaded, normal-motion checks run, `prefers-reduced-motion: reduce` is
  emulated, and animated elements are inspected for removed spatial transforms
  with content visible and controls usable. Without a browser, checks are
  `environment_unavailable`, never `passed`.
- **Build-contract verification** — the project's actual developer-facing
  build command (detected from `package.json`, e.g. `npm run build`) is
  executed, not a substituted underlying tool (`vite build`).
- **Remediation is targeted, not redesign** — the smallest fix that preserves
  approved requirements, business rules, visual direction, and scope; P0/P1
  findings take precedence over polish; a finding closes only after its
  regression check passes.

See `workflows/verify.md`, `references/issue-severity.md`, and
`references/project-state.md`.

## Testing

This project's "tests" are **manual verification procedures** (v0.1 scope) in
`tests/verification.md` covering: capability resolution, missing providers,
fallback, optional capability skip, required-capability blocking, explicit
workflow routing, adaptive motion skip, adaptive 3D skip, state resume,
idempotent bootstrap, plus YAML/structural integrity checks — and (v0.1.2)
independent verification, finding origin, reduced-motion verification, build
contract verification, and the remediation/regression loop.

`tests/check_manifests.py` is an executable integrity harness: it parses every
manifest (capabilities, providers, workflows, quality-gates, bootstrap policy),
validates all cross-references, checks provider roles/counts, verifies the
stage-`satisfies` and required-capability coverage rules, validates the
quality-gates manifest, and (v0.1.2) validates the `verify` workflow, the
`verification` capability + stage placement, the verification gates, and the
finding-origin/remediation/regression references. Run it with
`python tests/check_manifests.py`.

## Roadmap

- v0.1 (this): core manifest + SKILL.md orchestration + bootstrap + artifacts +
  resolution + verification.
- v0.2: provider fallback polish, adaptive-motion/3D decision evidence, deeper
  resume, CLI (`doctor`/`sync`/`update`).
- v0.3+: lower-level remote registry, CLI, cross-host wizard, real Claude
  adapter polish, analytics.

## License

Licensed under the MIT License — see `LICENSE`.