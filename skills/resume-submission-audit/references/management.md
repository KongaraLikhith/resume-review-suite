# Management review and candidate changes

## One JD and one resume

Use an evidence-based document assessment for human review. Do not infer that the candidate lacks a skill because the resume is silent. Do not automatically reject, submit, contact anyone or make an employment decision. Ignore unrelated personal information, name, age, career gaps, addresses and protected characteristics. Assess a job-specific constraint only if explicit, relevant and supported. Identify unknowns separately.

Start with ATS compatibility, JD fit, document readiness and the main reason. Use the matching rules in validation.md. Keep the following visible even when scores look high.

- State whether the current resume documents what the employer emphasized. Identify the strongest relevant project, exact action, demonstrated timeframe and one key missing fact. Show each essential requirement and its evidence location. Mark experience duration unknown unless the actual interval is supported.
- Map READY to “Ready for manager review”, NEEDS REVIEW to “Hold for clarification or edits” and NOT READY to “Do not submit this version”. Give the smallest next step. Separate a formatting problem from an unmet requirement. If a score is blocked only by an untested file, request the original submitted file, not a new career history.
- Recommend keep, tailor, rebuild or clarify. Prefer targeted edits for buried evidence. Recommend a ground-up rewrite only if a better verified record exists or the base is structurally unsuitable and a new layout is authorized. A missing mandatory qualification is not resolved by rebuilding.
- Give up to three decisive verification questions when needed. State exactly what evidence would resolve each hold. Include confidence and the main limit on it. Never call one resume the best of an unseen pool.

## Multiple resumes or revisions

Apply one JD matrix and the same scoring assumptions, date cutoff and equivalence rules for everyone. Keep distinct candidates and versions separate. Use a side-by-side evidence table with document IDs, JD coverage, primary evidence, missing mandatory requirements, uncertainties and next action. Compare documented evidence for the role. Do not make final hiring decisions. Generate a private feedback document for each candidate. Exclude every other candidate and all internal comparisons from each document.

If an earlier review is provided, re-read the revised resume. Use the same requirement IDs, weights and date cutoff unless the JD changed. Show initial and current scores, each old request's resolved, partial or open status, evidence locations and any new issues. Recheck protected details and formatting where applicable. Do not count keyword repetition as newly evidenced work.

## Candidate-facing output

Use the exact same ordered changes in chat and the file. Preserve wording by using one structured input. Write in the second person with a helpful tone. Give the role, one supported strength if available, and a numbered list ordered by priority. Each item names the section or bullet, what to change, why the JD needs it, and either a supported suggested line or a targeted question. Label edits as Clarify, Revise or Optional. State what to return. A confirmation request must not look like an accomplishment ready to paste. Do not require invented percentages or quantified outcomes. If no action is needed, say so in both places. Never invent gaps.

Include estimated ATS and JD scores, supported reasons for deductions and comparable previous scores when available. Exclude manager-only verdicts, speculative credibility concerns, recruiter comments, comparison data, personal contact information and unverified claims from the shareable document. Never include internal content in an output filename. Use unique filenames for each candidate. Keep evidence notes, temporary JSON and generated documents outside the skill directory.

For live reviews use python3 scripts/feedback.py --review review.json input.json Candidate_Changes.docx. Omit losses, ats, fit and adoption from the feedback input. The review provides them. Supply explanations keyed by ats and fit, then by each positive-loss row ID, for example {"ats":{"frontend":"Neither permitted framework appears in the document."},"fit":{"frontend":"The skills list gives no example of a component you built."}}. Use complete sentences. Include a safe resume location or sections searched. The exporter adds the exact JD quote and line from the ledger. Check quotations and locations for private information before sharing. For technical fixes even without a numerical loss quote the JD in the reason. Preserve adoption_note and other candidate fields. Give management the separate execution summary and report any missing research.

