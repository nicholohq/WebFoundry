import sys
import yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

errors = []
warnings = []


def report(ok, msg):
    tag = "OK " if ok else "FAIL"
    print(f"[{tag}] {msg}")
    if not ok:
        errors.append(msg)


def load(p):
    with open(ROOT / p, encoding="utf-8") as f:
        return yaml.safe_load(f)


print("=== YAML parse ===")
caps = load("manifest/capabilities.yaml")["capabilities"]
provs = load("manifest/providers.yaml")["providers"]
wf = load("manifest/workflows.yaml")
workflows = wf["workflows"]
profiles = wf.get("profiles", {})
qg = load("manifest/quality-gates.yaml")
reqs = load("bootstrap/requirements.yaml")
policies = load("bootstrap/policies.yaml")
report(isinstance(caps, dict) and len(caps) == 15, f"capabilities.yaml: {len(caps)} capabilities")
report(isinstance(provs, dict), f"providers.yaml: {len(provs)} providers")
report(isinstance(workflows, dict) and len(workflows) == 7, f"workflows.yaml: {len(workflows)} workflows")
report(isinstance(qg, dict) and "quality_gates" in qg, "quality-gates.yaml parsed")
report(True, "requirements.yaml + policies.yaml parsed")

cap_names = set(caps)
prov_names = set(provs)
wf_names = {"build", "redesign", "audit", "polish", "landing-page", "immersive", "verify"}

print()
print("=== Provider registry roles ===")
cap_providers = []
meta_providers = []
for pname, p in provs.items():
    role = p.get("role")
    pcap = p.get("capabilities", [])
    if role == "meta-provider":
        meta_providers.append(pname)
        report(pcap == [], f"meta-provider '{pname}' advertises zero capabilities")
    elif role == "capability-provider":
        cap_providers.append(pname)
        report(len(pcap) > 0, f"capability-provider '{pname}' advertises >= 1 capability")
    else:
        report(False, f"provider '{pname}' has role '{(role or '<missing>')}' (must be capability-provider or meta-provider)")
report(len(cap_providers) == 12, f"capability providers: {len(cap_providers)} (expected 12)")
report(len(meta_providers) == 1 and meta_providers == ["find-skills"],
       f"meta providers: {len(meta_providers)} (expected 1: find-skills)")
report(len(provs) == 13, f"total registry entries: {len(provs)} (13 = 12 capability + 1 meta)")

print()
print("=== Capability -> provider references ===")
for cname, c in caps.items():
    plist = c.get("providers", [])
    for p in plist:
        report(p in prov_names, f"cap '{cname}' references provider '{p}'")
        if p in prov_names and provs[p].get("role") == "meta-provider":
            report(False, f"cap '{cname}' references meta-provider '{p}' (meta-providers must not satisfy capabilities)")

print("\n=== Capability -> workflow references (required_for / optional_for) ===")
for cname, c in caps.items():
    for w in c.get("required_for", []) + c.get("optional_for", []):
        report(w in wf_names, f"cap '{cname}' references workflow '{w}'")

print("\n=== Workflow -> capability references ===")
for wname, w in workflows.items():
    stages = w.get("stages", [])
    for s in stages:
        cap = s.get("capability")
        report(cap in caps, f"workflow '{wname}' stage '{s.get('id')}' uses capability '{cap}'")
        if "artifact" in s:
            report(True, f"  stage artifact: {s['artifact']}")
    for s in w.get("additional_stages", []):
        cap = s.get("capability")
        report(cap in caps, f"workflow '{wname}' addl-stage '{s.get('id')}' uses capability '{cap}'")

print("\n=== Stage satisfies references ===")
for wname, w in workflows.items():
    for s in w.get("stages", []) + w.get("additional_stages", []):
        for sat in s.get("satisfies", []):
            report(sat in caps, f"workflow '{wname}' stage '{s.get('id')}' satisfies capability '{sat}'")

