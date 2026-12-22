# Matching and submission rules

Use the entire job description (JD), recruiter notes and the actual exported resume. Do not score a file that cannot be read. Do not give a JD-specific score without a JD. Treat missing inputs as NEEDS REVIEW unless an actual delivered file is corrupt, then use NOT READY. A general resume may be produced without a JD. Label its match unavailable.

## Evidence matrix

Record requirement, priority, exact wording or accepted equivalent, required duration, demonstrated duration, role and bullet location, status and severity. Identify one to three primary duties. Honor explicit assessment percentages within the relevant group and normalize to 100% there. Otherwise weight primary requirements twice other required items within a group. Apply AND, OR and exclusions before scoring. Treat allowed alternatives as a single requirement. Never multiply credit for synonyms or repeated mentions. Distinguish critical (essential), mandatory, preferred and optional. Omit unrelated boilerplate. Never use protected personal characteristics or infer eligibility from contact data.

For hands-on requirements use Strong = 1, Partial = 0.5, Transferable = 0.25, Keyword only = 0, Not demonstrated = 0, Requires validation = 0. A documented equivalent explicitly accepted by the JD can be Strong. Related experience with a different required product is Transferable at most. Apply Partial only when there is actual evidence. For knowledge-only requirements, assess the evidence appropriate to the request. Separate documented deficits from missing documentation. Count the union of supported intervals, separately for overall experience, relevant experience and specific technology use. Use inclusive calendar months for month-level dates, current month for Present, preserve partial dates and report uncertainty at cutoffs. Do not credit a tool with a whole job's tenure absent supporting dates.

## Two independent estimates

Use `scripts/score.py` with a local JSON input or the same arithmetic. JD fit uses required technical competencies 30, relevant experience 20, duties and ownership 15, additional tools 10, preferred qualifications 5, domain 5 and education or credentials 5. Assign each unique criterion to one group only. Normalize applicable weight out of 90 to 100. Show group points earned and available. Calculate required, preferred and relevant experience match separately as weighted coverage within those subsets, or N/A for an empty subset.

Estimate ATS compatibility independently from natural, visible, extractable terminology (50 points) and parsing (50 points). Score JD terms as present or absent using approved aliases and exact wording where required. Weight essential terms twice when explicit weights are absent. Assess five parsing checks equally using the actual output. Check selectable text, reading order, contact and job/date association, headings and bullet separation, and absence of invisible stuffing or duplicated artifacts. A failed check earns zero. Unknown parsing checks mean the ATS score is unavailable. A skills-only mention can earn term coverage without earning experience credit. Never use an ATS score as a probability of an interview or a proprietary vendor score.

For a projected score, rescore a separate proposed revision with confirmed edits only. Label as simulated and state assumptions. If no revised document can be extracted, omit the projection. Do not invent an increase.

## Decision gates

Use the worst applicable verdict. Never average the two scores. Apply thresholds to unrounded values.

- NOT READY for a JD fit or available ATS result below 70, a completely absent core capability, a known hard disqualification, a confirmed impossible date/stack, a contradicted claim, a changed protected field, a demonstrated formatting violation, or a corrupt output.
- NEEDS REVIEW for any score from 70 to below 85, an unavailable required check, keyword-only or insufficient primary depth, an unproven mandatory requirement, materially unsupported ownership or adoption, or missing applicable baseline. A high score never clears a blocker.
- READY only if both scores reach 85 and all mandatory criteria, protected facts, applicable layout checks and evidence checks pass. Missing optional skills or a harmless isolated repetition do not block release.

Verify every protected string and actual output, including contact links, project names, titles, employers, dates, credentials and order. Check career progression, duplication, accuracy, grammar, company and tool history, project architecture, and measurement evidence. Distinguish verified company use from candidate use. A dated company source alone cannot establish a candidate's participation. Candidate-confirmed internal use with credible chronology can suffice when public evidence is unavailable. Record uncertainty on material claims. For an incoming resume use the received file itself. An earlier version and reference-template comparison are N/A unless the user requests verification of a revision or a ground-up build. For such comparisons verify the applicable original, template or career record separately. Never require a fictitious promotion. A score does not replace these checks.

