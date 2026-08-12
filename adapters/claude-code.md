# WebFoundry Adapter — Claude Code

> Adapter version: 0.1.2
> Applies to: WebFoundry core 0.1.2 running inside a Claude Code host.

WebFoundry's **core is host-agnostic**. All orchestration logic, manifests,
workflows, references, and bootstrap policy live unchanged across hosts.
Only the **adapter** documented here is Claude Code-specific: it describes how
the core discovers and invokes provider skills through Claude Code's model of
skills, plugins, and project conventions. This adapter is written to remain
**compatible** with Claude Code wherever Claude Code's own documentation and
behavior permit; where behavior is not confirmed, that is marked explicitly
rather than assumed.

> **Status note:** this host is currently configured for **OpenCode**
> (`adapters/opencode.md`). The Claude Code adapter is the compatibility
> specification for running WebFoundry under Claude Code. It documents the
> intended mapping and the uncertainties that must be verified before first
> use. Nothing here is asserted as confirmed against a Claude Code install
> unless it is sourced from documented behavior.

---

## 1. Claude Code's skill model

Claude Code organizes instruction packages as **skills**: a directory or
document that holds reusable instructions which can be applied on demand.
The canonical pattern is a skill directory whose entry point is a `SKILL.md`
file containing the skill's purpose and instructions.

This is significant for WebFoundry because its entire provider model
(`manifest/providers.yaml`) is built around `SKILL.md`-entry skills. The
provider registry's `source.path` / `source.entry` fields map directly to
this convention, so a provider that is a directory + `SKILL.md` is
**portable across hosts with no provider-side change**.

### Key operating model points

- A skill in Claude Code is loaded as **contextual instruction**, not a
  monolithic executable. WebFoundry does not require a
  skill to be "executed" as code; it requires that the provider's guidance
  become available in-context for the workflow stage.
- Skills may be **project-level** (checked into the repo, often under
  `.claude/skills/` or similar) or **user-level** (installed in the user
  profile directory). WebFoundry's skill discovery must look in both places
  and record the resolved absolute path per provider.

## 2. Provider discovery on Claude Code

Claude Code discovers skills through **host-level skill metadata** — a file
`SKILL.md` front-matter `name` field declares the skill's canonical name,
and a `description` declares when to use it. WebFoundry bootstrap
matches exactly this metadata shape.

Discovery is **declarative and the adapter does not depend on unpublished
host internals** where possible:

