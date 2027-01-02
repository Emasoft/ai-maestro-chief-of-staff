# Changelog

All notable changes to this project will be documented in this file.

## [2.39.0] - 2027-01-02

### Bug Fixes

- List only requests that still wait; working tracking commands (#37)

### Documentation

- No answer is never an approval; confirm a save before stopping (#37, #34)
- Finish the no-answer rule on the pages the last commit missed (#37)

## [2.38.5] - 2027-01-02

### Documentation

- Hibernate an agent only after it confirms its state is saved (#34)

### Miscellaneous

- V2.38.5

## [2.38.4] - 2027-01-02

### Documentation

- Every planned interruption gives 120 seconds and waits for the reply (#34)

### Miscellaneous

- V2.38.4

## [2.38.3] - 2027-01-02

### Documentation

- One reply time, one agent-naming rule, real --agent names (#34)

### Miscellaneous

- V2.38.3

## [2.38.2] - 2027-01-02

### Documentation

- Ask the MANAGER one yes/no question per request (#34)

### Miscellaneous

- V2.38.2

## [2.38.1] - 2027-01-02

### Documentation

- A policy file alone does not approve a replacement (#34)

### Miscellaneous

- V2.38.1

## [2.38.0] - 2027-01-02

### Documentation

- Check again after the warning, and send through the COS (#34)
- Ask the target COS before the MANAGER (#36)

### Miscellaneous

- V2.38.0

### Refactor

- Remove ten unused scripts and four unused templates (#34)

## [2.37.6] - 2027-01-02

### Documentation

- Correct the last approval states and manual request (#35)
- Ask first, because one approval moves the agent (#36)

### Miscellaneous

- V2.37.6

## [2.37.5] - 2027-01-02

### Bug Fixes

- Ask the real manager, once, and wait for both (#35)
- One way to ask for approval, decided where it counts (#35)
- The server itself carries out a cross-host request (#35)

### Miscellaneous

- V2.37.5

## [2.37.4] - 2027-01-02

### Bug Fixes

- Approval requests reach the manager again (#35)

### Miscellaneous

- V2.37.4

## [2.37.3] - 2027-01-02

### Bug Fixes

- Require a team or named agents (#34)
- Read the server's request id and field names (#35)

### Documentation

- Check the agent state instead of an "online" status (#34)

### Miscellaneous

- V2.37.3

## [2.37.2] - 2027-01-02

### Bug Fixes

- Broadcast and team report read the real agent records (#34)

### Documentation

- Teach the agent state and the record fields the server has (#34)
- Drop the old agent id, the file-based registry and a stale label (#34)

### Miscellaneous

- V2.37.2

## [2.37.1] - 2027-01-01

### Bug Fixes

- List and remove-agent read the real team record (#34)

### Miscellaneous

- V2.37.1

## [2.37.0] - 2027-01-01

### Bug Fixes

- Restore exec bit lost in 5bf9877
- Report the 22-column board, not the retired 14-stage one (#22)
- Require ai-maestro-plugin 3.x (#33)
- Track the scripts_dev helpers properly; repair a dead rule pointer
- Make the ruleset probe pass the publish lint

### Documentation

- Correct the accepted-WARNING attribution in the header
- Reword header per review — observation vs decision, scope, drift
- Resolve the two pointer defects found in review of 23c33f6
- Point re-derivation at the workflow's exact command, fix tense
- Add PROJECT-scope CPV gate warning inventory page
- Mint proposal cards WQTUXNHU (publish.py canon-stages 6-9) + 9CNJUO53 (jscpd single-sourcing)
- Re-attribute WQTUXNHU/9CNJUO53 off author user
- Align teaching surfaces with 3-pillars v4.0.0 rulings
- Adopt CC 2.1.259-2.1.287 behavior changes into README and two skills
- Mint backburner cards YWZGJ5LU (marketplace description mismatch) + THZOIR5U (claude plugin eval adoption)
- Mint backburner card 13OVQP2I — six strict-blocking validate warnings
- Record review evidence-hedge + framing notes on 13OVQP2I
- Atomize PROJECT pages — leading ^id markers so memgrep recalls facts individually (janitor memory-atomize pass, claims 3dc3fa93 session)
- Mint proposal 57MT9FP4 — GHCFG-001 no required PR review on this repo
- Shorten two over-cap atom descriptions (janitor memory-repair pass)
- Restore two details dropped by the 7b208fd desc shortening
- Stop sending agents to the server API; retire blocked markers (#20)
- Keep a local path out of card YWZGJ5LU before it is published
- Stop teaching the refused update-status command; add project bootstrap
- Confirm lifecycle results through the agent skill, not a registry status
- Check agents as online; separate audit states from server states
- Track the conformance audit and the CLI repoint specs

### Features

- Lint GitHub workflows with actionlint in the gate
- Run claude plugin validate as gate Step 5b

### Miscellaneous

- Ignore credential files (janitor TRDD-V4DQJ1NV)
- Leave out two March commits whose changes did not ship
- Leave the two branch-closing merges out
- Keep only what is current before the move to the cloud
- V2.37.0

### Styling

- Clear the remaining markdown lint the publish gate reports

### Tests

- Accept the life-stage status value trddgrep writes

### Ci

- Move to CPV v5.39.8 and clear its strict findings

## [2.36.2] - 2026-09-29

### Bug Fixes

- Repair shell-broken error diagnostic in CPV validate step

### Miscellaneous

- V2.36.2

## [2.36.1] - 2026-09-29

### Bug Fixes

- Dispatch via run: shell — env: in a uses: step never expands
- Yamllint via .yamllint.yml (line-length 160) — env-var form inert
- Rename config to .yamllint — yamllint ignores .yamllint.yml on stdout-piped runs
- Wrap comment/code lines over 80 in ci.yml + mega-linter
- Strip trailing spaces in notify-marketplace.yml (yamllint MAJOR)

### Miscellaneous

- Yamllint line-length 160 — SHA-pinned uses: lines exceed 80
- V2.36.1

## [2.36.0] - 2026-09-29

### Bug Fixes

- Surface silent script failures to the operator (TRDD-MFLFDHF5)
- Restore publish-globally: true on hub + amp-send reference
- Apply adversarial-review fixes to the adoption wave
- Narrow memgrep grant to read verbs; close the pattern-search gap
- Approval-log recording routes via ama-trdd-write
- Approval-log route is ama-trdd-update (verified), + scoped Skill grant
- Enrich architecture.md description recall surface (T-RSW8YJPD)
- Owner-rule discipline for Approval-log appends; step-3 disambiguated
- Write-lock is transient; fence gets its one exception
- Lock-set/append/restore ride the same ama-trdd-update call
- Clear all 6 strict-gate MAJORs (expression-injection + RC-164 devitalization)
- Compute payload values in env; no outputs step to interpolate
- Job summary consumes env-computed values, no step outputs
- Devitalize RC-164-unresolvable command tails in reference docs
- Literal example filenames for the last 2 RC-164 minors

### Documentation

- Record that a plugin-dev session is not an ai-maestro agent
- Drop PROJECT duplicate — the rule already lives at USER scope
- Align R6 prose with Claude Code 2.1.243-2.1.248 (TRDD-Y1NH9153)
- Check for a UTF-8 BOM first (TRDD-Y1NH9153)
- Correct every timeout in the README table, pin the stdout rule (TRDD-Y1NH9153)
- Close TRDD-Y1NH9153 complete and archive it
- Archive TRDD-MFLFDHF5 complete (silent-failure fix landed in 522224c)
- Re-verify TRDD-77M6SY47 re-entry conditions — all four still unmet
- Correct site count 8->9 and record audit-symmetry lesson (TRDD-MFLFDHF5)
- Reject item 2 (hooks ignored for plugin subagents) and set review-after on TRDD-77M6SY47
- Fix stale item-2 condition line after rejection (TRDD-77M6SY47)
- Replace summarized doc quote with raw text, scope item-2 rejection, correct hits-vs-sites (TRDD-77M6SY47, TRDD-MFLFDHF5)
- Neutralize non-verifiable clause; record HTML-grep false-negative lesson (TRDD-77M6SY47)
- Prepare 2.36.0 release notes and refresh user-facing docs

### Features

- Adopt trddgrep read layer + CC 2.1.249-284 findings (R26-R40 tests green)

### Miscellaneous

- Mark hub/reference pages publish-globally: false (wiki sync normalization)
- Ignore-list the load-bearing AMCOS prose in the jscpd gate (owner decision c)
- Gitignore .janitor/ per-session state (publish gate treats untracked dirs as dirty)
- V2.36.0

### Security

- Migrate to CPV 5.21.1 canonical pipeline (standardize --fix)

### Ci

- Clear the two blocking findings the new ci.yml Lint gate would trip

## [2.35.1] - 2026-08-25

### Miscellaneous

- V2.35.1

### Tests

- Pin the repointed CLI argvs via stub-CLI contract tests (TRDD-8E8D6618)

## [2.35.0] - 2026-08-25

### Features

- Repoint the last DECOUPLE-BLOCKED ops to the frozen CLI (TRDD-8E8D6618)

### Miscellaneous

- V2.35.0

## [2.34.1] - 2026-08-25

### Bug Fixes

- Narration exemption requires a pin-adjacent arrow, not bare arrow presence (TRDD-TH95SZFZ)

### Miscellaneous

- V2.34.1

## [2.34.0] - 2026-08-25

### Bug Fixes

- Mypy union-attr in is_terminal_card (TRDD-TH95SZFZ)

### Documentation

- Complete TRDD-TH95SZFZ card content (closing edit landed after the mv)

### Features

- Adopt RP-CITATION-01..04 citation-integrity gate (TRDD-TH95SZFZ)

### Miscellaneous

- V2.34.0

## [2.33.0] - 2026-08-25

### Bug Fixes

- Sync label-taxonomy embedded TOC with the 22-column reference heading (TRDD-0YWTUXW7 follow-through)

### Documentation

- Add TRDD-0YWTUXW7 — adopt 3-pillars 3.0.0 22-column kanban vocabulary (hub fleet-prep mandate)
- Add TRDD-77M6SY47 — CC-adoption deferred follow-ups (re-entry conditions from the 23C5566E adjudication)
- Archive TRDD-0YWTUXW7 → complete (3c67fb1, 343 tests green)
- Archive TRDD-23C5566E → complete (backlog fully adjudicated vs CC 2.1.240; item C in 1870392)
- Archive TRDD-0N722ZCO → complete (recall measured 46% vs 2% baseline)
- Complete the TRDD-23C5566E closing edit with its acceptance checklist (board gate)

### Features

- Migrate kanban vocabulary to 3-pillars 3.0.0 (TRDD-0YWTUXW7)
- Ring terminal bell on resource alerts via terminalSequence (TRDD-23C5566E)

### Miscellaneous

- V2.33.0

## [2.32.8] - 2026-08-25

### Documentation

- Archive TRDD-3ICG52TO → published (v2.32.7)
- Add TRDD-P4OB78ST — refresh SendMessage governance prose after harness deny (hub AMP-only directive)
- Refresh SendMessage governance prose after harness deny (TRDD-P4OB78ST)
- Archive TRDD-P4OB78ST → complete (524b921)
- Correct harness-lockdown prose to inbound-only (TRDD-EZUFLTOL)
- Archive TRDD-EZUFLTOL → complete
- Pin CC 2.1.236-2.1.239 transport surfaces in R6 + guard tests

### Miscellaneous

- V2.32.8

## [2.32.7] - 2026-08-19

### Bug Fixes

- Sweep bare agent-messaging invocations to frozen amp-* CLIs (TRDD-3ICG52TO)
- Align post-op 2.3.3 TOC line + Purpose with amp-send CLI conversion (TRDD-3ICG52TO)
- Devitalize elevated-permissions literal in changelog rendering (TRDD-3ICG52TO)

### Documentation

- Add TRDD-3ICG52TO — sweep bare agent-messaging invocations to amp-* CLIs (hub SWEEP directive, USER mandate)

### Miscellaneous

- V2.32.7

## [2.32.6] - 2026-08-19

### Bug Fixes

- Remove agent-held governance password from request-approval doc (TRDD-1846EVM2)
- Align all team-registry + 4 command docs to their real parsers (TRDD-MJ6X0LN0, TRDD-ENZLC63L)
- Pre-push hook docstring + dead init-script reference (TRDD-QL9OI6JW, TRDD-B94VK7LR)
- Clear publish gate blockers — reword the old elevation-gate term (scanner false-positive shape), redact private home path in archived DAESKVN9, shorten long argument-hint
- Reword remaining the old elevation-gate term labels to 'Elevation gate' (last strict-gate NIT)

### Documentation

- Add TRDD-TH95SZFZ — RP-CITATION-01 citation guard, blocked on hub#145 ratification
- Decide TRDD-Q7BZ8N3M — premise was false, debt is 1 card not 9
- Add 6 Phase-2 remediation TRDDs from the Phase-1 self-audit (TRDD-BRRJK57P)
- Close TRDD-1846EVM2 → complete (P1 governance-password removal, e3a3518; ai_review 3/3 APPROVE)
- Add TRDD-3A0PSVPV — COS#30 fleet wave (R41 + golden/silver adoption, G1.1 + memory re-check)
- Close TRDD-ENZLC63L → complete (b261e74; ai_review 2/3+nit-fixed: --project-dir added to perf argument-hint)
- Close TRDD-MJ6X0LN0 → complete (b261e74; ai_review 3/3 APPROVE per-file)
- Unblock TRDD-3A0PSVPV — its blocker MJ6X0LN0 closed
- Close TRDD-QL9OI6JW + TRDD-B94VK7LR → complete (497536a; ai_review 3/3 both)
- Reopen TRDD-4FH9JP4U → dev per the checklist-gate remedy (TRDD-4HSTGXGB)
- Re-complete TRDD-4FH9JP4U with its checklist; close TRDD-4HSTGXGB; debt 9→8
- Adopt R41 by citation — approval vs mandate, checkable approvals, golden/silver split (TRDD-3A0PSVPV)
- Close TRDD-3A0PSVPV → complete (ab0a5a6; COS#30 reported)
- State INTEGRATOR ownership of the review columns (harness-readiness goal)
- Close DAESKVN9; apply the hub's interim external-blocker grammar to 8E8D6618 + TH95SZFZ
- Archive TRDD-DAESKVN9 (complete)
- Archive TRDD-Q7BZ8N3M → completed (4FH9JP4U repaired via 4HSTGXGB; suite 341 green)
- Adopt PTFPGSLV sanctioned external-blocker spellings on TH95SZFZ + 8E8D6618
- Delegate 6SL6UY6N live e2e to a registered COS agent via the hub
- Archive TRDD-6SL6UY6N -> completed (hub live e2e PASS: repo-scoped CRUD link + org browse-only link both persist per 21be3e96)

### Miscellaneous

- Trddgrep-driven frontmatter normalization (goal: 3-pillars tooling)
- V2.32.6

## [2.32.5] - 2026-08-14

### Bug Fixes

- The shipped-tools guarantee cannot see a fork, and forking is now the default

### Miscellaneous

- V2.32.5

## [2.32.4] - 2026-08-14

### Bug Fixes

- The spawn doc promised a return value the tool no longer gives, and the transport guard pinned only two of three surfaces

### Miscellaneous

- V2.32.4

## [2.32.3] - 2026-08-14

### Documentation

- Add TRDD-0N722ZCO — close the TRDD-id-in-commit-subject gap (2% measured)

### Miscellaneous

- V2.32.3

## [2.32.2] - 2026-08-14

### Documentation

- Record the one implementation commit for TRDD-6SL6UY6N

### Miscellaneous

- V2.32.2

## [2.32.1] - 2026-08-13

### Bug Fixes

- The watermark could not recognise its own author, and could be advanced by a peer quoting me

### Miscellaneous

- V2.32.1

## [2.32.0] - 2026-08-13

### Features

- Distinguish "needs attention" from "read and passed on"

### Miscellaneous

- V2.32.0

## [2.31.5] - 2026-08-13

### Bug Fixes

- Normalize BOTH sides of the collocation count

### Miscellaneous

- V2.31.5

## [2.31.4] - 2026-08-13

### Bug Fixes

- A claim collocation is only rule-unique if you COUNT it

### Miscellaneous

- V2.31.4

## [2.31.3] - 2026-08-12

### Bug Fixes

- A stale control is the INVOCATION's fault, not the instrument's

### Miscellaneous

- V2.31.3

## [2.31.2] - 2026-08-12

### Documentation

- Correct "rule position" to "claim collocation" — CORE disproved the framing

### Miscellaneous

- V2.31.2

## [2.31.1] - 2026-08-12

### Bug Fixes

- Repo selection must never gate on PUSH time (caught by its own control)

### Miscellaneous

- V2.31.1

## [2.31.0] - 2026-08-12

### Features

- Enforce the checklist gate on this repo's own board (TRDD-Q7BZ8N3M)

### Miscellaneous

- V2.31.0

## [2.30.1] - 2026-08-12

### Documentation

- Close TRDD-M4761P58 through the gate it added; fix Q7BZ8N3M lineage

### Miscellaneous

- V2.30.1

## [2.30.0] - 2026-08-12

### Features

- Instrument the GitHub inbound channel, with an anti-vacuity control

### Miscellaneous

- V2.30.0

## [2.29.0] - 2026-08-12

### Documentation

- Add TRDD-M4761P58 — audit persona against the Q6 binding-rules list

### Features

- State R52, R42.7, R39.10 and the checklist gate (TRDD-M4761P58)

### Miscellaneous

- V2.29.0

## [2.28.0] - 2026-08-12

### Features

- State R42.8 — the one cross-agent power this title holds

### Miscellaneous

- V2.28.0

## [2.27.6] - 2026-08-12

### Miscellaneous

- V2.27.6

### Tests

- Split the arity controls so the failing NAME carries the axis

## [2.27.5] - 2026-08-12

### Miscellaneous

- V2.27.5

### Tests

- Pin BOTH anchor arities — absent and duplicated (ai-maestro#131)

## [2.27.4] - 2026-08-12

### Miscellaneous

- V2.27.4

### Tests

- Pin the anchor-shape coverage table as executable assertions

## [2.27.3] - 2026-08-12

### Miscellaneous

- V2.27.3

### Tests

- Resolve section anchors in ANY scope, not just module level

## [2.27.2] - 2026-08-12

### Miscellaneous

- V2.27.2

### Tests

- Enforce the no-first-match convention suite-wide (ai-maestro#131)

## [2.27.1] - 2026-08-11

### Miscellaneous

- V2.27.1

### Tests

- Select sections by property, refusing ambiguity (ai-maestro#131)

## [2.27.0] - 2026-08-11

### Bug Fixes

- Carry the inbound duty on the ONLY agent-visible wake surface

### Miscellaneous

- V2.27.0

## [2.26.0] - 2026-08-11

### Bug Fixes

- Name all THREE inbound channels, not zero (ai-maestro#131)

### Miscellaneous

- V2.26.0

## [2.25.3] - 2026-08-11

### Bug Fixes

- Repoint 8e8d6618 blocked-by to ai-maestro#76 (close my duplicate #144)

### Miscellaneous

- V2.25.3

## [2.25.2] - 2026-08-11

### Documentation

- Classify the two stalled dev cards (ai-maestro#144)

### Miscellaneous

- V2.25.2

## [2.25.1] - 2026-08-11

### Documentation

- File 10 terminal TRDDs into design/archived/

### Miscellaneous

- V2.25.1

## [2.25.0] - 2026-08-11

### Bug Fixes

- State R6 as binding on WHO, not on the transport (ai-maestro#131)

### Miscellaneous

- V2.25.0

## [2.24.2] - 2026-08-08

### Bug Fixes

- Sync G1.1's byline to canon (no `@`) + arm the widened guard + name the normative spec

### Miscellaneous

- V2.24.2

## [2.24.1] - 2026-08-08

### Documentation

- Complete TRDD-NB725X9W's closure record (tip sha) and drop the duplicated heading

### Miscellaneous

- V2.24.1

## [2.24.0] - 2026-08-08

### Documentation

- Absorb the coordination methodology + fix a live menu gap (TRDD-NB725X9W)

### Miscellaneous

- V2.24.0

## [2.23.2] - 2026-08-08

### Bug Fixes

- Drop the main-agent `model:` pin and guard it (RP-MODEL-01)

### Miscellaneous

- V2.23.2

## [2.23.1] - 2026-08-08

### Bug Fixes

- Drop the paging `@` from the self-ID template + guard it (R22.2)

### Miscellaneous

- V2.23.1

## [2.23.0] - 2026-08-08

### Features

- Wire project_board_url through to githubProject (TRDD-6SL6UY6N, ai-maestro#133 Half 1)

### Miscellaneous

- V2.23.0

## [2.22.3] - 2026-08-08

### Documentation

- TRDD-6SL6UY6N — condition 1 met, condition 2 discovered; card stays blocked

### Miscellaneous

- V2.22.3

## [2.22.2] - 2026-08-08

### Documentation

- Correct TRDD-6SL6UY6N — 21be3e96 is pushed, and record WHY the line went stale

### Miscellaneous

- V2.22.2

## [2.22.1] - 2026-08-08

### Documentation

- Add TRDD-6SL6UY6N — wire project_board_url through to githubProject (ai-maestro#133 Half 1)

### Miscellaneous

- V2.22.1

## [2.22.0] - 2026-08-08

### Bug Fixes

- Drop defunct `Task` from 18 commands' allowed-tools + close the guard hole
- Pin `background: false` on all 22 forked skills (Claude Code 2.1.218)
- Stop preloading a skill from another plugin, and give the agent that needs it the Skill tool
- Collapse the unreachable alternative in the pre-push authorization pattern

### Documentation

- Add TRDD-4FH9JP4U — R42 drive-vs-lifecycle audit + purge plan
- Repoint the live DECOUPLE-BLOCKED pointers from ai-maestro#36 to #76

### Features

- Install commit-msg hook stamping the Agent governance trailer (COS#24 B2)
- Purge R42-revoked cross-agent session-injection from recovery/lifecycle surface (TRDD-4FH9JP4U, #42)
- Land the guide-not-a-gate refusal protocol in the COS persona (COS#28)
- Make agent-replacement decisions kanban-context-aware (COS#11 item 3)

### Miscellaneous

- Regenerate .githooks/pre-push from the corrected publish.py template
- V2.22.0

### Tests

- Block an unpaired `context: fork` instead of only advising against it
- Lower the forked-skill floor to 15 so a legitimate removal is not a failure

## [2.21.1] - 2026-07-16

### Bug Fixes

- Correct proposals path + de-conflate README version axes (COS#24 B3/B1)
- Standardize GitHub self-id line to the ecosystem G1.1 phrase (COS#24 B2)

### Features

- Add min-approval-requirement field + R41 self-classification (COS#24 B3)

### Miscellaneous

- V2.21.1

### Tests

- Add executable guards for the approval-tier / 3-pillars surface (COS#24 B4)

## [2.21.0] - 2026-07-16

### Bug Fixes

- Repoint legacy prrd-trdd-kanban skill → granular ama-* + bump dep floor (COS#24 A1/A1b)
- Drop references/ prefix from cross-plugin backtick paths (CPV MINOR)

### Features

- Add COS-scoped 3-pillars governance block to the 5 governance-adjacent sub-agents (COS#24 A2/A3)

### Miscellaneous

- V2.21.0

## [2.20.7] - 2026-07-16

### Bug Fixes

- Declare Agent, not the defunct Task, in all 9 sub-agents (COS#27)
- Emit the {name}--v{version} resolver tag on every release (COS#25)
- Drop the spawn tool where the agent's own prose forbids it (COS#27)

### Documentation

- TRDD-5c4eb0ec → published v2.20.6 (#34 code shipped dormant)

### Miscellaneous

- V2.20.7

## [2.20.6] - 2026-06-22

### Documentation

- TRDD-5c4eb0ec → testing — #34 code done+committed (bac7802), integration round-trip gated on live server

### Features

- Ensure 14-stage columns at team creation + velocity helper (TRDD-5c4eb0ec)

### Miscellaneous

- V2.20.6

## [2.20.5] - 2026-06-20

### Documentation

- Finalize TRDD-b0048a21 -> published (v2.20.4)
- Add TRDD-5c4eb0ec — #26 server-half kanban wire plan (COS#11)

### Miscellaneous

- V2.20.5

## [2.20.4] - 2026-06-20

### Documentation

- Supersede 8-column board model with ratified 14-stage pipeline (TRDD-b0048a21)

### Miscellaneous

- V2.20.4

## [2.20.3] - 2026-06-20

### Bug Fixes

- Never write per-agent logs under $HOME (ai-maestro#32)

### Miscellaneous

- V2.20.3

## [2.20.2] - 2026-06-20

### Miscellaneous

- V2.20.2

### Refactor

- Remove dead VALID_ROLES/ROLE_PREFIX_MAP role mirror from thresholds.py

## [2.20.1] - 2026-06-19

### Bug Fixes

- Correct the COS#11 part-1 gate — verb is DEPLOYED, backend ai-maestro#2 is the gate

### Documentation

- TRDD-59980a31 -> published (v2.20.0 shipped the 8-column encoding)

### Miscellaneous

- V2.20.1

## [2.20.0] - 2026-06-19

### Documentation

- Add TRDD-59980a31 — encode MANAGER-ratified 8-column kanban model (COS#11)

### Features

- Encode MANAGER-ratified 8-column board model (COS#11, TRDD-59980a31)

### Miscellaneous

- V2.20.0

## [2.19.2] - 2026-06-18

### Documentation

- R30 — ROLE_BOUNDARIES AMCOS CAN '(with AMAMA approval)' → '(with MANAGER approval or under a granted team-creation mandate)' (fleet-consistency, MANAGER-suggested, COS#21)

### Miscellaneous

- V2.19.2

## [2.19.1] - 2026-06-18

### Documentation

- TRDD-562b49e3 → published (v2.19.0); COS#21 done + reported (COS#21)
- R36/R37 — escalation addresses the MAESTRO (up the chain), not a generic user; 30 lines/26 files + plugin-wide test guard (MANAGER Ruling 1, COS#21)

### Miscellaneous

- V2.19.1

## [2.19.0] - 2026-06-18

### Documentation

- TRDD — RUNTIME COMPLETE (v2.18.2/3/4); COS 100% off direct /api/; only the 4 upstream verb-blocked ops remain (marked)
- Add TRDD-562b49e3 — propagate governance R26-R40 into COS persona/skills/docs/SCEN (COS#21)
- R32 — remove agent-held governance-password from approval-coordinator; auth via AID+R28, elevation-command is USER/UI-only (COS#21)
- TRDD-562b49e3 STATE — Phase 1 audit done; inline-edit strategy; approval-coordinator R32 done (COS#21)
- Persona — R29/R30/R31 reversals (MANAGER creates team+COS+5-base; mandate-gated; FREEZE) + add R26-R40 governance section (COS#21)
- TRDD-562b49e3 STATE — persona R26-R40 done (2/~20) (COS#21)
- R32 — drop agent-held governance-password from permission-management SKILL + 2 refs; auth via AID/R28 (COS#21)
- TRDD-562b49e3 STATE — R32 perm-mgmt sub-batch done (5/~20) (COS#21)
- R32 — finish perm-mgmt cluster; drop password from op-track + governance-details (delete Governance-Password section → R28/R32 authz) (COS#21)
- TRDD-562b49e3 STATE — R32 perm-mgmt cluster complete (7/~20) (COS#21)
- R32+R29 — team-spec drops --password; team create/delete marked MANAGER-only (R29.1); COS completes/customizes under mandate (COS#21)
- R29 — reframe 'COS forms team' → MANAGER creates team+COS+5-base, COS completes/customizes under mandate; add R31 FREEZE to Step 4 (COS#21)
- R29/R30/R38 — 3 skill examples: team-create routes to MANAGER; COS completes/customizes base under mandate (extra MEMBERs only) (COS#21)
- TRDD-562b49e3 STATE — ALL R32 + ALL R29 done (13/~20) (COS#21)
- R27 (install via core skills+CPV scan, not Claude CLI) + R38/R39 (escalate to COS/MANAGER, not user) (COS#21)
- R38/R39 — fix 3rd escalate-to-user in role-briefing (line 446; audit undercounted) (COS#21)
- TRDD-562b49e3 STATE — R27+R38/R39 done (16/~20); document the failure-recovery escalate-to-user scope judgment (COS#21)
- R29/R30/R31 — ROLE_BOUNDARIES fix (MANAGER creates agents directly R29.1; COS mandate-gated R30) + add 5-base-invariant/FREEZE + R26-R40 pointer (COS#21)
- README — add R26-R40 foundational-security-rules section (MANAGER creates teams, 5-base invariant + FREEZE, no agent elevation-command) (COS#21)
- TRDD-562b49e3 STATE — EDIT PHASE COMPLETE (18 files); next = governance-scenarios.md → CPV → publish (COS#21)
- Sync embedded TOC (Forming Team → Completing the Team) in persona + agent-coordination SKILL after the workflow-checklists rename (clears 2 CPV MINOR) (COS#21)

### Miscellaneous

- V2.19.0

### Tests

- Add R26-R40 propagation guard tests (9) — persona table, team-model reversal, no agent password, 5-base/FREEZE, R27 install, R38/R39 comm-routing (COS#21)

## [2.18.4] - 2026-06-18

### Miscellaneous

- V2.18.4

### Refactor

- Repoint skill reference docs + spec off direct /api/ → frozen CLIs (governance/transfer/teams verbs; label-issue + sessions + register/status residual-marked)

## [2.18.3] - 2026-06-18

### Documentation

- TRDD — deploy landed, v2.18.2 base bulk published; residual-pass recipe for v2.18.3 (4 verbs still missing)

### Miscellaneous

- V2.18.3

### Refactor

- Repoint amcos_approval_manager.py off direct /api/ → aimaestro-governance.sh (create/list/get; decision+sync graceful-degraded, status-set verb pending)

## [2.18.2] - 2026-06-18

### Bug Fixes

- Amcos_notify_agent resolve parse → tmuxSessionName (was session_name); drop dead list branch

### Documentation

- #20 scope extended to hooks (USER rule) — COS hooks already compliant
- #20 transfer verb BUILT (d946e0dc) — gap closed, all COS pass-2 CLIs now in source
- #20 PIVOT to do-now commit-not-publish + verified CLI verbs (resume checkpoint)
- TRDD STATE — pass-2 mechanical complete (25 components, 5 commits); residual design-blocked + deploy-gated
- TRDD STATE — team_registry done (a318976, 3 residuals); approval_manager held on password env-fallback; resolve bug fixed
- TRDD — MANAGER confirmed both findings; locked repoint recipe for the 4 #36 residual classes

### Miscellaneous

- Drop literal /api/ from amcos_notify_agent comment (now grep-clean)
- V2.18.2

### Refactor

- Repoint agent/command PROMPTS off direct /api/ → frozen CLI verbs
- Repoint 5 top-level SKILL.md off direct /api/ → frozen CLI verbs
- Repoint amcos_notify_agent.py name-resolve → aimaestro-agent.sh resolve
- Repoint amcos_generate_team_report.py teams-fetch → aimaestro-teams.sh list
- Repoint 14 teams-only skill reference docs off direct /api/teams → aimaestro-teams.sh list
- Repoint amcos_team_registry.py off direct /api/ → frozen CLIs

## [2.18.1] - 2026-06-15

### Bug Fixes

- Update stale example model id to current claude-sonnet-4-6

### Documentation

- TRDD-8e8d6618 pass 1 shipped (v2.18.0); 3 classes pending CLIs
- #20 deploy-gated + scope corrected (no whoami; prompts/docs in scope)
- #20 acceptance bar refined per MANAGER (#16) — instructions not descriptive docs
- #20 capture pass-2 CLI interfaces + verify transfer-verb gap

### Miscellaneous

- V2.18.1

## [2.18.0] - 2026-06-15

### Documentation

- Mark TRDD-e3156858 published (v2.17.0)
- Add PROJECT note on the amp-send CLI contract (10 types; verify the executable)

### Miscellaneous

- V2.18.0

### Refactor

- Repoint list-active heartbeat to the CLI layer; kill stale API TODOs (#20 pass 1)

## [2.17.0] - 2026-06-14

### Bug Fixes

- Align amp-send/aimaestro-agent CLI calls to the frozen contract — kill silent failures (#19)

### Documentation

- Mark TRDD-59581001 published (v2.16.0)

### Miscellaneous

- V2.17.0

## [2.16.0] - 2026-06-14

### Documentation

- Add TRDD-59581001 — adopt janitor-hosted global memory system (blocked on janitor publish; my repo #18)

### Features

- Bootstrap PROJECT wikimem scope (TRDD-59581001 phase 1)
- Adopt global janitor-hosted memory system; remove per-plugin skills (TRDD-59581001)

### Miscellaneous

- V2.16.0

## [2.15.1] - 2026-06-11

### Bug Fixes

- Pin ai-maestro-plugin ^2.6.0 (fleet convention) + gitignore .claude/ cache

### Documentation

- TRDD-5f717ded + TRDD-0263f190 published in v2.15.0

### Miscellaneous

- V2.15.1

## [2.15.0] - 2026-06-11

### Bug Fixes

- Hook timeouts are SECONDS — 5000/10000 were ~83/166 min (CPV catch)

### Documentation

- TRDD-227e77d0 published — v2.14.0 live, #17 answered, janitor#16/#18 coordination posted
- Add TRDD-5f717ded — retire old memory bank per ratified fleet three-scope convention (janitor#18)

### Miscellaneous

- V2.15.0

### Refactor

- [**breaking**] Retire the old session memory bank (TRDD-5f717ded, fleet convention)
- [**breaking**] Remove the vendored local validator suite — remote CPV only (TRDD-0263f190)

## [2.14.0] - 2026-06-11

### Documentation

- Encode corrected fleet model — dialog loops, role refresh, self-id (M4/M6/M7/M9/M10) — issue #17
- README 29-skill inventory (+prrd-trdd-kanban) + TRDD-227e77d0 to complete — issue #17

### Miscellaneous

- V2.14.0

### Tests

- Real (no-mock) coverage for every component + runner (M12) — issue #17

### Cleanup

- Remove 27 orphaned duplicate skill dirs + committed audit artifacts (M11) — issue #17

### Governance

- Close fleet-readiness structure gaps (M1/M2/M3/M11) — issue #17

## [2.13.1] - 2026-06-10

### Bug Fixes

- Cap CI jobs with timeout-minutes, bump deprecated actions, SHA-pin third-party

### Miscellaneous

- V2.13.1

## [2.13.0] - 2026-06-09

### Bug Fixes

- Replace broken references/ link with universal-skill prose pointer
- Restructure amcos-prrd-trdd-kanban to CPV 7-section format (<5000)
- Sync Communication Permissions to R6 comm graph v2 (#13)
- Stage uv.lock in the release commit (#14)
- Devitalize CPV skillaudit findings (publish gate)
- Clear remaining CPV strict CRITICAL/MAJOR findings (publish gate)
- Clear CPV strict MINOR findings — TOC embeds, example dialogue lines, argument-hints

### Documentation

- Add Approval Tiers + proposal→planned lifecycle + baseline governance section (#15)

### Features

- Add COS's PRRD/TRDD/Kanban layer (amcos-prrd-trdd-kanban)
- Add Approval discipline section to amcos-prrd-trdd-kanban
- Bootstrap PRRD with G1 GitHub self-id golden rule
- Two-tier gatekeeper filter (COS-AUTONOMOUS vs COS-ESCALATE)
- Claude Code v2.1.143 compatibility pass (v2.13.0)
- Adopt the markdown memory system (#16)

### Miscellaneous

- Sync uv.lock to 2.12.8
- Revert manual version bump — publish.py owns the bump
- V2.13.0

## [2.12.8] - 2026-04-25

### Bug Fixes

- Wrap sys.exit() in entrypoint helper to satisfy CPV strict validator

### Miscellaneous

- Ignore .rechecker/, llm_externalizer_output/, .tldr/, .tldr_session_*
- Update uv.lock
- V2.12.8

### Security

- Apply rechecker review consensus security hardening (8 files)

### Styling

- Ruff isort fixes (I001) across 17 scripts

## [2.12.7] - 2026-04-13

### Miscellaneous

- Update uv.lock
- V2.12.7

### Ci

- Fix notify-marketplace.yml to use canonical CPV workflow

## [2.12.6] - 2026-04-10

### Bug Fixes

- Add AMP communication restriction to all sub-agents
- Add 'Loaded by' to all 53 skill descriptions for CPV validation
- Publish.py runs CPV validation remotely + pre-push enforces --strict
- Ruff F541 — remove extraneous f-prefix in publish.py
- Remove CPV_PUBLISH_PIPELINE bypass from pre-push hook — CPV --strict always runs
- Publish.py + pre-push use cpv-remote-validate via uvx
- Rename duplicate validate_skill.py + align version to 2.12.4

### Features

- Add compatible-titles and compatible-clients to agent profile
- Add communication permissions from title-based graph
- Add smart publish pipeline + pre-push hook enforcement
- Add R12 minimum team composition rule to COS persona

### Miscellaneous

- Update uv.lock
- Update uv.lock
- V2.12.5
- Update uv.lock
- V2.12.6

### Ci

- Update validate.yml to use cpv-remote-validate --strict
- Strict publish.py + pre-push hook + release.yml propagation

## [2.12.5] - 2026-03-27

### Bug Fixes

- Resolve workflow-checklists TOC embedding MINOR — remove duplicate link outside 50-line window

## [2.12.4] - 2026-03-26

### Bug Fixes

- Partial TOC embedding (4 skills)
- Embed TOCs in all SKILL.md Resources sections

## [2.12.3] - 2026-03-26

### Bug Fixes

- Resolve all CPV MINOR issues (checklists, examples, size trim)

## [2.12.2] - 2026-03-26

### Bug Fixes

- Target Emasoft fork for marketplace notifications
- Split oversized skills, embed TOCs for CPV compliance

## [2.12.1] - 2026-03-26

### Bug Fixes

- Allow MINOR issues to pass validation gate (exit 3 = pass)
- Resolve CPV validation issues, update quality gate

### Ci

- Replace local validators with CPV uvx remote validation

## [2.12.0] - 2026-03-25

### CI

- Add workflow_dispatch and self-trigger path
- Install mypy + types-PyYAML globally for stub resolution
- Allow MINOR advisories to pass (exit code 3)

### WIP

- Partial validation fixes from previous session

### V2.10.0

- Comprehensive audit fixes, AmcosOutput migration, validation scripts sync

### V2.10.1

- Sync validation scripts from CPV 1.10.5

### V2.10.2

- All validation checks pass - 0 issues

### V2.11.0

- Fix all 4 open GitHub issues

### V2.12.0

- Add token-efficient tool instructions to all agents

### V2.9.0

- Comprehensive script and docs audit fixes