## Calculator input

Run `python3 scripts/score.py < evidence.json` relative to the skill. Use an ordered boolean list for the five parsing checks above, or null entries when unknown. Use lowercase group keys technical, experience, duties, tools, preferred, domain, credentials. Mark preferred items required=false. Supply explicit positive weights in place of the default 2 or 1 as needed. Include a location for every practical example. Example with one requirement only

```json
{"requirements":[{"id":"runtime","group":"technical","status":"keyword only","primary":true}],"terms":[{"present":true,"primary":true}],"parse":[true,true,true,true,true]}
```

### Reproducible review protocol

For live assessments use the frozen review path. Legacy single-input examples below are arithmetic demonstrations only. Work privately. The assistant prepares the files. Never ask a candidate for JSON.

1. Read the JD first. Use one stable lowercase ID per distinct competency. Consolidate repeated wording and explicit OR alternatives, split AND requirements, exclude inferred and optional items. Classify explicit job technologies as technical, supporting tools as tools, responsibilities as duties, minimum duration as experience, sector as domain, education as credentials and preferences as preferred. Do not score the same competency again under duties. Set required from explicit wording. Select up to three primary criteria only from stated priorities or central duties. Record the reason. Default to ordinary weight when unclear. Explicit numeric overrides need weight_quote. Use only approved aliases or complete interchangeable options in a terms list. Empty terms exclude that criterion from keyword scoring. Preserve punctuation in product names.
2. Run python score.py --freeze < plan.json > rubric.json before grading evidence. Example plan on a single JD line

    {"jd_text":"Required: Angular or React","criteria":[{"id":"frontend","line":1,"quote":"Angular or React","group":"technical","required":true,"terms":["Angular","React"]}]}

3. Reuse the identical rubric for this requisition and all revisions. Store it with the private case or return it privately to management for reuse. Never send the case ledger to the candidate. If unavailable in a new chat, disclose fresh extraction and do not assert comparability. If requirements change, freeze a new rubric and rescore both versions. Compare rubric_id first, then case_id and per-row evidence to explain drift.
4. Check actual browsing access. When available research every listed employer and technology during the claimed period before delivery. Use only public company and product details in queries. In each claim record research with query, finding and result (corroborated, inconclusive or blocked). For corroborated use release_source and adoption_source URLs, release and adoption months, plus research.release_published and research.adoption_published in YYYY-MM-DD. Read the dated sources and distinguish publication from actual use. An unsuccessful search is inconclusive. A failed tool call is blocked. With browsing unavailable or restricted record limitation. Never manufacture a lookup. The calculator checks supplied records and does not browse.
5. Run python score.py --review rubric.json < case.json > review.json using actual extracted text. Example with unknown parsing

    {"resume_text":"Skills: React","evidence":{"frontend":{"status":"keyword only","evidence":"Skills: React","location":"Skills"}},"claims":[],"no_claims_reason":"No employer attribution","browsing":"unavailable","limitation":"No web tool","parse":[null,null,null,null,null],"layout":"unavailable"}

Use evidence keyed by criterion ID with status and the evidence fields below or alternatives. Include searched with actual sections searched for absent evidence. Pass layout as checked, failed or unavailable and parse_notes keyed by failed check name. Review every matched term for context. Only use the resume's visible reading order. Report execution to management, including rubric ID, case ID, checked and unresolved claim counts, dated sources, timeline and architecture limits, parsing results, rendered layout and manual steps. For every deduction show the exact JD quote and line plus resume excerpt and location or sections searched. Parsing defects use the actual location. Give one clear sentence per loss. If execution is unavailable do the same review manually and label the scores manual and non-replayed. Do not imply reproducibility across independent model extractions.

