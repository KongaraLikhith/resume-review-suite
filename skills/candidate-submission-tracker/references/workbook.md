# Excel record contract

Submission Tracker contains headers in B6:Y6 and 500 entry rows from 7 to 506. Only Dashboard contains formulas. The entry columns in order are

Submission ID | Submission Date | Requisition ID | Company Name | End Client | Implementation Partner | Vendor Name | Candidate Name | Email | Phone Number | LinkedIn | Role | Job Location | Employment Type | Years of Experience | Submitted By | Current Status | Last Updated | Next Follow-up Date | Comments | Interview Date | Offer Date | Placement Date | Closure Reason

Preserve IDs, phone, years, links and all free text as literal text, including leading zeros and plus signs. Prevent spreadsheet formula interpretation. Use real Excel date values for dates. Skip blank slots when reading. Resolve a partially filled row without an ID before proceeding. When full, do not overwrite rows or append beyond the dashboard range. Extend the table, dropdowns, formatting, count ranges and unique email helpers together in a verified copy or request a new master.

Use one of the following stages. Each update appends a dated note in Comments and changes Last Updated. Preserve the original submission date and previous milestones. When scheduling a further interview retain prior rounds in Comments. Never infer a stage, interview completion or offer from elapsed time.

- Active stages include Submitted, Awaiting Feedback, Shortlisted, Screening Scheduled, Screening Completed, Interview Scheduled, Interview Completed, Selected, Offer Received, Offer Accepted, On Hold.
- Closed stages include Placed, Rejected, Withdrawn, Position Closed, Offer Declined, Offer Rescinded. Clear follow-up on closure. Require a closure reason except on placement. Confirm any reopening and preserve the previous closure in history.
- Record actual or scheduled interview dates, offer and placement dates when applicable. Confirm conflicting or future actual dates. Ask for a next follow-up for active cases when useful. Never invent a due date.

## Validator

From the skill folder run `python scripts/tracker.py < /private/request.json > /private/row.json` in an approved private working directory. The script checks and prepares values only. Never send its output to public logs. Pass these keys in the input object.

- `confirmed` must be boolean true derived from the management response for an add, or an already verified submission for an update.
- `action` is add or update. Supply `existing` as the latest full list of occupied records keyed by exact column names, empty only for a blank workbook. Use strings and YYYY-MM-DD dates. Omit empty fields.
- `fields` is the new record or a patch including Submission ID and Last Updated. Pass only the new note as Comments. The helper appends the existing history. Resolve flagged identity corrections, ambiguous duplicates and reversals with management separately before any manual edit.
- Apply the validated mapping using a native spreadsheet editor. On an update locate by ID and compare the row with the snapshot again. If storage is read-only or an identical retry is detected, do not create another row. Keep backups and temporary data under organizational retention and access rules.

The dashboard counts submissions by ID, unique nonempty email addresses, active cases, due and overdue follow-ups, interviews and offers recorded through today, and current placements. Date counts alone do not prove attendance. Unclassified rows indicate missing or invalid stages. On a shared file, use an authorized version-checked edit or check-out. Never overwrite a newer copy with a stale local file.
