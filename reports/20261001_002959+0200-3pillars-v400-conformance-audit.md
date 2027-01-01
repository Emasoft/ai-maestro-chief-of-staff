# 3-pillars v4.0.0 conformance audit — ai-maestro-chief-of-staff

Arbiter: design/specs/3-pillars-spec.md @ Emasoft/ai-maestro a40fdce19 (spec-version 4.0.0).
Scope: READ-ONLY. design/ corpus + governance-teaching surfaces. Repo HEAD at audit: aba8b73 (2026-09-29).

## Verdict: 1 finding

## Zone check (3P-ZON-01/02/04) — PASS
design/ carries proposals/ tasks/ archived/ refused/ + requirements/. refused/ empty (allowed).

## Column vocabulary (3P-KAN-01 + 3P-KAN-20) — PASS
complete x20, published x9, completed x2, superseded x1, backburner x1 — all legal. Grandfathered: 0 (backburner card entered 2026-08-25).

## failed-as-open (3P-ZON-06) — PASS (on-disk)
0 cards with `column: failed`. The 3P-ZON-06 defect is in TEACHING (F1 below), not on-disk.

## Teaching surfaces — 1 finding

### F1 — `failed` listed among terminal/frozen columns (3P-ZON-06)
agents/ai-maestro-chief-of-staff-main-agent.md:1050:
> "never edit it on a terminal (`complete` / `published` / `failed` / `superseded`) TRDD — those are frozen"

`failed` is OPEN and retryable (3P-ZON-06): it stays in tasks/, returns to dev/design when its cause is fixed, and is never auto-archived. Listing it in the frozen set teaches the COS to treat a retryable card as terminal — the exact misread 3P-ZON-06 exists to prevent, on the one role whose job is authority over card states. Suggested fix: drop `failed` from the parenthetical, or annotate: "(`complete` / `published` / `superseded`; `failed` is OPEN and stays editable per 3P-ZON-06)".

## Conformant (recorded, not findings)
- `min-approval-requirement:` taught as the live field (main-agent:1028-1030).
- refused/ vs archived/ distinction taught correctly (main-agent:394); 22-column current.
- design-document-protocol.md:291 mkdirs design/refused.
- `approval-tier:` never taught as a live numeric decode table (pattern 2 clean).

## NOTE (context, actionable outside this audit's pattern list)
main-agent:987,994,1040 cite `~/.claude/rules/trdd-approval-tiers.md` (§D3) as live authority; that file no longer exists on this host (superseded by governance-trdd-kanban.md; only a .bak remains). The autonomous-agent persona already debunks this ghost explicitly. Same ghost pointer exists in integrator main-agent:630,637 and programmer main-agent:533.
- conforms-to-spec stamp: absent (allowed per 3P-VER-02).

*Audit by the Claude responsible for the integrator project's integration work (INTEGRATOR role), on the hub session's (ai-maestro-9b) fan-out directive, 2026-10-01.*