### Traceable scoring

For live reviews supply jd_text and each row’s exact jd_quote and jd_location. A failed citation check requires correcting the evidence before scoring. Older illustrative inputs without jd_text skip that check. Verify the location and meaning manually. Set required explicitly on each row. Keep optional and inferred items outside scoring. Use one unique ID per requirement and one per term group.

For OR use alternatives on one requirement, with a list of separate objects containing status and each branch’s own evidence, location, section and claim_ids as applicable. Do not put evidence on the parent. For compound branches evaluate all components together before assigning branch status. The strongest validated branch wins. choices reports its zero-based index. For the corresponding term row use "any_of":[true,false] in place of "present". Both alternatives share one weight. Review breakdown.jd and breakdown.ats separately. Null ATS breakdown means the estimate is unavailable.

### Checking a file

Run the included score.py from its directory in a trusted environment. Read only the intended private case. Use `python score.py --scan resume.docx` for a wording pass and `python score.py --resume resume.docx < evidence.json` for the full calculation. Plain text and Markdown are supported. For PDF, first extract text privately with one bullet per line and inspect the rendered pages separately. For a pasted resume omit file parsing points unless actually verified. The assistant prepares the private evidence input. Never require the candidate to write JSON.

Use `requirements` with unique IDs and groups technical, experience, duties, tools, preferred, domain or credentials. Status is strong, partial, transferable, keyword only, not demonstrated or requires validation. Mark preferred items required=false. Use explicit numeric weights where stated. Pass visible `terms` with boolean present and an optional primary or weight. Supply `parse` as the five ordered booleans from the scoring rules or use null for any unknown check.

For practical criteria supply the exact full project or experience paragraph, section, location and the relevant technology claim IDs. Technical, duties and tools default to hands-on. Set hands_on=true for other practical criteria too. Use false only for a genuinely nonpractical requirement and quote the JD in knowledge_requirement for those exceptions. Require skill-specific evidence even if the same bullet supports another tool. Check that the passage supports the supplied strength. A practical claim without a full matched quote or named action must be rechecked. Check verb exceptions manually and record the reason. Use the exact spelling in the quote for technology and validate aliases independently.

Pass every employer and tool pairing in claims, including non-JD technologies. Use unique IDs, one version per entry. Use YYYY-MM only for precise dates, with the assessment cutoff as the end of ongoing roles. Keep original date strings under protected. Omit unknown fields. The adoption date represents the documented deployment period, not simply when an article was written. Include dated sources and a candidate basis. For credible private use provide internal_confirmation as a separate evidence note. Use architecture=checked only after inspecting the described system. Example using fictional product names, dates and source identifiers

```json
{"protected":["Example Company"],"requirements":[{"id":"runtime","group":"technical","primary":true,"status":"strong","section":"experience","location":"Example Company, bullet 1","evidence":"Resolved failed connections by rotating SampleRuntime credentials and verifying recovery.","claim_ids":["C1"]}],"terms":[{"present":true,"primary":true}],"parse":[true,true,true,true,true],"claims":[{"id":"C1","employer":"Example Company","technology":"SampleRuntime","start":"2021-03","end":"2023-09","release":"2020-01","release_source":"Sample release record","adoption":"2022-04","adoption_source":"Sample dated employer record","use":"2022-09","candidate_basis":"Example Company, bullet 1","architecture":"checked"}]}
```

For JSON-only input provide resume_text containing the actual extraction. Use the applied statuses, issues and gate, then perform the human checks. The checker uses supplied evidence and dates. It does not browse, verify source authenticity, discover every technology, understand all English verbs or inspect page geometry. Missing or conflicting data must be resolved before sign-off. Never clear an issue by changing a label alone. Use rubric 0.3 for comparisons and rescore both files if the prior rubric differed.
