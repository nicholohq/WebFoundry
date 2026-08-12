# WebFoundry Adapter — OpenCode

> Adapter version: 0.1.2
> Applies to: WebFoundry core 0.1.2 running inside an OpenCode host.

WebFoundry's **core is host-agnostic**. All orchestration logic, manifests,
workflows, references, and bootstrap policy live unchanged across hosts.
Only the **adapter** documented here is OpenCode-specific: it describes how
the core discovers and invokes provider skills through OpenCode's host
mechanisms. Changing hosts means swapping adapters, not rewriting WebFoundry.

---

## 1. Purpose of this adapter

OpenCode is a terminal-based AI coding agent. On this host, WebFoundry needs
three things from the platform:

1. **Skill discovery** — enumerate the provider skills that are installed so
   capability resolution (`manifest/capabilities.yaml` +
   `manifest/providers.yaml`) can make deterministic, priority-ordered
   selections.
2. **Provider invocation** — actually hand a workflow stage to a provider
   skill and get its output as an artifact.
3. **Environment conventions** — honor OpenCode's project-level conventions so
   WebFoundry behaves predictably inside an interactive session.

## 2. Skill discovery on OpenCode

OpenCode exposes a **skill discovery mechanism** — a host-level facility that
scans configured skill directories and returns the installed skills, their
names, and their entry points.

On this machine the confirmed skills directory is:

```
~/.agents/skills/
```

Each WebFoundry provider is a directory under that path whose entry file is
`SKILL.md`, consistent with the `source` entries in
`manifest/providers.yaml` (e.g. `~/.agents/skills/web-visual-direction`).

The 13 provider registry entries confirmed installed at `~/.agents/skills/`
on this host — **12 capability providers** plus **1 meta-provider**
(`find-skills`, used by bootstrap only, no declared capabilities):

| Provider | Role | Entry |
|---|---|---|
| `web-visual-direction` | capability-provider | `~/.agents/skills/web-visual-direction/SKILL.md` |
| `frontend-design` | capability-provider | `~/.agents/skills/frontend-design/SKILL.md` |
| `ui-ux-pro-max` | capability-provider | `~/.agents/skills/ui-ux-pro-max/SKILL.md` |
| `motion-design` | capability-provider | `~/.agents/skills/motion-design/SKILL.md` |
| `scroll-world` | capability-provider | `~/.agents/skills/scroll-world/SKILL.md` |
| `responsive-design` | capability-provider | `~/.agents/skills/responsive-design/SKILL.md` |
| `tailwind-css` | capability-provider | `~/.agents/skills/tailwind-css/SKILL.md` |
| `accessibility` | capability-provider | `~/.agents/skills/accessibility/SKILL.md` |
| `web-quality-audit` | capability-provider | `~/.agents/skills/web-quality-audit/SKILL.md` |
| `hallmark` | capability-provider | `~/.agents/skills/hallmark/SKILL.md` |
| `impeccable` | capability-provider | `~/.agents/skills/impeccable/SKILL.md` |
| `landing-page-craft` | capability-provider | `~/.agents/skills/landing-page-craft/SKILL.md` |
| `find-skills` | meta-provider | `~/.agents/skills/find-skills/SKILL.md` |

Count reconciliation: 13 registry entries = 12 capability providers + 1
meta-provider (`find-skills`, `capabilities: []`). "13 providers" (registry)
and "12 provider skills" (capability providers) are both correct counts of
the same inventory; see `manifest/providers.yaml`.

