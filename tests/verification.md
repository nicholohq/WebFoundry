# WebFoundry v0.1.2 — Manual Verification Procedure

Version: 0.1.2 — Manual verification checklist for humans or agents.

## Scope
This procedure verifies that WebFoundry v0.1.2 behaves per its specification
(`SKILL.md`, `manifest/capabilities.yaml`, `manifest/providers.yaml`,
`manifest/workflows.yaml`, `manifest/quality-gates.yaml`,
`bootstrap/policies.yaml`). It covers the core behaviors mandated by the
spec plus YAML structural-integrity sanity checks, the v0.1.1 additions
(per-stage verification, per-stage iteration tracking, provider-selection
rationale, quality-gates manifest, provider role reconciliation), and the
v0.1.2 additions (independent verification, finding origin, reduced-motion
verification, build-contract verification, remediation/regression loop).
This is a MANUAL procedure, not an automated suite. Real skill installs and
real projects may be faked or scaled down as described per test. Each test is
pass/fail and independent: run them in any order, in a scratch directory
outside any real customer repository. Mark each checkbox `[x]` only when the
PASS condition is met.

## Prerequisites
- A scratch working directory (e.g. `C:\Temp\opencode\wf-verify\`) that is NOT
  a real project and contains an empty git repo (`git init`).
- A copy of the WebFoundry package (this repo) available for reads.
- The host agent (OpenCode or Claude Code) with a governed skill mechanism so
  providers can be discovered, selected, and skipped on demand.
- Read access to the provider skills listed in `providers.yaml`
  (`~/.agents/skills/...`) or a controlled fake equivalent.
- The ability to simulate "provider unavailable" (temporarily rename a skill
  directory, or use a host discovery flag), so gaps, fallback, and failure
  paths can be exercised without deleting any real skills.

---

## Test 1 — Capability resolution
**Purpose:** given an installed provider, a workflow stage capability resolves to it.
**Setup:** choose `build`. Ensure `ui-ux-pro-max` (first provider for
`business-understanding`) is installed; leave `hallmark`, `impeccable`,
`landing-page-craft` at their real state.

Steps:
1. Start a `build` request in the scratch: "Build a website for a plumbing business."
2. Allow bootstrap to resolve capabilities.
3. Read the mapping in `.webfoundry/state.yaml` (`provider_selections`) or the bootstrap log.

Expected: `business-understanding` maps to `ui-ux-pro-max`, the highest-priority installed provider for that capability, invoked via the host skill mechanism.

PASS conditions:
- [ ] `business-understanding` resolved to `ui-ux-pro-max`.
- [ ] Resolution stopped at the first installed provider (no fallthrough).
- [ ] Selection recorded in `.webfoundry/state.yaml`.

---

## Test 2 — Missing provider (dependency gap)
**Purpose:** a capability whose provider is not installed is detected as a dependency gap, not silently misrouted.
**Setup:** make `tailwind-css` (top provider for `tailwind`) unavailable by renaming its skill dir for the test, while `ui-ux-pro-max` remains installed as the fallback. Clear `.webfoundry/state.yaml` first.

Steps:
1. Run a `build` workflow in the scratch project.
2. Observe the resolution of `tailwind` (optional for `build`).
3. Restore `tailwind-css` afterward.

Expected: the resolver notes `tailwind-css` is missing, records the gap, then selects `ui-ux-pro-max`. The gap is recorded, not guessed.

PASS conditions:
- [ ] Bootstrap detected `tailwind-css` missing.
- [ ] Gap noted in log/state and the fallback provider selected.
- [ ] No fabricated "installed" claim for the missing provider.

---

## Test 3 — Fallback (priority order)
**Purpose:** preferred provider unavailable → the fallback per the provider order declared in `capabilities.yaml` is selected.
**Setup:** make `motion-design` (priority 1 for `motion`) unavailable; keep `ui-ux-pro-max` (2), `hallmark` (3), `impeccable` (4) installed.

Steps:
1. Run `build`; reach the adaptive `motion` stage.
2. When the justification says motion is warranted, observe the resolution.
3. Restore `motion-design` afterward.

Expected: with `motion-design` gone, `ui-ux-pro-max` (next in order) is selected. The order comes from `capabilities.yaml` data, not orchestration code.

PASS conditions:
- [ ] `motion` resolved to `ui-ux-pro-max` (priority 2), not an arbitrary provider.
- [ ] Re-running yields the same selection (deterministic).
- [ ] Honors the provider order declared in `capabilities.yaml`.

---

## Test 4 — Optional capability missing (stage skipped)
**Purpose:** a missing optional capability must not block the workflow; the stage is marked skipped and the workflow continues.
**Setup:** in `build`, `motion` is `optional_for`. Make ALL motion-capable providers unavailable.

Steps:
1. Run the workflow into the `motion` stage (`required: false`, `adaptive: true`).
2. Expect the resolver to mark the stage skipped (no install).
3. Confirm the workflow proceeds through `accessibility` and completes.

Expected: no hard failure, no install prompt; `motion` records status `skipped` in `.webfoundry/state.yaml`; later stages run normally.

PASS conditions:
- [ ] `motion` stage recorded `skipped` (not failed or stuck).
- [ ] Workflow completed with all other required stages finishing.
- [ ] No install attempt for the optional capability.

---

## Test 5 — Required capability missing (workflow blocks)
**Purpose:** a required capability with no installable provider stops the workflow with a clear explanation rather than pretending success.
**Setup:** in `immersive`, `3d-web` providers are `[scroll-world, ui-ux-pro-max]`. Make both unavailable and force `install: manual` in `bootstrap/policies.yaml`.

Steps:
1. Kick off `immersive` in the scratch project.
2. At the `3d-evaluation` stage, wait for resolution to fail.
3. Read `final-report.md` (or error output).

Expected: hard failure. The workflow stops, names the missing capability, why it is required here, which providers were considered, and the policy that blocked install (`manual`). No "success" is claimed.

PASS conditions:
- [ ] Workflow stopped at the 3D stage (no partial success).
- [ ] Explanation names the capability and the policy blocking install.
- [ ] Failure reported honestly, no stale artifact written.

---

## Test 6 — Explicit audit workflow: no modification
**Purpose:** an explicit AUDIT request performs no-modification work.
**Setup:** create and commit a tracked `index.html` with known contents in the scratch project (note the commit SHA).

Steps:
1. Issue: "Audit this website and don't change anything."
2. Observe `audit` stages run: `web-quality`, `design-critique`, ux, conversion, accessibility, recommendations.
3. Run `git status` / `git diff HEAD` and compare `index.html`.

Expected: no project file changed; findings go into artifacts. `workflows.yaml` marks `audit` with `no_modification: true`.

PASS conditions:
- [ ] `git status` shows no tracked file modifications.
- [ ] Findings land only in `artifacts/audit.md` / `final-report.md`.
- [ ] Audit ran end-to-end without modifying the site.

---

## Test 7 — Adaptive motion: skipped when unjustified
**Purpose:** motion can be skipped when not justified (`references/adaptive-motion.md`).
**Setup:** run a scaled-down `build` for a construction company (conservative, trust-and-safety brand); complete only stages through `motion`.

Steps:
1. Run the justification decision in `references/adaptive-motion.md`.
2. Answer its questions (brand fit, goals, audience, UX benefit, content, performance budget, devices, accessibility, implementation complexity).
3. Record the chosen level.

Expected: decision recorded as `NO MOTION` (or minimal micro-interactions) in state / `motion-spec.md`. Motion is not applied simply because a provider exists.

PASS:
- [ ] Recorded decision is `NO MOTION` or the non-justified equivalent.
- [ ] Decision and reasoning recorded in the project state.
- [ ] No motion code added to output.

---

## Test 8 — Adaptive 3D: "3D is not justified" is valid
**Purpose:** 3D can be skipped when unjustified, and that outcome must be recorded as valid.
**Setup:** in `immersive`, reach `3d-evaluation` (capability `3d-web`) with a brief that does not justify 3D (e.g. a content-heavy consulting firm).

Steps:
1. Run the 3D justification decision (`references/adaptive-motion.md` covers it).
2. Record the conclusion.

Expected: the conclusion **3D is not justified** is recorded explicitly as a valid outcome; work proceeds on the non-3D path without muting the decision.

PASS conditions:
- [ ] Decision recorded as "3D is not justified".
- [ ] Non-3D path recorded in state as valid.
- [ ] No 3D/WebGL work attempted.

---

## Test 9 — State resume
**Purpose:** an interrupted workflow resumes from the recorded state in `.webfoundry/state.yaml`.
**Setup:** complete `discovery` and `strategy` of a `build`, then interrupt (hard stop) at `visual-direction`. State matches SKILL.md §13's schema.

Steps:
1. Issue "Continue WebFoundry".
2. On startup read `.webfoundry/state.yaml`; resume the first stage not `complete` using its stored artifact.
3. Confirm earlier stages are not redone.

Expected: resume begins at `visual-direction`; `discovery` and `strategy` stay `complete`.

PASS conditions:
- [ ] Resumed exactly at the first non-`complete` stage.
- [ ] Completed stages unchanged, no work redone.
- [ ] `iteration_count` / `provider_selections` preserved.

---

## Test 11 — Independent verification finds stale state (v0.1.2)
**Purpose:** the verification layer catches a defect that requirement-conformance
polish can miss — visible content out of sync with hidden/state.
**Setup:** in the scratch, complete a minimal `build`. Then (before verification)
introduce a stale-state defect by hand: e.g. the mobile menu toggle updates state
but the header's `aria-expanded` stays `false` while the panel is open, or a
button shows `loading` state after the async call resolved.
**Tip:** name or flag the injected defect in `.webfoundry/state.yaml` so it is
clearly attributable, then run the verification stage.

Steps:
1. Reach the `verification` stage of `build` (or run the `verify` workflow).
2. Let the verification layer inspect visible-vs-hidden state on state
   transitions (`workflows/verify.md` state stage, `references/project-state.md`
   `webfoundry.verification`).

Expected: the stale visible/hidden state is recorded as a **finding** with a
`verification` origin; the check does not report `passed`. Severity is assigned
(P0–P3) and preserved.

PASS conditions:
- [ ] Stale-state defect detected; no `passed` claimed for the affected check.
- [ ] Finding recorded with origin `verification` and a P0–P3 severity.
- [ ] Finding visible in `.webfoundry/state.yaml` `findings` (and
      `verification-report.md` artifact).

---

## Test 12 — Reduced-motion verification (v0.1.2)
**Purpose:** animated elements are verified under `prefers-reduced-motion: reduce`,
and no browser means `environment_unavailable`, never `passed`.
**Setup A (Playwright available):** a `build` that produced CSS/JS motion
(hover reveal, scroll transition, autoplay marquee) has passed polish.

Steps:
1. Run the reduced-motion checks in `workflows/verify.md`.
2. Confirm: load → normal-motion checks → emulate
   `prefers-reduced-motion: reduce` → inspect animated elements for removed
   spatial transforms, visible content, usable controls, preserved normal motion.

Expected: with reduced motion the transform-based reveal is off, content is
visible, controls usable; normal-motion behavior is preserved for the
non-reduced session. Outcome recorded per check.

PASS conditions:
- [ ] `prefers-reduced-motion: reduce` emulated during the inspection.
- [ ] Spatial-transform reveal removed under reduce; content visible; controls usable.
- [ ] Normal-motion path still present when reduce is off.
- [ ] No hardcoded `.reveal`/`!important` bodge used to fake compliance.

**Setup B (no browser):** run the same checks with Playwright unavailable.

Steps:
1. Run reduced-motion checks without a browser.

Expected: every reduced-motion check records `environment_unavailable`, none
records `passed`.

PASS conditions:
- [ ] All reduced-motion checks `environment_unavailable` (never `passed`).
- [ ] State/artifact notes the environment gap honestly.

---

## Test 13 — Real build-contract verification (v0.1.2)
**Purpose:** the developer-facing build command (from `package.json`) is what gets
executed, not a substituted underlying tool.
**Setup:** the scratch project has a `package.json` with `"scripts": {"build": "…"}`
whose underlying tool is, say, Vite. Set a distinctive marker that only the real
`npm run build` produces (or that `vite build` alone would miss).

Steps:
1. Run the build-contract check in `workflows/verify.md`.
2. Confirm the executed command is the `package.json` script (typically
   `npm run build`), not a hardcoded `vite build` / `npx tsc` substitution.

Expected: outcome `passed` uses the detected script; the marker exists. Without a
`build` script the check is `skipped`; if the script cannot be executed the check
is `environment_unavailable`; a failing build is `failed`.

PASS conditions:
- [ ] Executed command is the `package.json` script, evidenced in the artifact.
- [ ] Marker from the real build command present; `passed` justified.
- [ ] `skipped` / `environment_unavailable` / `failed` used correctly, never a
      misleading `passed`.

---

## Test 14 — Finding origin preserved; severity never replaced (v0.1.2)
**Purpose:** every finding carries an origin (`planned`, `implementation`, or
`verification`) and keeps its severity.
**Setup:** run a `build` where one requirement from the approved spec has a
deliberate mismatch (origin `planned`), one defect is introduced during
implementation (origin `implementation`), and one is found by the verification
layer (origin `verification`). Tag each in `.webfoundry/state.yaml` findings for
attribution.

Steps:
1. Complete the workflow through verification.
2. Inspect `.webfoundry/state.yaml` `findings` and `verification-report.md`.

Expected: each finding lists `origin` and a P0–P3 `severity`; the two are kept
distinct — origin never replaces or downgrades severity.

PASS conditions:
- [ ] All three origins (`planned`, `implementation`, `verification`) present and correct.
- [ ] Each finding keeps its P0–P3 severity regardless of origin.
- [ ] Schema matches `references/issue-severity.md` + `references/project-state.md`.

---

## Test 15 — Remediation & regression loop (v0.1.2)
**Purpose:** a verification finding is fixed with the smallest targeted change and
its regression check passes before the finding closes.
**Setup:** reuse the stale-state defect from Test 11 (origin `verification`,
severity P1). Record a remediation plan in `.webfoundry/state.yaml`.

Steps:
1. Run remediation: smallest fix that preserves the approved requirement,
   business rule, visual direction, and scope (do NOT redesign).
2. Run targeted regression for the finding.
3. Re-run the relevant verification check.

Expected: remediation plan recorded; the fix is targeted (diff shows only the
defect, not a redesign); regression passes; the finding resolves with
`status: resolved` and `regression.status: passed` — with
`regression.result` recorded — per the canonical schema in
`references/project-state.md`. P0/P1 findings take precedence over unrelated
polish.

PASS conditions:
- [ ] Remediation plan recorded before the fix.
- [ ] Diff is minimal and scoped to the defect (no redesign).
- [ ] Targeted regression passed; finding `status: resolved` with
      `regression.status: passed` and `regression.result` recorded.
- [ ] No new regressions introduced by the fix.

---

## Test 10 — Idempotent bootstrap
**Goal:** re-running setup does not reinstall already-installed providers.
**Setup:** after first bootstrap of the scratch (all providers installed + verified, `.webfoundry/` created), immediately re-run it.

Steps:
1. Run bootstrap twice in a row.
2. Observe run two: any install/reinstall attempted?

Expected: run two installs nothing; already installed and verified providers are detected via host skill discovery and the provider registry check (per `bootstrap/policies.yaml` idempotency).

PASS:
- [ ] No providers reinstalled on bootstrap run two.
- [ ] No hidden remote scripts or unrelated deps touched.
- [ ] State/verification files not duplicated or corrupted.

---

## Structure / YAML integrity sanity checks
Run these with read/grep tools against the manifest files. A failing check is a manifest defect: fix the data files, not the orchestrator.

- [ ] **Workflow refs** — every workflow named in `required_for:` / `optional_for:` of `capabilities.yaml` exists as a workflow id in `workflows.yaml` (`build`, `redesign`, `audit`, `polish`, `landing-page`, `immersive`, `verify`).
- [ ] **Stage capabilities** — every stage `capability:` in `workflows.yaml` matches a capability key in `capabilities.yaml` (including `immersive`'s `extends: build` + `additional_stages`).
- [ ] **Provider refs** — each name under a capability's `providers:` exists as a provider key in `providers.yaml`.
- [ ] **No fabricated providers** — `providers.yaml` declares only real installed skills under `~/.agents/skills` or explicit `unavailable:` entries; no undeclared names leak into provider lists.
- [ ] **Provider roles & counts (v0.1.1)** — every provider entry has `role: capability-provider` or `role: meta-provider`; there are exactly 12 capability providers (each with ≥ 1 capability) and 1 meta-provider (`find-skills`, `capabilities: []`); 13 registry entries total. No capability's `providers:` list references a meta-provider.
- [ ] **Directional claims** — every capability has at least one listed installed provider; a provider may advertise more capabilities than a `providers:` list needs (valid, not an error).
- [ ] **Required vs optional** — every `required: true` stage maps to a capability `required_for` that workflow; stages with `required: false` map to `optional_for` (or none). No required stage whose capability is only optional.
- [ ] **Required capability coverage (v0.1.1)** — for every workflow, each capability in its `required_for` set is covered either by a stage's `capability:` or by a stage's `satisfies:` (build/redesign/landing-page carry `responsive-design` on their design + implementation stages; `polish` has a dedicated `responsive-polish` stage).
- [ ] **Stage `satisfies` refs (v0.1.1)** — every name in any stage's `satisfies:` list is a real capability key in `capabilities.yaml`.
- [ ] **Quality gates manifest (v0.1.1)** — `manifest/quality-gates.yaml` defines six categories (accessibility, responsive, semantic/structural, performance/quality, UX/conversion, visual), every gate has unique `id` + `name` + `description`, and every `minimum_bar`/`extended_set` id resolves to a defined gate.
- [ ] **State schema (v0.1.1)** — scratch `.webfoundry/state.yaml` matches `references/project-state.md`: `webfoundry.version`, `.workflow`, `.profile`, `.status`, `.current_stage`, `.stages` (each with `status`, optional `artifact`, `verification`, `iteration_count`), `.iteration_count`, `.provider_selections` (structured: `selected`, `reason`, `alternatives`, `override`, `override_reason`), `.environment`.
- [ ] **Verification workflow (v0.1.2)** — `workflows/verify.md` exists; `workflows.yaml` defines `verify` with stages `context`, `state-transition`, `edge-case`, `reduced-motion`, `responsive`, `build-contract`, `regression`, `report`, all mapping to real capabilities or `satisfies`, and it is `standalone`/not required for any other workflow.
- [ ] **Verification capability (v0.1.2)** — `capabilities.yaml` defines `verification` with priority-ordered providers drawn only from the installed audit-capable set (`web-quality-audit`, `impeccable`, `ui-ux-pro-max`, `hallmark`); provider inventory is still 12 + 1 meta = 13.
- [ ] **Verification stage placement (v0.1.2)** — `build`, `redesign`, `landing-page`, and `polish` each have a `verification` stage (`capability: verification`) after polish/quality; `immersive` inherits via `extends: build`; `audit` has NO `verification` stage (already verification-oriented).
- [ ] **Verification gates (v0.1.2)** — `quality-gates.yaml` defines the `verification` category with six evidence-backed gates (state integrity, transition/invariant integrity, reduced-motion, build contract, regression integrity, environment-aware verification); the `minimum_bar` is unchanged (not inflated); every id resolves.
- [ ] **Finding origin (v0.1.2)** — `.webfoundry/state.yaml` `findings` entries carry `severity` (P0–P3), `origin` (`planned` / `implementation` / `verification`), `status`, remediation plan fields, and regression status/result per `references/project-state.md`; `references/issue-severity.md` documents origin.
- [ ] **Remediation/regression refs (v0.1.2)** — `workflows/verify.md`, `references/project-state.md`, and the four producing workflow guides all reference the finding → remediation → regression → close loop; regression outcome is recorded before a finding closes.

### Verification semantics checks (v0.1.1)
- [ ] **environment_unavailable, never passed** — a stage whose check could not run because an environment dependency is missing (no headless browser, no Lighthouse, no axe CLI, no live server) records `verification.status: environment_unavailable` — never `passed`.
- [ ] **Per-stage iteration attribution** — after a backward-iteration fix, the affected stage(s) carry a higher `iteration_count` than stages that completed first-pass; the global `iteration_count` reflects total rework.
- [ ] **Provider rationale recorded** — `provider_selections` entries include `selected` and `reason`; when the orchestrator overrides a top-ordered or provider-recommended choice (e.g. off-brand default palette), `override` and `override_reason` are populated.

---

## Sign-off
All fifteen behavioral tests and all structural checks must PASS.
- [ ] PASS — all fifteen behavioral tests.
- [ ] PASS — all structural checks (incl. v0.1.1 + v0.1.2 additions).
- [ ] PASS — `python tests/check_manifests.py` exits 0.

Verified by (name/agent): ____________________
Date (YYYY-MM-DD): ____________________
WebFoundry version tested: 0.1.2
Host adapters tested (OpenCode / Claude Code / Generic): ____________________
Environment (OS, shell, Node, Git): ____________________

Remarks (failures, deviations, unreliable tests):
______________________________________________________________________

Signing confirms every test produced its stated outcome; any outstanding failure must be listed above and the sheet marked FAILED.