1. Locate the user/global skill directory (the canonical home is the user's
   `.claude` profile directory) and the project skill directory
   (under the project's `.claude` folder) for skills.
2. Enumerate all `SKILL.md` files in those trees.
3. For each, read the front-matter `name` and `description`.
4. Match `name` against `manifest/providers.yaml` provider names. A match
   for `web-visual-direction`, `hallmark`, `ui-ux-pro-max`, etc. means that
   provider is installed on this host.
5. Record `(provider name, absolute SKILL.md path)` into the WebFoundry
   provider registry resolution, exactly as OpenCode's `~/.agents/skills/`
   scanning does.

> In practice the provider set on the OpenCode host is the same skills on the
> same machine: if the same `~/.agents/skills/` tree is reachable from a
> Claude Code session, discovery reports all 13 verified provider registry
> entries (12 capability providers + 1 meta-provider `find-skills`).

### Capabilities that rely on a skill being loadable vs present

A subtlety: WebFoundry distinguishes **available** (file exists) from
**loadable** (the host can actually inject `SKILL.md` into context). If
Claude Code cannot load a discovered skill (gated by host allow-listing,
missing metadata, or unsupported front-matter), the provider is treated as
**unavailable** and the capability resolver moves to the next provider in
priority order — never deadlocks.

## 3. Provider invocation

The current WebFoundry reference for Claude Code invocation is:

> **Claude Code reads the provider's `SKILL.md`.** (SKILL.md §4.)

That is: after resolution, WebFoundry instructs the session to read the
provider's `SKILL.md` file and follow it for the stage. This is the
**generic invocation path** and it is the portable default — it works with
no Claude Code-specific extension.

If Claude Code's plugin system (below) offers a more structured activation
mechanism, WebFoundry may use it **only** when it is equivalent to reading
the `SKILL.md` (i.e., it must not alter the provider's declared semantics).
When in doubt, fall back to "read the SKILL.md file" — that is the
compatibility floor.

> This section is intentionally marked **uncertain**: the exact mechanism by
> which Claude Code activation of a skill happens (native skill command vs.
> plain file read) is host-version dependent and has to be verified on the
> target install before importing a Claude Code-specific invocation into the
> adapter.

## 4. Plugin support and compatibility

Claude Code supports **plugins**, which package skills and other assets for
installation as a unit. WebFoundry must remain compatible with this model:

- A provider installed as a plugin must be discoverable by the same
  `SKILL.md` metadata scan.
- `manifest/providers.yaml` entries do not encode plugin IDs — they encode
  a **path and entry file**. Resolution stays the same whether the skill
  arrived via plugin, package manager, or a copy into the skills
  tree.
- The WebCore's own package (the `webfoundry` master skill) can itself be
  installed as a single skill directory; a plugin is one optional packaging
  form, not a requirement.

## 5. Per-project conventions

Claude Code honors per-project instruction/config files (like `CLAUDE.md`)
and project-local skill folders. WebFoundry's rules for coexistence:

- Do **not** modify the host's per-project instruction files without asking;
  WebFoundry state lives in `.webfoundry/` and machine config in
  `~/.webfoundry/`.
- Prefer project-level skill discovery for provider resolution, then fall
  back to user-level. If both define the same provider name, project-level
  wins (it is closer to the work).
- Session permissions: WebFoundry only needs read access to provider
  `SKILL.md` files plus write access to `.webfoundry/` and (per install
  policy) the provider install target. It never needs blanket
  host permissions.

## 6. First-run bootstrap over Claude Code

Bootstrap steps (SKILL.md §2) under Claude Code look like:

1. Detect environment (OS, shell, Node, Git) — `bootstrap/requirements.yaml`.
2. Detect host — presence of Claude Code conventions (`.claude/` detection,
   plugin config, etc.).
3. Discover installed skills — via §2. Project + user trees.
4. Resolve capabilities vs. providers —
   `manifest/capabilities.yaml` + `manifest/providers.yaml`.
5. Record capability → provider mapping — `.webfoundry/state.yaml`.
6. Fill gaps for required capabilities:
   - `auto` → invoke `find-skills` (bootstrap-policy per `policies.yaml`)
   - `ask` (default) → tell the user, offer installation
   - `manual` → stop and print exact instructions
7. Verify installations (a read-back of the installed provider's frontmatter
   and file presence) before `COMMIT`.
8. Create `.webfoundry/` with the standard folders.

## 7. Uncertainties / not-yet-verified items

Marked explicitly rather than assumed:

- The precise command or API a Claude Code native invocation would use to
  activate a skill beyond reading `SKILL.md`.
- The canonical user-level skills directory name/path — expected
  `~/.claude/skills/` on the basis of the `~/.agents/skills/` pattern, but
  verify, and fall back to scanning configured directories.
- Whether plugins affect front-matter discovery (i.e., whether a title
  differs from `name` in front matter is treated intolerant).
- Whether host-level permissions gates block provider `SKILL.md` reads.
- **Verification layer (v0.1.2):** whether the host exposes browser/Playwright
  automation for the reduced-motion and live-browser checks is
  environment-dependent and recorded per run; when unavailable those checks are
  `environment_unavailable`, never `passed`. The build-contract check
  (`npm run build`) runs through the normal shell, not the skill mechanism.

Where any of these blocks completion, the generic adapter defines the
compatibility floor.

## 8. Compatibility contract (rule summary)

For WebFoundry to remain compatible with Claude Code:

1. Never depend on Claude-Code-specific invocation in the core. Invocation
   is adapter-owned.
2. Provider manifests stay declarative (paths + names); no host IDs.
3. When a native mechanism is unclear, read the `SKILL.md` (portable).
4. Flag, never fake: an unverified mechanism is a gap, not a reason to alter
   the manifest or fabricate protocol details.
5. Fall back to `adapters/generic.md` when no host skill mechanism is
   available, and say so to the user.

## 9. References

- `SKILL.md` §2 (bootstrap), §3–4 (workflow + capability resolution), §10
  (independent verification).
- `manifest/capabilities.yaml`, `manifest/providers.yaml`.
- `bootstrap/requirements.yaml`, `bootstrap/policies.yaml`.
- `workflows/verify.md` (independent verification workflow).
- `adapters/opencode.md` (known-good host config reuse).
- `adapters/generic.md` (portable fallback).