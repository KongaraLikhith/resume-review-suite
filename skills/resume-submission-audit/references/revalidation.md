# Resume revalidation

Use this workflow when asked to revalidate, check a resubmission, review V2/V3, compare an updated resume with prior feedback, or confirm previously requested corrections. This is a mode of the submission audit. Run it without rewriting the file.

## Establish what to compare

- Use the same candidate's revised resume and target JD. Look for the earlier review, prior candidate feedback, and previous resume in the current authorized context. Confirm the identity, role and order of versions. Never assume a candidate match from similar names. Avoid mixing applicants or comparing the wrong requisitions. Ask a targeted question if the versions are ambiguous.
- Prefer the original reviewer requests. Accept them as chat text, Word or PDF. With feedback alone, recheck the requests against the new file. Do not invent original scores, wording or format comparisons. With two resumes but no earlier review, reconstruct the initial audit under the same rubric and label it reconstructed. Distinguish inferred gaps from changes actually requested.
- With only a new resume and JD, run a fresh audit immediately. State that prior changes cannot be verified without the earlier review or version. Do not claim improvements. Without a JD, verify specific edits when possible, leave JD fit and ATS unavailable, and ask for the JD for a submission assessment.
- Assign stable identifiers to initial review items (R01, R02, etc.). Keep each request separate, including prior resolved issues. Maintain the same identifiers across rounds. Reuse the earlier review's dates and weights for a fair comparison. If the JD, rubric or scoring cutoff changed, flag the new baseline. Do not calculate misleading deltas. If both files are available, optionally rescore both against the new JD and clearly identify that comparison.

## Verify the changes

1. Apply the full quality review to the revision. Do not resolve generic wording by replacing it with another proficiency label or moving a keyword to Skills. Recheck each actual action and company timeline. Read the whole revised file afresh, including extracted text, headers and rendered layout. Reapply the normal evidence, technical, career, ATS and mandatory checks. A prior score and a candidate's assertion that everything was fixed are not proof.
2. For each prior request identify the original gap, what would resolve it, and the current employer, section and bullet. Cite a short piece of evidence or specify where it was sought if absent. Look for moved or paraphrased evidence. Keyword insertion alone cannot prove hands-on work. Do not accept unexplained title, date or project changes as improvements. Distinguish confirmed corrections from unexplained changes. Check the locked original as well as the last revision when available.
3. Mark **Resolved** for evidence meeting the full request, **Partial** for only some of it, **Open** for none, and **Unverified** if an input or factual confirmation is missing. Mark **Reopened** when a previously resolved problem returns. A new defect gets a new ID. **Retired** is reserved for an explicitly withdrawn or superseded request with a reason. Never count it as fixed. Confirm closure for every compound request component before calling it resolved.
4. Recheck for regressions, including a lost critical example, inflated scope, formatting drift, broken contact links, altered facts or an unsupported new metric. Record each once. Identify duplicate or unchanged submissions. Retain earlier closed items for future checks.
5. Recalculate current JD fit and ATS independently using the validation reference. Run the reconciliation helper below. Report score changes in points only if comparable. A higher score or all prior requests closed cannot override a new blocker. Any open P1 prevents READY. Use the normal verdict gates for the current file and leave the decision with management.

## Return two views

**Management in chat** — Lead with current readiness, before and after scores, comparable changes, and the deciding reason. Summarize resolved, partial, open, unverified, reopened, retired and new counts. Show one row per request with ID, priority, original request, status, updated evidence location and next step. For further rounds preserve request text, current state, document labels, cutoff and rubric in the chat record. Show any change to the JD and any missing comparator. Distinguish issues closed this round from earlier closures.

**Candidate in chat and Word** — Use the feedback workflow in management.md. Include only outstanding changes and necessary questions that the candidate can act on. Include current ATS compatibility and JD match estimates, reasons for deductions and comparable previous scores. Leave out resolved items, internal IDs and management notes. Do not repeat an entire earlier request when only one detail is missing. If all candidate tasks are clear, say no additional edits are requested, without implying client approval. Keep internal file-access tasks with the reviewer. Never send or publish the report automatically.

## Reconciliation helper

Use `python3 scripts/revalidate.py < private-comparison.json` in the skill folder with a private input path outside it. Use the same logic manually if code execution is unavailable. Build snapshots from reviewed evidence. The helper checks completeness and calculates changes. It cannot determine whether a claim is true. Never use its output as the candidate document. Use nonidentifying case IDs. Do not store working files in a skill or public folder.

```json
{
  "previous":{"case":"C1","version":"V1","jd":"J1","rubric":"A","cutoff":"2026-10","ats":91,"fit":72,"items":[
    {"id":"R01","priority":"P1","request":"Document production runtime use","status":"open","location":"Skills","evidence":"Server named only","next":"Request a real deployment example"}
  ]},
  "current":{"case":"C1","version":"V2","jd":"J1","rubric":"A","cutoff":"2026-10","ats":91,"fit":86,"items":[
    {"id":"R01","priority":"P1","request":"Document production runtime use","status":"resolved","location":"Recent role, bullet 2","evidence":"Identified the runtime, deployment action and recovery check"}
  ]}
}
```

Use null for unavailable scores. Use unique uncertainty labels for unknown comparison settings so deltas are suppressed. Supply every ID on each round. Use lowercase resolved, partial, open, unverified or retired for current status. Include next for outstanding entries and retirement_reason for retired entries. The helper derives new and reopened from ID history. Resolve mismatches before reporting. Do not assume access to prior sessions. Accept the previous management table or issued feedback on a later call.
