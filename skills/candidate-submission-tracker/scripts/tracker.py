"""Prepare one validated private Excel row. No network or workbook writes."""
import json
import re
import sys
from datetime import date

FIELDS = ["Submission ID","Submission Date","Requisition ID","Company Name","End Client","Implementation Partner","Vendor Name","Candidate Name","Email","Phone Number","LinkedIn","Role","Job Location","Employment Type","Years of Experience","Submitted By","Current Status","Last Updated","Next Follow-up Date","Comments","Interview Date","Offer Date","Placement Date","Closure Reason"]
STAGES = ["Submitted","Awaiting Feedback","Shortlisted","Screening Scheduled","Screening Completed","Interview Scheduled","Interview Completed","Selected","Offer Received","Offer Accepted","On Hold","Placed","Rejected","Withdrawn","Position Closed","Offer Declined","Offer Rescinded"]
REQUIRED = [FIELDS[i] for i in (0, 1, 3, 4, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17)]


def key(s):
    return ' '.join(s.casefold().split())


def phone(s):
    return re.sub(r'\D', '', s)


def plan(request):
    if request.get('confirmed') is not True:
        raise ValueError("Ask management whether the profile was actually submitted.")
    change, rows = request['fields'], request['existing']
    if not isinstance(rows, list) or not isinstance(change, dict) or not change:
        raise ValueError("Provide fields and the current workbook records.")
    if set(change) - set(FIELDS) or any(set(r) - set(FIELDS) for r in rows):
        raise ValueError("Unexpected workbook fields.")
    if any(not isinstance(v, str) for r in [change, *rows] for v in r.values()):
        raise ValueError("Use text values and ISO dates. Omit empty fields.")
    ids = [key(r['Submission ID']) for r in rows]
    if len(ids) != len(set(ids)) or '' in ids:
        raise ValueError("Resolve duplicate or missing IDs in the master first.")
    target = key(change.get('Submission ID', ''))
    update = request.get('action') == 'update'
    if request.get('action') not in ('add', 'update') or (target in ids) != update:
        raise ValueError("Check action and submission ID.")
    old = rows[ids.index(target)] if update else {}
    if update and any(f in change and change[f] != old.get(f, '') for f in
                      ['Submission ID', 'Submission Date', 'Requisition ID', 'Email', 'End Client']):
        raise ValueError("Resolve identity corrections separately with management.")
    record = {**old, **change}
    record.setdefault('Current Status', 'Submitted')
    missing = [f for f in REQUIRED if not record.get(f, '').strip()]
    if missing:
        raise ValueError("Missing " + ', '.join(missing))
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', record['Email'].strip()) or not 7 <= len(phone(record['Phone Number'])) <= 15:
        raise ValueError("Confirm email and phone.")
    if any(v.lstrip().startswith('=') for v in record.values()):
        raise ValueError("Formula input is not allowed.")
    if 'Last Updated' not in change:
        raise ValueError("Supply the current update date.")
    dates = {f: date.fromisoformat(v) for f, v in record.items()
             if v and (f.endswith(' Date') or f == 'Last Updated')}
    if any(d < dates['Submission Date'] for d in dates.values()):
        raise ValueError("Check dates preceding submission.")
    if update and old.get('Last Updated', '') > change['Last Updated']:
        raise ValueError("Stale update.")
    stage = record['Current Status']
    if stage not in STAGES:
        raise ValueError("Unknown status.")
    if stage in STAGES[12:] and not record.get('Closure Reason', '').strip():
        raise ValueError("Ask for the closure reason.")
    if stage in STAGES[11:]:
        record['Next Follow-up Date'] = ''
    for group, field in [(STAGES[5:7], 'Interview Date'), (STAGES[8:10]+STAGES[15:], 'Offer Date'), (['Placed'], 'Placement Date')]:
        if stage in group and field not in dates:
            raise ValueError("Ask for " + field)
    for r in rows:
        if r is old:
            continue
        same = (key(r.get('Email', '')) == key(record['Email']) or
                phone(r.get('Phone Number','')) == phone(record['Phone Number']) or
                key(r.get('Candidate Name', '')) == key(record['Candidate Name']))
        if same and key(r.get('End Client', '')) == key(record['End Client']):
            a, b = key(r.get('Requisition ID','')), key(record.get('Requisition ID',''))
            if (a == b if a and b else key(r.get('Role','')) == key(record['Role'])):
                raise ValueError("Possible duplicate. Check the existing submission before writing.")
    history = old.get('Comments', '')
    event = change['Last Updated'] + ' | ' + stage
    if change.get('Comments'):
        event += ' | ' + change['Comments'].strip()
    record['Comments'] = '\n'.join(x for x in [history, event] if x)
    if len(record['Comments']) > 32767:
        raise ValueError("History exceeds the cell limit. Archive securely before editing.")
    return {k: record.get(k, '') for k in FIELDS}


if __name__ == '__main__':
    print(json.dumps(plan(json.load(sys.stdin)), indent=2, ensure_ascii=False))