print("\n=== Required capability coverage per workflow ===")
for wname, w in workflows.items():
    base = w
    effective_stages = list(w.get("stages", [])) + list(w.get("additional_stages", []))
    if w.get("extends"):
        base = workflows.get(w["extends"])
        if base:
            effective_stages = list(base.get("stages", [])) + list(w.get("stages", [])) + list(w.get("additional_stages", []))
    covered = set()
    for s in effective_stages:
        if s.get("capability"):
            covered.add(s["capability"])
        covered.update(s.get("satisfies", []))
    for cname, c in caps.items():
        if wname in c.get("required_for", []):
            report(cname in covered,
                   f"workflow '{wname}' required capability '{cname}' covered (stage capability or satisfies)")

print("\n=== Workflow default_profile references ===")
for wname, w in workflows.items():
    dp = w.get("default_profile")
    if dp:
        report(dp in profiles, f"workflow '{wname}' default_profile '{dp}' in profiles")

print("\n=== Adaptive stage flags ===")
for wname, w in workflows.items():
    for s in w.get("stages", []) + w.get("additional_stages", []):
        if s.get("capability") in ("motion", "advanced-motion", "3d-web"):
            report(s.get("adaptive") is True,
                   f"workflow '{wname}' stage '{s['id']}' (cap {s.get('capability')}) is adaptive")

print("\n=== Provider capability coverage check ===")
# every capability should have at least one provider resolving it
for cname in caps:
    if not caps[cname].get("providers"):
        warnings.append(f"cap '{cname}' has no providers listed")
        print(f"[WARN] cap '{cname}' has no providers listed")
    else:
        installed_known = [p for p in caps[cname]["providers"] if p in prov_names]
        report(len(installed_known) > 0, f"cap '{cname}' has {len(installed_known)} resolvable providers")

print("\n=== Quality gates manifest ===")
qgs = qg.get("quality_gates", {})
report("categories" in qgs and "minimum_bar" in qgs and "extended_set" in qgs,
       "quality-gates.yaml has categories, minimum_bar, extended_set")
qg_categories = qgs.get("categories", {})
qg_all_ids = set()
for cat_name, cat in qg_categories.items():
    report(isinstance(cat, dict) and "gates" in cat, f"quality gate category '{cat_name}' present")
    for g in cat.get("gates", []):
        gid = g.get("id")
        report(bool(gid), f"gate in category '{cat_name}' has id")
        if gid:
            if gid in qg_all_ids:
                report(False, f"gate id '{gid}' duplicated across categories")
            qg_all_ids.add(gid)
        report(bool(g.get("name")), f"gate '{gid or '<missing>'}' has name")
        report(bool(g.get("description")), f"gate '{gid or '<missing>'}' has description")
for gid in qgs.get("minimum_bar", []):
    report(gid in qg_all_ids, f"minimum_bar gate '{gid}' defined")
for gid in qgs.get("extended_set", []):
    report(gid in qg_all_ids, f"extended_set gate '{gid}' defined")

print("\n=== Verification capability (v0.1.2) ===")
verif = caps.get("verification")
report(verif is not None, "capability 'verification' exists")
if verif:
    vprovs = verif.get("providers", [])
    report(len(vprovs) >= 1, "'verification' has a provider list")
    for p in vprovs:
        report(p in prov_names, f"'verification' references installed provider '{p}'")
        if p in prov_names:
            report(provs[p].get("role") == "capability-provider",
                   f"'verification' provider '{p}' is a capability-provider (not meta)")
    for req_w in verif.get("required_for", []):
        report(req_w in wf_names, f"'verification' required_for workflow '{req_w}'")

print("\n=== Verification stage in producing workflows (v0.1.2) ===")
# every producing workflow (build, redesign, landing-page, polish; immersive via extends)
# must carry a stage using the `verification` capability. audit is verification-
# oriented already and is NOT extended.
producing = ["build", "redesign", "landing-page", "polish", "immersive"]
for wname in producing:
    w = workflows[wname]
    stages = list(w.get("stages", []))
    if w.get("extends"):
        stages = list(workflows[w["extends"]].get("stages", [])) + stages
    stages += list(w.get("additional_stages", []))
    has_verif_stage = any(s.get("capability") == "verification" for s in stages)
    report(has_verif_stage, f"workflow '{wname}' has an independent verification stage")
    if has_verif_stage:
        vs = [s for s in stages if s.get("capability") == "verification"]
        report(vs[0].get("artifact") == "verification-report.md",
               f"workflow '{wname}' verification stage writes verification-report.md")
