# Resume Review Suite

Five independent workflows for candidates and recruiting teams. Start with a job description and a resume. See what the document proves, give the candidate concrete changes, and check the revision before a manager decides whether to submit it.

**v0.1.0 · Preview**   |   [Setup](docs/setup.md)   |   [Releases](https://github.com/KongaraLikhith/resume-review-suite/releases)   |   [Changelog](CHANGELOG.md)   |   [Maintainer guide](CONTRIBUTING.md)

## Choose a workflow

| Task | What to provide | What you get |
| --- | --- | --- |
| [Audit and revalidate](skills/resume-submission-audit/SKILL.md) | JD and resume. For revisions, add the previous review or original. | Estimated ATS compatibility, JD match, evidence gaps, readiness and separate candidate feedback in chat and Word |
| [Build](skills/resume-builder/SKILL.md) | Contact details, employment dates, titles, projects, outcomes and JD | A Word resume using your approved layout or a draft with precise questions |
| [Tailor](skills/resume-tailor/SKILL.md) | JD and an original or several versions for one person | Baseline scores, recommended approach, a revised copy and formatting checks |
| [Practice](skills/resume-interview-prep/SKILL.md) | JD, resume and any screening focus | A spoken introduction, project walkthrough, role-specific questions and a mock call |
| [Track](skills/candidate-submission-tracker/SKILL.md) | Management confirmation and the private master workbook | A validated entry, follow-ups and hiring stages through placement or closure |

## Try your first review

1. [Download the source](https://github.com/KongaraLikhith/resume-review-suite/archive/refs/heads/main.zip) and extract it, or choose an individual archive from Releases when available.
2. In ChatGPT, use the installed workflow if available. Otherwise attach the audit folder's `SKILL.md` and files under `references/` or the individual archive's combined `CHAT.md`. Keep candidate files in an approved private conversation.
3. Add a JD and one resume. Try this request.

> Review this resume against the attached JD. The recruiter emphasized hands-on WebSphere administration. Show where the candidate configured or diagnosed the runtime. Give management a readiness assessment. Give the candidate both scores and specific changes here and in a Word file.

When the candidate replies, add the revised document to the same private case.

> Revalidate this revision using the previous review. Show what changed, what remains open and anything that regressed. Give the candidate only outstanding changes with updated scores.

See [individual, project and cross-platform setup](docs/setup.md) for more prompts, model selection and capabilities.

## Read the results

**ATS compatibility** estimates visible terminology and file readability. **JD match** measures evidence of the requested work. A product in a skills list can count for terminology while earning zero credit for hands-on administration. The [rubric](skills/resume-submission-audit/references/validation.md) defines each weight and the five parsing checks. Without an inspectable file, the full ATS estimate is unavailable.

| Document status | Management action |
| --- | --- |
| READY | Both estimates are at least 85 and required checks pass. Review the evidence and decide whether to submit. |
| NEEDS REVIEW | Clarify weak evidence, resolve unknown checks or revise the document. |
| NOT READY | Address the identified blocker or score below 70 before reconsidering this version. |

Scores are estimates. A missing mandatory requirement can block readiness even when both scores are high. People make submission and hiring decisions. No workflow sends applications or emails.

## Private layouts and tracking

An original resume keeps its layout. New builds use a supplied formatting example or your workspace's private layout. Without either, the builder drafts the text and requests formatting instructions. This repository includes no candidate resumes or resume templates.

[Download the blank Excel tracker](skills/candidate-submission-tracker/assets/Submission_Tracker.xlsx) and keep a private copy outside this repository. The main sheet holds 500 entries, 24 columns and no cell formulas. Dashboard calculates follow-ups, pipeline counts and conversions. Record only the resume's stated years of experience. Keep scores and version labels in the review.

A READY assessment never creates a row. After management confirms actual submission, the tracker requests missing details and checks for duplicates across vendors. A connected editor can update a shared master with permission. Otherwise use a private local copy. See the [workbook guide](skills/candidate-submission-tracker/references/workbook.md).

## Development

The suite provides instructions and small Python utilities. The host reads documents, evaluates evidence and edits files. No server or API key is required for the included tests.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/package.py
```

Use Python 3.11 or newer. Packaging produces five independent archives, the full suite and SHA-256 checksums in `dist/`. Use fictional data in issues, tests and pull requests. Keep all private inputs and results outside this checkout.
