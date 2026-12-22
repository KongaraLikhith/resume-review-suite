# Setup for candidates and recruiting teams

## Option 1 · One file for every task

[Download Resume-Review-Suite.md](https://github.com/KongaraLikhith/resume-review-suite/releases/download/v0.3.3/Resume-Review-Suite.md). In a private chat, attach it with the JD and a resume or career notes. Send **“Follow the attached Resume Review Suite.”** Use the [readable copy](../Resume-Review-Suite.md) if you prefer to paste the instructions.

- A resume and JD start a review. Say “tailor it” to request a rewrite.
- Career details and a JD start a new draft. Supply an approved layout for a finished Word file.
- Add a revised resume in the same case and say “recheck”. In a fresh chat also supply the earlier review.
- Ask for a screening call or mock interview to practice.
- Attach your private workbook only for tracking or reports. No spreadsheet is required for resume work.

A file attachment applies to that conversation. The guide includes an optional local Python checker. No other download is required. The assistant follows the same checks manually if it cannot execute code. Document and spreadsheet operations require appropriate tools.

## Option 2 · Individual CHAT.md files

Download one of the [five individual workflow ZIPs](https://github.com/KongaraLikhith/resume-review-suite/releases/tag/v0.3.3). Extract the ZIP and attach its `CHAT.md` with the case files. Send **“Follow the attached CHAT.md.”** The full source archive contains the master Markdown file and the source workflows. The individual ZIPs provide the generated `CHAT.md` files.

If your host supports importing a skill, use the complete individual package or extracted directory in the accepted format. Keep its resources beside `SKILL.md`. Start a new session and request it by name.

## Option 3 · ChatGPT plugin

Download the [Plugin ZIP](https://github.com/KongaraLikhith/resume-review-suite/releases/download/v0.3.3/resume-review-suite-plugin-v0.3.3.zip). On ChatGPT web use **Plugins → Add ZIP file** where available. Import the unopened ZIP. Check for all five workflows, then try a fictional case in a new chat. If a previous version is installed, use **Upload new version** where offered. A downloaded copy cannot update itself. Permissions vary by workspace. If import is unavailable use the standalone file or an individual workflow. See [the official upload guide](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt).

## Option 4 · Claude plugin

In Claude, open **Plugins → Upload a plugin**. Select the unopened [Claude plugin ZIP](https://github.com/KongaraLikhith/resume-review-suite/releases/download/v0.3.3/resume-review-suite-claude-v0.3.3.zip) and click **Upload**. After installation, start a new chat with a fictional resume and job description and ask for a review. The standalone Markdown file is for chat attachments.

## ChatGPT Project

1. Create a restricted project for the authorized reviewers. Keep cases with different access requirements in separate projects.
2. Add `Resume-Review-Suite.md` as a project file. Set the following project instruction once.

> Follow Resume-Review-Suite.md for recruitment requests. Use only the candidate and requisition identified in this chat. Ask only for missing essentials.

Start a new chat per case. Keep the management review for later revisions. Store any approved layout privately. Never use candidate resumes as shared instructions.

### When only Instant is visible

Check the model picker in a new individual chat and in the project using the same account. Review workspace settings and available models with the owner. If a preferred model is available only in an approved separate chat, attach the same instructions there. No workflow forces a model. On a shorter-context chat, run evidence extraction, assessment and document review in separate passes while carrying the same requirement IDs. Verify that the actual output file was inspected.

See OpenAI's [model selection](https://help.openai.com/en/articles/20001354-choosing-a-model-in-chatgpt), [Projects](https://help.openai.com/en/articles/10169521) and [skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) guidance for current availability.

## Other hosts

- **Claude, Gemini or other file chats** — Attach the master Markdown file or an individual CHAT.md as instructions or paste it into a private workspace. Ask the host to apply the full rubric. Supply the relevant files separately. This is a portable prompt workflow. Native import support varies.
- **Codex and compatible clients** — Copy a complete skill directory under an approved skill discovery folder such as `~/.agents/skills/` for personal use or `.agents/skills/` in your private project. Keep the directory name. Start a new session and invoke the skill by name.
- **Limited environments** — Use the documented arithmetic when code cannot run. Return candidate feedback in chat if file export is unavailable. Never claim a rendered check, shared edit or file attachment without verification. Scripts consume structured, reviewed evidence. They do not infer qualifications from raw documents.

## Optional prompts for installed skills

| Goal | Request |
| --- | --- |
| Build | Use $resume-builder with these contacts, employers, titles, dates, tools and project outcomes. Show how responsibility evolved. Use the approved private layout. |
| Tailor | Use $resume-tailor. Score my variants first. Choose the strongest evidence for this JD. Preserve employers, dates, projects, titles and formatting. |
| Audit | Use $resume-submission-audit. Identify the top two duties. Give management the evidence and a separate candidate Word file with scores and edits. |
| Recheck | Revalidate V2 against this previous review. Reopen any regressions. Keep the JD and cutoff unchanged. |
| Screen | Use $resume-interview-prep for a 15-minute recruiter call. Ask one question at a time and wait for my response. |
| Track | Management has confirmed actual submission for this requisition. Use $candidate-submission-tracker. Check the existing master and ask me only for missing details. |
| Follow up | List overdue active submission IDs grouped by submitter. Do not change the workbook. |

## Storage

For local Excel, save the returned workbook privately and use that latest copy for the next update. For OneDrive or SharePoint, choose one restricted master and use a connected editor with authorized write access and version checking. With both, keep local downloads as dated snapshots. This package contains no cloud credentials or background synchronization service.

Check every candidate-facing file before sharing. Do not include rankings, private review notes or other candidates' information. Follow company access and retention rules. Never upload private records to a public issue, repository or release.