report(not any(s.get("capability") == "verification" for s in workflows["audit"].get("stages", [])),
       "workflow 'audit' has NO verification stage (already verification-oriented)")

print("\n=== verify workflow (v0.1.2) ===")
vw = workflows.get("verify")
report(vw is not None, "workflow 'verify' exists")
if vw:
    report(vw.get("default_profile") in profiles, "'verify' default_profile valid")
    vstages = vw.get("stages", [])
    report(len(vstages) >= 1, "'verify' has stages")
    for s in vstages:
        report(s.get("capability") == "verification",
               f"'verify' stage '{s.get('id')}' uses capability 'verification'")
        report(s.get("artifact") == "verification-report.md",
               f"'verify' stage '{s.get('id')}' writes verification-report.md")
    report(any(s.get("id") == "verify-build" for s in vstages),
           "'verify' workflow has a build-contract stage ('verify-build')")
    report(any(s.get("id") == "verify-motion" for s in vstages),
           "'verify' workflow has a reduced-motion stage ('verify-motion')")
    report(any(s.get("id") == "verify-regression" for s in vstages),
           "'verify' workflow has a regression stage ('verify-regression')")

print("\n=== Verification gates in quality-gates manifest (v0.1.2) ===")
expected_verif_gates = {
    "verify-state-integrity",
    "verify-transition-invariants",
    "verify-reduced-motion",
    "verify-build-contract",
    "verify-regression-integrity",
    "verify-environment-aware",
}
verif_cat = qg_categories.get("verification")
report(verif_cat is not None, "quality-gates has a 'verification' category")
cat_ids = set()
if verif_cat:
    for g in verif_cat.get("gates", []):
        cat_ids.add(g.get("id"))
        report(bool(g.get("description")), f"verification gate '{g.get('id')}' has description")
for gid in sorted(expected_verif_gates):
    report(gid in qg_all_ids, f"verification gate '{gid}' defined")
    report(gid in cat_ids, f"verification gate '{gid}' lives in the verification category")
    report(gid in qgs.get("extended_set", []), f"verification gate '{gid}' is in extended_set")
# verification gates must NOT silently enter minimum_bar (they are extended-set,
# severity-gated; see references/quality-gates.md)
for gid in expected_verif_gates:
    report(gid not in qgs.get("minimum_bar", []),
           f"verification gate '{gid}' is NOT in minimum_bar (extended only)")

print("\n=== Workflow guide files for every workflow (v0.1.2) ===")
from pathlib import Path as _Path
for wname in wf_names:
    guide = _Path("workflows") / f"{wname}.md"
    report(guide.exists(), f"workflows/{wname}.md guide exists")

print("\n=== Finding origin vocabulary (v0.1.2) ===")
import re as _re
sev_ref = (ROOT / "references" / "issue-severity.md").read_text(encoding="utf-8")
state_ref = (ROOT / "references" / "project-state.md").read_text(encoding="utf-8")
for origin in ("planned", "implementation", "verification"):
    report(origin in sev_ref, f"issue-severity.md documents origin value '{origin}'")
    report(origin in state_ref, f"project-state.md documents origin value '{origin}'")
# remediation / regression references resolve in the state reference
for token in ("remediation", "regression", "origin", "finding"):
    report(token in state_ref, f"project-state.md schema covers '{token}'")
report("verify.md" in (ROOT / "references" / "artifact-contract.md").read_text(encoding="utf-8") or
       "verification-report" in (ROOT / "references" / "artifact-contract.md").read_text(encoding="utf-8"),
       "artifact-contract.md documents verification-report.md")

print("\n=== Summary ===")
if errors:
    print(f"{len(errors)} FAILURES")
    sys.exit(1)
print(f"ALL CHECKS PASSED ({len(warnings)} warnings)")
sys.exit(0)
