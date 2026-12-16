# Stack audit files

The two files a stack audit keeps in a company's own workspace, and the shape of the report.
`scripts/stack_audit.py` checks both files and diffs two audits; what it checks is listed in
its docstring. Nothing here is ever committed to the GTM OS repository: it describes one
company. Every number below is synthetic.

## `stack-audits/kpis.md`

The KPIs this company tracks. Written with the company on the first run, edited when they
change their mind. One fenced `json` block:

```json
{
  "kpis": [
    {"name": "Reply rate", "platform": "apollo", "profile_kpi": "Reply rate",
     "target": {"value": 5, "unit": "percent", "by": "2027-03-31",
                "source": "set by Head of Sales on 2026-12-16"}},
    {"name": "Meetings per reply",
     "formula": "apollo:Meetings scheduled / apollo:Contacts replied"},
    {"name": "Open pipeline", "platform": "hubspot", "profile_kpi": "Open pipeline"}
  ]
}
```

- `platform` is the tool profile's file name without `.md`; `profile_kpi` is a KPI name from
  that profile's KPI table, exactly.
- A `formula` combines `platform:KPI` terms with numbers, `+ - * /` and parentheses only.
- A `target` is optional. When present it needs a `value` and a `source` that reads either
  `set by <role> on YYYY-MM-DD` or `benchmark: <name> <https link>`. `by` is optional.
- Write a role, not a person's name, in `set by`: the file may be shared with leadership.

## `stack-audits/YYYY-MM-DD-HHMM.md`

One per audit, named with the time so two runs on one day never share a path. A run is written
to `stack-audits/pending/` first and moves here only after `check` passes; it never replaces an
existing file. The first audit is the baseline and is never rewritten. A summary for people
first, then one fenced `json` block.

```markdown
# Stack audit: 2026-12-16

- Baseline: yes
- Window: last_30_days
- Platforms audited: apollo, hubspot. Not audited: none
- Ran as: the RevOps lead's account

## Summary
Three to six sentences: the biggest change since the baseline, the gaps found, what is
recommended next. Every number quoted here appears in the data block.
```

```json
{
  "date": "2026-12-16",
  "window": "last_30_days",
  "baseline": true,
  "platforms": {
    "apollo": {
      "scope": {"account": "the company's Apollo team", "reader": "the RevOps lead"},
      "snapshot": {"sequences": {"count": 4, "active": 2}, "mailboxes": 2,
                   "context_center": {"icp_profile": true, "products": 1},
                   "gap_evidence": {"num_linkedin_tasks_scheduled": 0,
                                    "num_conversations_recorded": 0}},
      "kpis": {"Reply rate": {"value": 3.2, "unit": "percent"},
               "Meetings scheduled": {"value": 6, "unit": "count"},
               "Contacts replied": {"value": 20, "unit": "count"}}
    },
    "hubspot": {
      "scope": {"account": "the company's HubSpot portal", "reader": "the RevOps lead"},
      "snapshot": {"deal_pipelines": 1, "custom_properties": {"DEAL": 3}},
      "kpis": {"Open pipeline": {"value": null, "unknown_reason": "deals carry no amounts"}}
    }
  },
  "cross_tool": {
    "Meetings per reply": {"value": 0.3, "unit": "ratio",
                           "inputs": ["apollo:Meetings scheduled", "apollo:Contacts replied"]}
  }
}
```

- `snapshot` holds counts, names and states from the profile's Snapshot calls. Use the same
  keys every run so the diff lines up; never store contact or company records.
- Every KPI value is a finite number, or `null` with an `unknown_reason`.
- Every measured value and every target carries a `unit` (`percent`, `fraction`, `count`,
  `currency`, ...), the same on every run; a rate's scale is never left to be guessed.
  The diff refuses to compare values across different units, and gaps each side against a
  target only when that side's unit matches the target's.
- One `window` for the whole audit. The diff refuses to compare two different windows, and
  computes no target gap across them.
- A cross-tool KPI lists its `inputs` as `platform:Profile KPI`, each a platform this audit
  read and a KPI in that platform's profile; the diff reads the platform from each input.
- `scope` is required on every platform: which account it was read from and by whom. The diff
  does not compare a platform whose scope differs or is missing in either audit, because
  permissions alone can change the numbers, and a cross-tool KPI reading from that platform is
  not compared either.
- `gap_evidence` holds the values the profile's Underused features table names as evidence.
- A platform audited in one run and skipped in another is reported as not compared, never as
  everything removed.

## The report

What a person reads, weekly or on request. It is built from the diff output and the files,
nothing else.

1. **Since last audit, and since baseline.** The snapshot changes that matter, in plain words.
2. **KPI movement.** Each KPI's change. For a KPI with a target: the gap before and after, the
   target's source, and its date. For a KPI with no target: the direction and size of change
   only.
3. **Gaps.** The profile's underused features this company is not using, with the evidence.
4. **Recommendations.** What to do next, each tied to a gap or a KPI, and which skill does it.
5. **Not audited.** Platforms skipped and why.

The weekly version is created by `gtm-onboard` Step 6 as a paused, read-only scheduled task.
It runs this skill, then sends the report to the place the company chose: a Slack channel, a
Drive folder or a shared doc. It is switched on only after one run has passed.
