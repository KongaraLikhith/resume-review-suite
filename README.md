# Resume Review Suite

**[Download Resume-Review-Suite.md](https://github.com/KongaraLikhith/resume-review-suite/releases/download/v0.3.4/Resume-Review-Suite.md)** · [Read or copy it here](Resume-Review-Suite.md) · [ChatGPT plugin ZIP](https://github.com/KongaraLikhith/resume-review-suite/releases/download/v0.3.4/resume-review-suite-plugin-v0.3.4.zip) · [Claude plugin ZIP](https://github.com/KongaraLikhith/resume-review-suite/releases/download/v0.3.4/resume-review-suite-claude-v0.3.4.zip) · [All downloads](https://github.com/KongaraLikhith/resume-review-suite/releases/tag/v0.3.4)

## Start with one file

1. Attach the downloaded Markdown file in a private AI chat. Add the job description (JD) and a resume for a review, or the JD and career notes for a new draft.
2. Send **“Follow the attached Resume Review Suite.”**

The guide selects a workflow from your request. To change the default, add “tailor this resume”, “recheck the revision” or “prepare me for a screening call”. For a tracker update, include the latest private workbook and confirm whether the profile was submitted.

No ZIP extraction or installation is needed for this option. If the chat cannot read Markdown attachments, paste the [plain text](https://raw.githubusercontent.com/KongaraLikhith/resume-review-suite/v0.3.4/Resume-Review-Suite.md). Files, rendering and shared workbook updates depend on your chat's tools.

## Install all five workflows

In Claude, open **Plugins → Upload a plugin**. Select the unopened [Claude plugin ZIP](https://github.com/KongaraLikhith/resume-review-suite/releases/download/v0.3.4/resume-review-suite-claude-v0.3.4.zip) and click **Upload**. After installation, start a new chat with a fictional resume and job description and ask for a review. The standalone Markdown file is for chat attachments.

On ChatGPT web, open **Plugins → Add ZIP file** if your account has that option. Choose the [ChatGPT plugin ZIP](https://github.com/KongaraLikhith/resume-review-suite/releases/download/v0.3.4/resume-review-suite-plugin-v0.3.4.zip) without extracting it. Follow the review and installation prompts. Open a new chat and ask for a review. Upload the dedicated plugin ZIP here. The full source download is for development. To update an older import, select **Upload new version** if available. See [OpenAI’s import instructions](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt).

## Alternative for a single task

Download an individual ZIP from [Releases](https://github.com/KongaraLikhith/resume-review-suite/releases/tag/v0.3.4), extract it and attach its `CHAT.md` with your case files. Send “Follow the attached CHAT.md.” This option includes detailed guidance for that workflow. The individual archives also contain their supporting resources for compatible hosts.

**v0.3.4 · Preview**   |   [Setup](docs/setup.md)   |   [Changelog](CHANGELOG.md)   |   [Maintainer guide](CONTRIBUTING.md)

## Choose a workflow

| Task | What to provide | What you get |
| --- | --- | --- |
| [Audit and revalidate](skills/resume-submission-audit/SKILL.md) | JD and resume. For revisions, add the previous review or original. | Estimated ATS compatibility, JD match, evidence gaps, readiness and separate candidate feedback in chat and Word |
| [Build](skills/resume-builder/SKILL.md) | Contact details, employment dates, titles, projects, outcomes and JD | A Word resume using your approved layout or a draft with precise questions |
| [Tailor](skills/resume-tailor/SKILL.md) | JD and an original or several versions for one person | Baseline scores, recommended approach, a revised copy and formatting checks |
| [Practice](skills/resume-interview-prep/SKILL.md) | JD, resume and any screening focus | A spoken introduction, project walkthrough, role-specific questions and a mock call |
| [Track](skills/candidate-submission-tracker/SKILL.md) | Management confirmation and the private master workbook | A validated entry, follow-ups and hiring stages through placement or closure |

## Example for a recruiter

With either option you can give the assistant a specific focus.

> Review this resume against the attached JD. The recruiter emphasized hands-on WebSphere administration. Show where the candidate configured or diagnosed the runtime. Give management a readiness assessment. Give the candidate both scores and specific changes here and in a Word file.

When the candidate replies, add the revised document to the same private case.

> Revalidate this revision using the previous review. Show what changed, what remains open and anything that regressed. Give the candidate only outstanding changes with updated scores.

See [individual, project and cross-platform setup](docs/setup.md) for more prompts, model selection and capabilities.

## What changed in v0.3.4

For repeat reviews, keep the private JD rubric and reuse it with the same posting. A saved rubric fixes the criteria and weights. The calculator derives term hits from the extracted text. Management receives the review identifiers, research coverage and unresolved checks. Candidate feedback can use the same calculation directly. See the [review protocol](skills/resume-submission-audit/references/validation.md) and [feedback example](skills/resume-submission-audit/references/management.md).

The same rubric and structured evidence give repeatable calculations. Fresh model assessments, document extraction and search results can vary. The host must provide browsing for public research. Keep case files, research and review JSON out of source control.

Candidate feedback now goes through a final review, including optional advice. The Word exporter requires evidence for changes, employer verification status and balanced score deductions. It compares the generated text with the chat copy before saving. The private JSON format changed. See the [updated example](skills/resume-submission-audit/references/management.md). Hosts that cannot execute Python rely on manual checks. Model compliance and source accuracy still need review.

Each gap now points to the JD wording and the candidate’s evidence. You can see where each score lost points. Either option in an explicit OR earns full credit when supported. Reviews ignore unrelated account history and preserve the original page and bullet structure. A senior headline is assessed through scope and ownership.

“Knowledge of SQL” can match a search term. A hands-on SQL requirement needs an example of a query, change or diagnosis tied to a project. The suite checks vague phrasing, repeated bullets, role and version dates, company evidence and what the candidate personally did. When facts are missing, it asks for one concrete example.

The local checker scans DOCX and text. The assistant still needs to verify source quality, interview answers, visual formatting and whether the passage actually proves the requirement. Review the [test cases](docs/acceptance.md) before using the suite with live records.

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

[Download the blank Excel tracker](https://github.com/KongaraLikhith/resume-review-suite/raw/v0.3.4/skills/candidate-submission-tracker/assets/Submission_Tracker.xlsx) and keep a private copy outside this repository. The main sheet holds 500 entries, 24 columns and no cell formulas. Dashboard calculates follow-ups, pipeline counts and conversions. Record only the resume's stated years of experience. Keep scores and version labels in the review.

A READY assessment never creates a row. After management confirms actual submission, the tracker requests missing details and checks for duplicates across vendors. A connected editor can update a shared master with permission. Otherwise use a private local copy. See the [workbook guide](skills/candidate-submission-tracker/references/workbook.md).

## Development

The suite provides instructions and small Python utilities. The host reads documents, evaluates evidence and edits files. No server or API key is required for the included tests.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/package.py
```

Use Python 3.11 or newer. Packaging produces the standalone Markdown file, five independent archives, both plugin ZIPs, the full suite and SHA-256 checksums in `dist/`. Use fictional data in issues, tests and pull requests. Keep all private inputs and results outside this checkout.