Only for legacy or manual inputs run `python3 scripts/feedback.py input.json Candidate_Changes.docx` using Python 3 and python-docx. The script writes a fresh DOCX and prints the corresponding chat text. Provide the printed text in the reply and attach the file. Use this input shape, omitting any absent optional fields. The action list can be empty.

```json
{"role": "Target role", "ats": 90, "fit": 76, "score_note": "The resume lists the server but does not show how you supported it.", "strength": "Supported observation", "changes": [{"type": "Clarify", "section": "Experience, most recent role", "action": "Identify the server you personally supported.", "reason": "The role requires runtime troubleshooting.", "question": "What symptom did you investigate and how did you confirm recovery?", "basis": "jd", "anchor": "Runtime troubleshooting is required."}], "next": "Return the revised resume or answer any open questions.", "adoption": "unverified", "adoption_note": "No dated employer source was available.", "jd_text": "Runtime troubleshooting is required.", "losses": {"ats": [{"lost": 10, "reason": "merged headings in extracted text"}], "fit": [{"lost": 24, "reason": "missing runtime troubleshooting evidence"}]}}
```

For a supported change use the key "suggestion" instead of "question". Only use "Clarify" with a question. Include "sample":true for fictional demonstrations only. Use the requested format when possible. If PDF is requested, convert the DOCX to PDF in a private output directory. If the script cannot run, use available document tools to create matching Word or PDF feedback. Inspect every rendered page and compare extracted text with the chat feedback. Correct clipping, omitted content, wrong contact information or mixed candidates before delivery. If neither file can be produced, deliver the complete chat changes and state the actual limitation.

## Recruiter focus and handoff

Accept an optional recruiter note alongside the JD such as “WebSphere administration is the focus, deployment alone is insufficient.” Capture its source and use it to prioritize proof and follow-ups. Do not turn an informal preference into an automatic disqualifier. If a note conflicts with an explicit requirement, surface the conflict and ask which controls before treating it as settled. Never require a note to start.

When the user asks for a blind first pass, use neutral labels in the management view and omit names, photos, personal links and contact fields from the comparison. Still check whether contact fields parse. Do not promise complete anonymization of a distinctive career history. Use the same evidence standards for all candidates.

On a revision check, pair each action with the previous section and its new location. Candidate feedback should include only unresolved or newly discovered items. A corrected issue should not keep reappearing. For comparable reviews include prior_ats, prior_fit and comparison_valid=true. Supply null for unscorable fields. Omit misleading prior comparisons. Include a short score_note explaining deductions or unavailable checks.

Before export, compare all candidate-facing fields against this case. Remove private notes and unrelated facts. Use losses for the actual deductions. Keep score_note qualitative. Include the exact JD phrase and evidence location in each requested technical fix. Separate optional advice from submission requirements. Reopen the Word document and compare it with the chat feedback.

## Required export gate

Run the feedback helper before delivery, including for optional items. On rejection fix the underlying evidence or remove unsupported advice and rerun. Never bypass a failed check with a manually composed file. Use manual review only when execution is unavailable.

- Copy unrounded ats and jd (as fit) and every positive lost value from the respective calculator breakdown. Add a short candidate-safe reason to each. Use an empty list for a perfect score. For null scores provide unavailable keyed by ats or fit with the reason. Do not repeat numeric losses in prose.
- Specify adoption as verified, partial, unverified, unavailable or not applicable. Give a candidate-safe adoption_note describing the actual scope and limitations.
- Each change needs a private basis and anchor. Use jd with an exact quote from jd_text, request with a quote from instructions, or limit with the exact requested cap from either. For defect give the specific issue and location, for parse the actual extraction failure, for scope the ownership evidence, for timeline the dated use window and release or migration evidence. Check meaning manually, including whether a quoted limit applies and whether consent exists for a layout change. Keep distinct issues in separate items.
- Only use private fields for evidence. The helper checks supplied data and common wording patterns. It cannot establish the truth of source claims or detect every paraphrase. Review all candidate text against the actual source before delivery.
