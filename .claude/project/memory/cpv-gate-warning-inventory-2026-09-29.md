---
name: cpv-gate-warning-inventory-2026-09-29
description: "what are the CPV publish gate's WARNING findings in this repo / why does the gate report 50 warnings / are the gate warnings blocking / which warnings does publish.py report / command-file name frontmatter ignored warning / RC-PIPELINE-DRIFT-001 pipeline differs from canon / shebang not executable warnings / prose mentions tools not granted / zero yamllint line-length after the 80-col wraps / where is the warning inventory recorded / gate warning classes snapshot / non-blocking known warnings / how to re-derive the warning list / canon-stages 6-9 pending / the .yamllint header documents this"
ocd: 2026-09-29
lmd: 2026-09-29
publish-globally: true
metadata:
  node_type: memory
  type: reference
  tier: component
---

# cpv-gate-warning-inventory-2026-09-29


^ATOM-VT5Z-RRHA [desc: "what are the CPV gate's 50 WARNINGs / gate warning classes enumerated / zero line-length after the wraps / command-file name frontmatter warning / RC-PIPELINE-DRIFT-001 pending canon stages", keywords: yamllint_header review_cycle wrong_attribution 50_warnings warning_classes enumeration config_comment gate_log line-length what_are_the_50_WARNINGs_from_the_CPV_gate command-file_name_ignored_warning shebang_not_executable_warning RC-PIPELINE-DRIFT-001_warning prose_mentions_tools_not_granted publish_gate_SUMMARY_line non-blocking_warnings, ocd: 2026-09-29, lmd: 2026-09-29]



The v2.36.2 publish gate (CPV validator, SUMMARY CRITICAL=0 MAJOR=0 MINOR=0 NIT=0 WARNING=50) ran in /tmp/publish-2362.log on 2026-09-29. Grouping the [WARNING] lines by finding text: 23x "'name' is ignored in a command file (per skills.md)" (commands/*.md frontmatter carries a name: key Claude Code ignores); 8x "[RC-PIPELINE-DRIFT-001] Plugin pipeline differs from the canonical CPV standard" (.github/workflows vs CPV canon — pending the publish.py canon-stages 6-9 follow-up); 5x "N prose mentions of tools not granted by 'tools'"; 3x "scripts/amcos_*.py has shebang but is not executable"; plus ~single instances (version, RC-TEST-COVERAGE, README mentions) ≈42 explicitly grouped of the 50. Cross-check: `yamllint -d relaxed` over .github/workflows/*.yml + .mega-linter.yml yields 0 warnings — the 80-col wrap commits (89edac8..479fd4b) removed the line-length class entirely. All 50 are WARNING-class = non-blocking under the gate's demonstrated semantics.


^ATOM-GTGE-8J3A [desc: "where this inventory came from / the review cycle that produced it / provenance cross-link", keywords: origin_of_the_warning_inventory where_the_enumeration_came_from the_review_cycle_that_surfaced_it cycle_context_page the_.yamllint_header_review_cycle provenance_of_this_page LOCAL-scope_cycle_narrative how_was_this_list_discovered what_produced_this_snapshot why_does_this_page_exist which_review_found_the_wrong_attribution where_is_the_full_story the_five_review_rounds what_session_wrote_this cross-reference_for_the_inventory, ocd: 2026-09-29, lmd: 2026-09-29]


Provenance: this inventory was produced 2026-09-29 during the 5-round adversarial review cycle on the repo's .yamllint header comment (round 1 caught that v2.36.2's header wrongly attributed the gate's 50 WARNINGs to yamllint line-length). The machine-local side of that story — the /tmp gate-log path, the unpushed commit hashes, the round-by-round narrative — lives in the LOCAL-scope page [[yamllint-header-review-cycle-2026-09-29]] of the session project's memory. Re-derive the current WARNING list by re-running the exact command ci.yml's validate step runs and reading its WARNING lines; this snapshot ages by design.

## Notes and lessons learned


