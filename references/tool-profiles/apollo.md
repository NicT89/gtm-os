# Apollo tool profile

What a stack audit captures from Apollo, what to ask, what is commonly left unused, and the
KPIs Apollo reports. The contract for this file is [README.md](README.md). Every tool named
here is in [`apollo-tool-names.md`](../apollo-tool-names.md); the call descriptions below
come from the live connector's own tool descriptions (read 2026-12-16).

## Snapshot

All reads. Record each result's counts and names, never contact or company records
themselves: the audit describes the workspace, it does not copy the CRM.

| Call | What the audit records for the next run to compare |
|---|---|
| `apollo_users_api_profile` | Which user the audit ran as. Two audits run as different users can differ for permission reasons alone, so record it |
| `apollo_users_search` | Seat count and which users exist |
| `apollo_usage_stats_credit_usage_stats` | Credits used, remaining and the reset window, at the start and again at the end of the audit. A difference means a call in this snapshot spent credits, which is a defect to report |
| `apollo_context_center_show` | Whether the ICP profile exists, how many products, which are drafts and which product is the default |
| `apollo_fields_index` | Custom fields per modality (`contact`, `account`, `opportunity`): count, labels, types. Call once per modality with `source: custom` |
| `apollo_labels_index` | Lists: names, modality, cached record count. The count is cached, see failure modes |
| `apollo_contact_stages_index` | Contact stages defined |
| `apollo_emailer_campaigns_search` | Sequences: count, names, which are active |
| `apollo_emailer_campaigns_show` | Per active sequence: number of steps and its `sending_diagnostics.issues` list. The issues list is the only place Apollo reports a sending problem |
| `apollo_emailer_schedules_index` | Sending schedules defined |
| `apollo_email_accounts_index` | Mailboxes connected, with `only_sendable` |
| `apollo_website_visitor_domain_tracker_index` | Whether website visitor tracking is set up, and for which domains |
| `apollo_analytics_sync_report` | The KPI values below, for a stated window |

## Usage questions

- Who works in Apollo day to day, and what for: sourcing, sequencing, calling, or all three?
- Which lists and sequences are still in use, and which are leftovers nobody owns?
- Does anything write into Apollo besides people: a CRM sync, an enrichment workflow, Clay, a
  form? Fields written by something else cannot be validated here.
- Are custom fields maintained by people, by an automation, or not at all?
- What does a good week look like to the team, in their own words?
- Is Apollo the system of record for deals, or does that live in another CRM?

## Underused features

Each item says how the audit tells whether it is in use. None of these is an opinion about
whether a team should use it; the audit reports what it finds and the recommendation
explains why it matters for this company.

| Feature | How the audit tells |
|---|---|
| Context Center (ICP and products) that Apollo's AI-written messaging draws on | `apollo_context_center_show` returns a null profile, no products, or only drafts |
| Sequence sending health | Any active sequence whose `sending_diagnostics.issues` is not empty |
| Website visitor tracking | `apollo_website_visitor_domain_tracker_index` lists no domain |
| Meetings and show rate tracked in Apollo | `num_all_meetings_scheduled` is zero for the window while sequences are active |
| Task discipline | `unfinished_overdue_tasks` is non-zero; `percent_tasks_completed_on_time` |
| LinkedIn steps inside sequences | `num_linkedin_tasks_scheduled` is zero for the window |
| Job-change signal | `num_contacts_with_job_change`: reported, and whether anything acts on it |
| Conversation recording | `num_conversations_recorded` is zero while calls or meetings happen |
| Custom fields the engine writes | `apollo_fields_index` lacks the fields `instance-config.json` names, or they exist under other labels (not set up does not mean not owned) |

## KPIs

Every metric name below is one `apollo_analytics_sync_report` accepts, taken from its
description. Where the description defines a metric, the Measures column says so in its words;
where it does not, the column says "as Apollo defines" rather than guess. Run it with a `date_range` and record the window next to the value; two values
over different windows are not comparable. `num_emails_scheduled` is left out on purpose: its
description says it undercounts future sends.

| KPI | Measures | Source call | Metric or field |
|---|---|---|---|
| Emails sent | Outbound volume in the window | `apollo_analytics_sync_report` | `num_emails_sent` |
| Emails delivered | Delivered emails, as Apollo counts them | `apollo_analytics_sync_report` | `num_emails_delivered` |
| Bounces | Emails that bounced | `apollo_analytics_sync_report` | `num_emails_bounced` |
| Reply rate | Share of emails replied to | `apollo_analytics_sync_report` | `percent_emails_replied` |
| Contacts replied | People who replied at least once | `apollo_analytics_sync_report` | `num_contacts_replied` |
| Contacts added to sequences | New people put into outreach | `apollo_analytics_sync_report` | `num_contacts_added_to_sequence` |
| Meetings scheduled | Meetings booked, cancelled ones included | `apollo_analytics_sync_report` | `num_all_meetings_scheduled` |
| Meetings held | Meetings with a recorded conversation | `apollo_analytics_sync_report` | `num_meetings_held` |
| Show rate | Attended share of meetings scheduled | `apollo_analytics_sync_report` | `percent_meeting_show_rate` |
| Overdue tasks | Tasks overdue and still unfinished | `apollo_analytics_sync_report` | `unfinished_overdue_tasks` |
| Pipeline | Pipeline value, as Apollo defines `pipeline_amount` | `apollo_analytics_sync_report` | `pipeline_amount` |
| Win rate | As Apollo defines `percent_win_rate` | `apollo_analytics_sync_report` | `percent_win_rate` |
| Sales cycle | Days from opportunity creation to close | `apollo_analytics_sync_report` | `avg_salescycle_days` |
| Sequences with sending issues | Active sequences Apollo itself flags | `apollo_emailer_campaigns_show` | count of non-empty `sending_diagnostics.issues` |
| Credits remaining | Credit balance at audit time | `apollo_usage_stats_credit_usage_stats` | remaining credits |

## Known failure modes

- [Row 4](../known-failure-modes.md): a list's cached record count is not recomputed after a
  write. Treat list counts in the snapshot as approximate.
- [Row 5](../known-failure-modes.md): list names passed to bulk contact creation are ignored.
- [Row 6](../known-failure-modes.md): an enrichment workflow firing is not the field being
  populated.
- [Row 7](../known-failure-modes.md): a zero result and a silently ignored filter look
  identical. A KPI of zero is checked once with a query that should return something.
- [Row 13](../known-failure-modes.md): bulk creation reports success after step one of four.
- [Row 14](../known-failure-modes.md): the sequence update call cannot round-trip a live
  sequence. The audit only reads sequences.
- [Row 15](../known-failure-modes.md): never name a tool that is not in the live list.
- Writes that report success and store nothing are covered in `CLAUDE.md`, "read the write
  back". The audit writes nothing, so it applies only to fixes the audit recommends.

## Support tier

**Native**, per [`platform-support.md`](../platform-support.md).
