---
name: stack-audit
description: Audit the current state of a company's GTM tools, record a dated baseline, measure KPIs per tool and across tools, and report progress since day one as a diff. Use when the user says "run a stack audit", "run stack-audit", "audit our Apollo", "audit our HubSpot", "baseline our GTM stack", "what has changed since we started", "progress report", "weekly GTM report", "how are our KPIs moving", "show the diff since last audit", or when gtm-onboard reaches Step 5 or its weekly report task fires. Reads only, through each platform's tool profile; writes nothing to any tool; saves the audit as a file in the company's own workspace, where targets need a named source.
---

# Stack audit

What a company's GTM tools look like today, how that compares with day one, and what it is
leaving unused. GTM OS advises and reports here; it does not operate the tools. What to read
from each platform, what to ask and which KPIs it reports live in its tool profile under the
plugin root's `references/tool-profiles/`. The file formats are in this skill's
`references/audit-files.md`.

## Version check (run first, never block)

Run the check in the plugin root's `references/version-check.md` (three sources in order, three outcomes, never blocks) and continue.

## What it needs

A connector for each platform audited, and that platform's tool profile. A platform with no
profile is not audited; say so and name the platforms that have one. A missing connector routes
to the `environment-setup` skill; the audit runs on the platforms that are connected and records
the others as not audited, never as zero. For a platform below Native in the plugin root's
`references/platform-support.md`, state its tier once before reading it.

## Step 1: Find the workspace's audits

Look in the workspace's `stack-audits/` folder (create it if absent). No earlier audit means this
run is the **baseline**: say so, because it is the reference every later report compares with.
**A baseline is taken in a session with a person present**, because Step 2 needs their KPI
choices. A scheduled or headless run that finds no baseline stops, writes nothing, and reports
"no baseline yet: run a stack audit interactively first". Read `stack-audits/kpis.md` if it exists.

## Step 2: Agree the KPIs (first run, or when the user asks)

Show the KPIs each profile can report and ask which the company tracks, in its own words. A
cross-tool KPI is a formula over profile KPIs. **A target is recorded only with its source**:
set by a named role on a date, or a cited benchmark with a link. With neither, the KPI is
tracked with no target and reported as change since baseline. Never suggest a number.
Write `kpis.md`, then:

```bash
python3 <plugin root>/scripts/stack_audit.py check --kpis stack-audits/kpis.md
```

## Step 3: Read each platform

Run the profile's **Snapshot** calls and nothing else; every one is a read. Record counts,
names and states, never contact or company records. Also record, under `gap_evidence`, every
value the profile's **Underused features** table names as its evidence, even when it is not a
tracked KPI, so the report's gap findings rest on data in the file. Record the platform's
`scope` (which account, read by whom) as the profile's first snapshot calls return it. For Apollo, record credits at the start and
the end: a difference means a call spent credits, which is a defect to report. Ask the profile's
**Usage questions** on the baseline run and when an answer has plainly changed.

## Step 4: Measure the KPIs

Use the profile's source call and metric for each, over one stated window for the whole audit.
Give every value and target a `unit` (`count`, `percent`, `fraction`, ...) and keep it the same on every run: for a rate, on the baseline,
check whether the call returns a fraction or a percent and record what it returned.
A zero is checked once with a query that should return something (`known-failure-modes.md`
row 7). A value that cannot be measured is recorded as null with the reason, never as zero.

## Step 5: Write the audit and check it

Write the audit to `stack-audits/pending/YYYY-MM-DD-HHMM.md` in the format in
`references/audit-files.md`: a short summary for people, then the data block. Then:

```bash
python3 <plugin root>/scripts/stack_audit.py check --audit stack-audits/pending/<file> --kpis stack-audits/kpis.md
```

Fix what it reports. Only a passing audit moves into `stack-audits/`, and it **never replaces an
existing file**: if its name is already taken (two runs in one minute), wait for the next minute,
rename it and move it then; never overwrite. An interrupted or failing run stays in `pending/`
and is not history. After
the move, `check --dir stack-audits` confirms there is exactly one baseline and it is the
earliest audit.

## Step 6: Diff and report

If an earlier audit exists, diff against the baseline and against the previous audit:

```bash
python3 <plugin root>/scripts/stack_audit.py diff stack-audits/<baseline>.md stack-audits/<this audit>.md --kpis stack-audits/kpis.md
```

Write the report in the shape `references/audit-files.md` gives: what changed, KPI movement with
each target's source, the profile's underused features this company is not using, and
recommendations. The script does the arithmetic; the report never says "on track" where no
sourced target exists, and every number in it comes from the audit files.

## What this skill never does

It never writes to Apollo, HubSpot or any other tool, never spends a credit on purpose, never
records a target without a source, never treats a missing value as zero, and never sends the
report anywhere the company did not choose. It adds no human gate because it only reads; any
fix it recommends goes through the skill that owns that write, with that skill's gates.
