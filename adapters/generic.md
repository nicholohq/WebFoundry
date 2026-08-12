# WebFoundry Adapter — Generic (Unknown Host)

> Adapter version: 0.1.2
> Applies to: WebFoundry core 0.1.2 running on a host that is not explicitly
> recognized (not OpenCode, not Claude Code).

WebFoundry's **core is host-agnostic**. The orchestration logic, manifests,
workflows, references, and bootstrap policy are identical on every host;
only the adapter is host-specific. The generic adapter is the **fallback**
used when no host-specific adapter is confirmed, so WebFoundry still works —
with more manual steps — instead of failing.

---

## 1. Purpose

This adapter covers:

- **Skill discovery** when there is no host-native skill mechanism.
- **Provider invocation** when there is no host-native activation path.
- **Bootstrap and verify** (SKILL.md §2, §17) using filesystem operations
  only.

It is the compatibility floor. If a host-specific adapter
(`adapters/opencode.md` or `adapters/claude-code.md`) matches the running
host, prefer it; fall back here only when such an adapter is unconfirmed.

---

## 2. Skill discovery via configured directories

On an unknown host, "installed skills" means **provider directories that
exist and contain an entry file**. Discovery is a plain filesystem scan:

1. Read machine config `~/.webfoundry/config.yaml` for a `skills_dirs`
   list. If absent, use the default `~/.agents/skills/` (matching the
   OpenCode host convention).
2. Add the project-local skills directory `.webfoundry/skills/` if present.
3. For each directory, enumerate all `SKILL.md` files.
4. Read the front-matter `name` from each `SKILL.md` (falling back to the
   directory name when front-matter is missing).
5. Match each name against `manifest/providers.yaml`. A match means the
   provider is installed.

```
discovery.input  : ~/.webfoundry/config.yaml (skills_dirs), defaults below
discovery.scan   : <dir>/*/SKILL.md
discovery.match  : name -> manifest/providers.yaml provider names
discovery.output : { provider: path, installed: true/false }
```

**Fallback when a provider is on disk but not matched:** report it to
`webfoundry doctor` as an unrecognized provider. Do not silently treat an
on-disk skill as a provider — the registry (`providers.yaml`) is the source
of truth for what qualifies.

---

## 3. Provider invocation (manual)

With no native skill tool, invoking a provider is **user- or
orchestrator-driven file reading**:

1. Open the provider's `SKILL.md` (`<skills_dir>/<provider>/SKILL.md`).
2. Follow its instructions for the stage at hand.
3. Write any produced guidance into `.webfoundry/artifacts/` as the stage
   artifact (artifact contract per `references/artifact-contract.md`).

```
provider.invoke: read <provider>/SKILL.md, apply for stage
provider.output: artifact written to .webfoundry/artifacts/
```

This is the same "read the SKILL.md" path the Claude Code adapter uses; the
difference here is there is no host gate that confirms the skill is
"loadable" — you just read it.

Operational rules are unchanged across all adapters:

- One provider per capability resolution (priority order from
  `manifest/capabilities.yaml`).
- Provider guiding only; WebFoundry owns state and artifacts.
- `find-skills` is invoked the same way (read its `SKILL.md`) and is never
  a capability provider.
- If a `SKILL.md` is missing or unreadable, the provider is **not
  installed**; resolve to the next provider or per install policy.

---

## 4. Bootstrap / verify fallback

Bootstrap under the generic adapter runs the same sequence (SKILL.md §2)
with filesystem-only mechanics:

1. **Detect environment** — OS, shell, Node, Git
   (`bootstrap/requirements.yaml`).
2. **Detect host** — every host falls here unless a specific adapter
   matched.
3. **Discover skills** — §2 (directory scan).
4. **Resolve capabilities vs. providers** —
   `manifest/capabilities.yaml` + `manifest/providers.yaml`.
5. **Record capability → provider** — into `.webfoundry/state.yaml`.
6. **Fill gaps** for **required** capabilities:
   - `auto` → use the `find-skills` provider (read its `SKILL.md`, follow
     its install instructions)
   - `ask` (default) → tell the user, offer a manual installation step,
     install per policy
   - `manual` → stop, print exact install instructions
7. **Verify** — re-run discovery + a read-back of each provider's entry
   file (`VERIFY`/`COMMIT` from `bootstrap/policies.yaml`).
8. **Create `.webfoundry/`** — `state.yaml`, `artifacts/`, `decisions/`,
   `lessons/`, `evaluations/`, `logs/`.

Idempotency holds: re-running bootstrap on the generic fallback does not
reinstall already-verified providers.

`webfoundry doctor` and `webfoundry sync` work unchanged: they compare the
declared capability requirements against the on-disk provider registry and
report a pass / warning / error per section 2.

---

## 5. What this adapter assumes

The generic adapter assumes:

- A filesystem with write access in the project (for `.webfoundry/`).
- Read access to the configured skills directory.
- No host-native skill mechanism available — otherwise prefer the
  OpenCode/Claude adapter.

It intentionally avoids assuming:

- Any host-specific skill tool or command.
- Any plugin system; plugin behavior is delegated to host-specific adapters,
  never assumed here.

---

## 6. Limitations

Under the generic adapter, WebFoundry works but is slower and more manual:

- Provider invocation is user-guided (read + follow), so stage handoffs are
  less seamless than with a native `skill` tool.
- Capability gaps that are not caught by directory discovery surface only
  when the resolver runs — the directory scan is the verification of record.
- `3d-web`, `advanced-motion`, `final-polish` capabilities are adaptive and
  use fallback providers, per `providers.yaml` `unavailable`.
- **Verification layer (v0.1.2):** the `verification` capability reuses the
  installed audit-capable providers; browser/Playwright automation (if any) is
  discovered and recorded per run. Without a browser, reduced-motion and
  live-browser checks are `environment_unavailable`, never `passed`. The
  build-contract check runs the command detected from `package.json`
  (typically `npm run build`) through the available shell.

These limitations are acceptable: the generic adapter is the defined
portability floor, not the reference UX.

---

## 7. Result publishing / state

None of this changes the project state contract. Whatever host it runs on:

- Machine config → `~/.webfoundry/`.
- Project state → `<project>/.webfoundry/state.yaml` plus the standard
  subfolders.
- Resume (`SKILL.md §13`) reads the same `state.yaml` regardless of adapter.

---

## 8. References

- `SKILL.md` §2 (bootstrap), §3–4 (workflow + capability resolution), §10
  (independent verification), §17 (doctor/sync/update).
- `manifest/capabilities.yaml`, `manifest/providers.yaml`.
- `bootstrap/requirements.yaml`, `bootstrap/policies.yaml`.
- `workflows/verify.md` (independent verification workflow).
- `adapters/opencode.md`, `adapters/claude-code.md` (host-specific
  supersets).