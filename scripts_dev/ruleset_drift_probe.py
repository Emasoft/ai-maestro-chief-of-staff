"""Read-only: compare this repo's live GitHub rulesets with the ratified baseline.

Arguments: the janitor plugin folder, then this repository. Needs pyyaml and gh.
"""

import importlib
import sys
from pathlib import Path

SLUG = "Emasoft/ai-maestro-chief-of-staff"


def main() -> None:
    janitor, repo = Path(sys.argv[1]), Path(sys.argv[2])
    sys.path[:0] = [str(janitor / "scripts" / "lib"), str(janitor / "scripts")]
    lib = importlib.import_module("branch_protection_lib")
    checks = lib.detect_required_status_checks(repo)
    print("detected checks:", [c["context"] for c in checks])
    live = {r["name"]: lib.fetch_ruleset_detail(SLUG, r["id"]) for r in lib.list_existing_rulesets(SLUG)}
    for expected in lib.baseline_ruleset_payloads("main", checks):
        print(expected["name"], "drift:", lib.ruleset_content_drift(expected, live[expected["name"]]))


if __name__ == "__main__":
    main()
