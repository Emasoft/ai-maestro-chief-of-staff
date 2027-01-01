"""Read-only: expected baseline payloads vs live rulesets for this repo."""
import inspect, json, sys
from pathlib import Path
P, R = Path(sys.argv[1]), Path(sys.argv[2])
sys.path[:0] = [str(P / "scripts" / "lib"), str(P / "scripts")]
import branch_protection_lib as b
slug = "Emasoft/ai-maestro-chief-of-staff"
print("detect sig:", inspect.signature(b.detect_required_status_checks))
checks = b.detect_required_status_checks(R)
print("detected checks:", checks)
live = {r["name"]: b.fetch_ruleset_detail(slug, r["id"]) for r in b.list_existing_rulesets(slug)}
for exp in b.baseline_ruleset_payloads("main", checks):
    print(exp["name"], "DRIFT:", b.ruleset_content_drift(exp, live[exp["name"]]))
