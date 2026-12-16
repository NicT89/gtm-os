# Tool profiles

A tool profile is what GTM OS knows about one platform's **usage**: what to capture in a
stack audit, what to ask the team, which features teams commonly leave unused, and which
KPIs the platform can report and from which call. It is the per-platform half of the stack
audit; the audit itself, its KPI file and its progress diff ship in the `stack-audit` skill.

A profile does not restate what other files own. It **points at them**:

- How well GTM OS speaks the platform (native, generic, not built) is
  [`platform-support.md`](../platform-support.md). The profile names its tier and must agree.
- Failure modes are rows in [`known-failure-modes.md`](../known-failure-modes.md). The
  profile links them by number and never copies the text.
- Apollo tool names come from [`apollo-tool-names.md`](../apollo-tool-names.md);
  `scripts/check_tool_names.py` fails on any name not in it.
- Writing to a platform is the job of the skills and adapters, never the profile. Every call
  a profile names is a read.

## The six sections, in this order

| Section | What it holds | The bar |
|---|---|---|
| `## Snapshot` | A table of read-only calls and what each records for the next audit to compare | Every call is a read. A call that creates, updates, sends, enriches or validates never appears here |
| `## Usage questions` | What to ask the team about how they use the platform today | Questions a person can answer in a sentence, not a survey |
| `## Underused features` | Capabilities teams commonly leave switched off, each with how the audit tells | Each item names the evidence that shows it is used or unused, never an opinion |
| `## KPIs` | Every KPI the platform can report, its definition, and the exact call that produces it | A KPI with no source call is not a KPI. Targets never live here: they belong to each company (see below) |
| `## Known failure modes` | Links to `known-failure-modes.md` rows that apply to this platform | Links, not copies, or the literal line "None recorded yet." |
| `## Support tier` | One of **Native**, **Generic**, **Not built** | Must match the platform's row in `platform-support.md` |

**Universal vs organization-specific.** What a KPI means and which call produces it is the
same for every company, so it lives here and is checked. Which KPIs a company tracks, how
they combine across tools, and what target each one has differ per company, so they live in
that company's own workspace. A target needs a named source: set by the company, with who set
it and when, or a cited benchmark. Without one the KPI is tracked with no target and reports
change since baseline only. This is the repo's no-invented-numbers rule applied to goals.

## The check

```bash
python3 scripts/check_tool_profiles.py
```

It fails on a missing or out-of-order section, a snapshot or KPI call that is not a free
read, a KPI row with no source call, a tier that is not one of the three, a tier that
disagrees with `platform-support.md`, and a failure-modes section with neither a link nor
"None recorded yet." A free read is a name with a read verb (search, index, show, get, query,
list, discover, report, profile, stats, details), no write word, not an Apollo agent, and not
charged for in `references/apollo-credit-costs.md`; anything else fails safe as a write. Every
table under a heading is checked, not only the first. `tests/test_check_tool_profiles.py` reintroduces each defect and shows
it caught. The check is about shape; whether a usage question is a good question is review.

## Adding a platform

1. Copy an existing profile, keep the six headings, and fill each section from the live
   connector's own tool list and descriptions. **Never name a tool you have not seen in the
   current session's tool list**: that is how `known-failure-modes.md` row 15 happened.
2. Add the platform's row to `platform-support.md` first if it has none; a profile cannot
   promote a platform's tier.
3. Run the check and the tests.

Platforms with profiles: [Apollo](apollo.md), [HubSpot](hubspot.md).
