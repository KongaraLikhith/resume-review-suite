# Changelog

## 0.3.4

- Added reusable JD rubrics, exact line checks, computed keyword hits and private review identifiers. Existing scoring weights and legacy calculator inputs remain supported.
- Added per-claim research outcomes and an execution summary. The host performs searches.
- Linked feedback to calculated losses and JD citations. Added replay and export tests.

## 0.3.3

- Added a mandatory feedback review for candidate chat, documents and revalidation, including optional recommendations.
- Updated the private feedback input schema. The exporter checks evidence anchors, employer verification disclosure, balanced rounded deductions and Word text parity before writing.
- Kept the scoring weights and decision thresholds unchanged.

## 0.3.2

- Added JD citations, alternative groups and separate itemized ATS and JD deductions.
- Scoped reviews to one candidate, protected seniority and layout decisions, and made repeated openings advisory.
- Added research and parsing disclosures, candidate feedback checks and fictional regression scenarios.

## 0.3.1

- Added a dedicated Claude plugin ZIP with all five workflows and the blank tracker. Fixed the missing Claude manifest for plugin uploads.
- Added download links and a packaging test that checks each skill and its supporting files. The scoring rules are unchanged.

## 0.3.0

- Added checks for vague wording, practical project evidence, duplicate or near-duplicate bullets and repeated openings. The same rules and local checker ship in the master file and each resume writing and review package.
- Require an employer and technology review for every role, including unchanged claims. Distinguish public corroboration, credible internal use and unknown adoption.
- Added an importable plugin archive containing all five workflows, helpers and the blank workbook. Individual ZIPs and the standalone guide remain available.
- **Scoring change** — practical claims now require a matching passage, action and location. Practical tools and technologies also need linked claim checks. Rebuild old evidence inputs and rescore both versions with rubric 0.3 before comparing changes. ATS parsing and keyword weights are unchanged.
- Existing installs and downloaded copies need a manual update. Keep private layouts and live workbooks outside the package.

## 0.2.0

- Added Resume-Review-Suite.md as a standalone release download and at the top level of the full suite archive.
- Added task selection from a JD, resume, career notes or follow-up request.
- Kept the five individual CHAT.md downloads inside their original workflow ZIPs.
- Added packaging checks for the master file and standalone workflows.

## 0.1.0

First public preview.

- Five independent workflows with shared scoring rules and separate ATS and JD estimates.
- Candidate feedback in chat and Word. Revalidation checks resolved, outstanding and reopened items.
- Original formatting locks and private layout selection for new builds.
- Confirmation before tracking, duplicate checks and a blank two-sheet workbook with 17 stages.
- Portable chat instructions, packaging, checksums and fictional regression tests.