**Bootstrap step 3** ("Discover installed skills using the host's skill
mechanism") is implemented on OpenCode by enumerating the directories above
and matching each installed skill against `manifest/providers.yaml`. Skills
that appear on disk but are not in the provider registry are reported to
`webfoundry doctor` and treated as undiscovered providers, never as implicit
capability satisfiers.

The mechanics of the host-level discovery command (exact output schema,
metadata parsing) are an OpenCode platform detail. **Where these specifics
are not required for correct operation, WebFoundry does not depend on them** —
it only requires that discovery returns a set of `(skill name, path,
entry file)` records. If the current OpenCode version exposes no machine-
readable discovery output, fall back to the generic path-scan described here
(same result: enumerate `~/.agents/skills/*/SKILL.md`).

---

## 3. Provider invocation over OpenCode

Providers are invoked through OpenCode's **`skill` tool**.

When the orchestrator has resolved a workflow stage's capability to a
provider (SKILL.md §4), it invokes that provider via the `skill` tool with
the provider name. OpenCode loads the provider's `SKILL.md` and makes its
instructions available in-context, which is how WebFoundry routes work
through the specialist skill.

Rules that govern invocation on this host:

- **One provider per capability resolution.** WebFoundry never stacks provider
  skills implicitly. Capability resolution is priority-ordered and
  deterministic (data in `manifest/capabilities.yaml`, never code).
- **Providers are read-only instructors.** WebFoundry owns the workflow,
  the state, and the artifacts. The provider contributes its expert
  direction; WebFoundry writes results into `.webfoundry/artifacts/`.
- **`find-skills`** is invoked the same way but is a meta-provider: it has no
  declared capabilities (`capabilities: []` in `providers.yaml`) and is used
  only by bootstrap to fill capability gaps per `bootstrap/policies.yaml`.
- Retry/rollback rules follow the policy transaction — 
  `CHECK → PLAN → INSTALL → VERIFY → COMMIT`.

If the OpenCode `skill` tool reports that a provider name is unknown, treat it
as **not installed**: the capability resolver moves to the next priority
provider, and if the capability is required, bootstrap activation rules
(`install: auto | ask | manual`) apply.

---

## 4. Per-project keyboard and tool conventions

OpenCode is a terminal agent with interactive keybindings, slash commands,
and per-project configuration (e.g. project-level prompt/instruction files).
WebFoundry can tolerate these either way:

- **Interactive mode** — the user drives the session. WebFoundry answers
   through normal replies, asks human checkpoints (SKILL.md §14), and writes
  artifacts to disk.
- **Non-interactive / headless** — key bindings are irrelevant. WebFoundry
  still works from the same resolution and state logic, because it never
  depends on human key input; it depends on the skills and the filesystem.

The exact key-binding set, slash-command list, and project-config locations
are **OpenCode version-specific details** and this adapter does not enumerate
them. General best practice regardless of bindings:

1. Prefer a fresh terminal/session per `webfoundry doctor` or workflow run,
   so a dirty session can't skew discovery.
2. Keep provider edits inside the project directory and outside `.webfoundry/`
   so host tooling doesn't touch WebFoundry state.
3. If the host's auto-command confirmation interrupts provider invocations,
   accept only commands OpenCode presents for declared WebFoundry/ provider
   operations — never grant blanket confirmations for unknown remote scripts
   (`bootstrap/policies.yaml` `must_not` list).

---

## 5. First-run bootstrap over OpenCode

When `.webfoundry/state.yaml` does not yet exist in the project, run the
bootstrap sequence once (SKILL.md §2). On OpenCode the steps map directly:

1. **Detect environment** — OS, shell, Node, Git. Floors in
   `bootstrap/requirements.yaml` (Node ≥18, npm ≥9, Git ≥2.30).
2. **Detect host** — identify OpenCode via the presence of the `skill` tool
   and the expected skills directory layout.
3. **Discover installed skills** — via §2 above.
4. **Resolve capabilities vs. providers** — 
   `manifest/capabilities.yaml` + `manifest/providers.yaml`.
5. **Record capability → provider mapping** — written to
   `.webfoundry/state.yaml`.
6. **Fill gaps** — if a **required** capability has no installed provider:
   - `install: auto` → invoke the `find-skills` provider (install on this host)
   - `install: ask` (default) → tell the user, offer installation
   - `manual` → stop and explain exactly what to install
7. **Verify installations** — post-install verification must pass
   (`doctor`-style re-check) before a provider is committed
   (`policies.yaml` `VERIFY`/`COMMIT`).
8. **Create `.webfoundry/`** — with `state.yaml`, `artifacts/`, `decisions/`,
   `lessons/`, `evaluations/`, `logs/`.

Bootstrap is idempotent: re-running on OpenCode only upgrades state that is
missing, never reinstalls already-verified providers.

---

## 6. Confirmed environment notes

Recorded during bootstrap for this known-good OpenCode install:

- OpenCode is configured with the **Superpowers plugin** sourced from
  `git+https://github.com/obra/superpowers.git`.
- **13 provider registry entries** are installed pre-bootstrap at
  `~/.agents/skills/` — 12 capability providers (web-visual-direction,
  frontend-design, ui-ux-pro-max, motion-design, scroll-world,
  responsive-design, tailwind-css, accessibility, web-quality-audit, hallmark,
  impeccable, landing-page-craft) plus 1 meta-provider (find-skills).
- All 13 match the provider registry `providers.yaml` entries and are
  `trust: verified`.
- Capabilities with no dedicated provider on this machine follow the
  `unavailable` section of `providers.yaml`: `advanced-motion`,
  `3d-web`, `final-polish` are satisfied via fallback providers and remain
  adaptive (SKILL.md §6).
- **Verification (v0.1.2):** the `verification` capability reuses the four
  audit-capable providers above (`web-quality-audit`, `impeccable`,
  `ui-ux-pro-max`, `hallmark`) — no new skill is required. Browser/Playwright
  availability is detected and recorded per verification run; reduced-motion
  emulation and live-browser checks are `environment_unavailable` (never
  `passed`) when the browser is absent. The developer-facing build contract is
  executed via the command detected from `package.json` (typically
  `npm run build`).

These notes are observations of a particular install, **not guarantees**
that apply to every OpenCode configuration. Persistence / re-discovery is
routine: at any time `webfoundry doctor` and `webfoundry sync` re-check the
machine against the declared capability requirements.

---

## 7. Uncertainties and undocumented OpenCode behavior

Some host-side specifics are intentionally left to OpenCode's own
documentation:

- Exact `skill` tool invocation parameters vs. WebFoundry naming.
- How the host surfaces `SKILL.md` metadata beyond the `skill` loading
  (not needed by core).
- Key-binding / slash-command inventory (per §4).

In each case the instruction is explicit in this adapter: do NOT risk guessing.
Prefer the generic adapter or declare the unknown specifically, and never
treat an uncertainty as verified.

## 8. Fallback behavior

If the expected OpenCode host machinery is unconfirmed or unavailable (e.g.
skills are not discoverable through the host mechanism and no manually
configured provider path exists), WebFoundry degenerates to the
**generic adapter** (`adapters/generic.md`). The same project state and
artifacts still work; only discovery and invocation become user-guided.

---

## 9. References

- `SKILL.md` §2 (bootstrap), §3–4 (workflow + capability resolution), §10
  (independent verification).
- `manifest/capabilities.yaml` (capability → provider priority lists).
- `manifest/providers.yaml` (verified provider registry on this host).
- `bootstrap/requirements.yaml` (environment floors).
- `bootstrap/policies.yaml` (install/trust/transaction policy).
- `workflows/verify.md` (independent verification workflow).
- `adapters/generic.md` (host-agnostic fallback).