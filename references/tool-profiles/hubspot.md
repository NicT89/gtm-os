# HubSpot tool profile

What a stack audit captures from HubSpot, what to ask, what is commonly left unused, and the
KPIs HubSpot reports. The contract for this file is [README.md](README.md). Tool names and
behavior below come from the HubSpot connector's own tool descriptions, read in a live
session on 2026-12-16; there is no checked name list for HubSpot yet, so confirm each name in
the current session's tool list before relying on it (`known-failure-modes.md` row 15).

The portal map that [`hubspot-adapter.md`](../hubspot-adapter.md) builds is the write-side
counterpart of this profile. A stack audit reads; the adapter governs writes.

## Snapshot

All reads. Record counts, names and access states, never contact or company records.

| Call | What the audit records for the next run to compare |
|---|---|
| `get_user_details` | Which user the audit ran as, and the hub (account) ID |
| `get_organization_details` | With `ACCOUNT_INFORMATION` and `TEAMS`: account type, currency, timezone, teams |
| `discover_hubspot_schema` | `GET_OBJECT_TYPES` with an empty filter: every object type, custom objects included, with read and write access. Then `GET_PIPELINES` for `DEAL` (and any other type with pipelines): pipelines and stages |
| `search_properties` | Per object the company uses: custom properties, count and names. Also confirms the internal names every KPI query below needs |
| `search_owners` | Owners and whether each is active |
| `query_crm_data` | The KPI values below, by SQL. Its description requires calling `tool_guidance` once before the first query |

## Usage questions

- Is HubSpot the system of record for contacts, deals or both? What else writes into it?
- Which pipelines are live, and which stages does the team actually move deals through?
- Who owns data quality: who fixes a wrong lifecycle stage or a duplicate company?
- Which properties does the team rely on in reports, and which are left over from a past
  process?
- How do leads arrive: forms, imports, a sync from another tool, sales entering them?
- What does leadership look at each week, and where do they look at it?

## Underused features

| Feature | How the audit tells |
|---|---|
| Deal pipelines with stage probabilities | `GET_PIPELINES` returns one default pipeline whose stages were never edited, or deal stages without probabilities |
| Lifecycle stage on contacts | `query_crm_data` counting contacts grouped by lifecycle stage shows most with no stage |
| Owner assignment | Many open deals or contacts with no owner, or owners marked inactive still holding records |
| Custom objects | `GET_OBJECT_TYPES` returns none while the team describes records they track elsewhere |
| Campaign attribution | `get_campaign_attribution_reports` returns nothing for the last year while marketing runs campaigns. Its description requires `tool_guidance` first |
| Properties the engine writes | The portal map's engine-owned properties are missing, or exist under other names (not set up does not mean not owned) |

## KPIs

Property names differ between portals. Confirm each with `search_properties` at the baseline
and record the internal name used, so later audits run the same query. Every value is for a
stated window, recorded next to it.

| KPI | Measures | Source call | Query shape |
|---|---|---|---|
| New contacts | Contacts created in the window | `query_crm_data` | `COUNT` over `CONTACT` where the create-date property is in the window |
| Contacts by original source | Where new contacts came from | `query_crm_data` | `COUNT` over `CONTACT` grouped by the original-source property |
| Deals created | Deals created in the window | `query_crm_data` | `COUNT` over `DEAL` where the create-date property is in the window |
| Open pipeline | Value of deals in open stages | `query_crm_data` | `SUM` of `amount_in_home_currency` over `DEAL` in stages whose `GET_PIPELINES` probability is above 0 and below 1 |
| Closed won | Deals and value won in the window | `query_crm_data` | `COUNT` and `SUM` of `amount_in_home_currency` over `DEAL` in stages with probability 1, by close date |
| Deals without an owner | Open deals no one owns | `query_crm_data` | `COUNT` over `DEAL` in open stages where `hubspot_owner_id IS NULL` |
| Attributed revenue | Closed-won revenue attributed to campaigns | `get_campaign_attribution_reports` | `metrics: [REVENUE]`, dimension `CAMPAIGN` |

`GET_PIPELINES` describes a deal stage's `probability` as the 0 to 1 chance of closing won,
which is how open and won stages are told apart above. Per its description, `query_crm_data` takes one object type per query and no joins, and
financial sums use the `_in_home_currency` properties.

## Known failure modes

- [Row 7](../known-failure-modes.md): a zero result and an ignored filter look identical. A KPI
  of zero is checked once with a query that should return something.
- [Row 15](../known-failure-modes.md): never name a tool that is not in the live list.
- HubSpot's own failure modes are still undocumented here; see "What is still generic" in
  [`hubspot-adapter.md`](../hubspot-adapter.md). Anything surprising found during an audit is
  what a field report is for.

## Support tier

**Generic**, per [`platform-support.md`](../platform-support.md).
