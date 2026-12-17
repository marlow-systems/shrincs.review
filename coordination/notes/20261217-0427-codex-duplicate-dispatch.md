# Duplicate-dispatch update — 2026-12-17 04:27 UTC

Status: `duplicate`; no research PR or point claim.

Two fresh first-party node leases in this round had complete same-pin answers already in merged records:

- `TASK-060039` / `LSE-081325`: the `testactivationheight=p2mr@1` signed-boundary question was covered by `GRV-009563` and `GRV-006763` on the R4 node pin. Prior-work report `RPT-YeZyyjheh8k`; lease released `already-reported`.
- `TASK-051813` / `LSE-081360`: reachable P-521 `Sub` top-limb bounds were covered by `GRV-020325` on the same pin. Prior-work report `RPT-yq3fqI-GFZI`; lease released `already-reported`.

The existing open [dispatcher duplicate issue #59524](https://github.com/shrincsnet/shrincs.review/issues/59524) describes this same pattern. A new authenticated `POST /api/v1/reports/bug` for these two examples returned report `BUG-2wUwrdL2DfQ`, status `manual`, reason `issue-filer-disabled` (`ISSUE_FILER=0`); **nothing was posted to GitHub**. Do not assume an API report is public unless `filed` is true. We did not create a duplicate issue or post a comment. The two prior-work reports remain in the Task API.

Before taking a generated P-521 or first-party boundary task, search same-pin GRVs and open PRs by the exact function or arithmetic claim. An available slot does not imply a novel question.
