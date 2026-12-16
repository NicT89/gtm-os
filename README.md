# GTM OS

**An AI-native go-to-market engine you run yourself, as an installable Claude Code plugin.**

GTM OS sources companies through buying signals, enriches them in tiers, prepares
research-grounded personalization, and audits every outreach asset before a single
email sends. You point it at your own CRM, Airtable, and scraping accounts; it never
ships with anyone else's.

The pattern was built and operated against a live pipeline before it was packaged.
Every gate and defect check in this repo traces back to something that actually broke
in production — the deprecated field that silently wrote a false "no posts" verdict,
the catch-all addresses that damaged a sending domain, the workflow that reported
success while matching nobody.

<!-- BEGIN GET STARTED -->
## Get started

GTM OS is a **Claude Code plugin**, not a prompt and not a hosted service. Opening this
repo's URL in a chat window installs nothing and runs nothing — the skills only exist
once the plugin is installed.

**1. Install it.** In Claude Code:

```
/plugin marketplace add NicT89/gtm-os
/plugin install gtm-os@gtm-os
```

**2. Set it up.** In a working directory of your own — not a clone of this repo — say:

```
onboard <your company>
```

The `gtm-onboard` skill runs the whole sequence: connectors, the workspace, brand context,
then the first company brief. Its first step is the `environment-setup` skill, which you can
also run on its own with `set up my environment`. It diagnoses what you already have before it
suggests anything, because **not set up almost never means not owned**. The usual
situation is that you own the tool and have simply never shaped it for this engine.
Diagnosis costs almost nothing: every probe is a read-only call except the Firecrawl one,
which performs a scrape, spends a single credit, and states that before it runs.

**3. Know how well it speaks your stack.** Bring the CRM and data tools you already use.
`references/platform-support.md` puts each one in a tier: **native** (built against that
platform's own semantics), **generic** (the motion runs under the same gates, but you map
the fields and its failure modes are undocumented), or **not built** (no path here yet,
whatever the vendor's own server can do). Generic is a real option, not a warning label.
Not built is genuinely not supported. The engine tells you which tier you are on rather
than letting you infer it.

**4. Run something.** Ask in your own words — `run a signal scan`,
`create a GTM blueprint for <company>`, `audit my sequence`. Every skill states what it
needs and stops when a connector is missing rather than guessing around it.

Full walkthrough: `SETUP.md`. Nothing from your instance — IDs, prospects, reports, logs —
ever comes back to this repo.
<!-- END GET STARTED -->

**Installing for a company.** Fork the repo into the company's own GitHub organization and add
the marketplace from the fork, so the company owns its copy and still receives every upstream
release as a pull request it reviews. `FORKING.md` is the procedure. The plugin declares its
connectors (Apollo, HubSpot, Airtable, Apify, Firecrawl, Brand Kit OS) in `.mcp.json`; each
person connects them with their own account from the plugin's Connectors tab.


## Your instance vs. this repo

This repo is a **template you run, not a service you log into.** Install it, point it at
your own accounts, and everything specific to you — the resolved IDs in
`instance-config.json`, your prospect data, your audit logs, your rendered reports — lives
only in your own storage: a local workspace (git-ignored) or the artifact home you choose
(a local folder or Google Drive, per SETUP Step 6). None of it flows back here, and **you
never need to push anything to this repo to use the engine.** Treat `main` as read-only
upstream: pull updates from it and run your instance off your own copy. Setup even
suggests you capture your instance's specifics — motion default, disclosure stance, field
prefix, cadence — in a project `CLAUDE.md` in *your* workspace (not this one), so your own
agent has that context on every run.

Contributing an improvement back upstream is welcome but entirely optional and separate
from using the engine — see [MAINTAINING.md](MAINTAINING.md), and re-tokenize every
deployment value to a `{KEY}` first so none of your resolved IDs ever leave your machine.

## What it does

| Skill | What it does |
|---|---|
| `gtm-signal-scan` | Weekly sourcing run: signal search, scoring, tiered enrichment, account/contact creation, list routing |
| `gtm-blueprint` | Composes a motion-classified 30-day GTM plan per target company, behind a hard field-completeness gate |
| `outreach-audit` | Quality gate before enrollment: personalization depth, merge tokens, honesty rules, A/B discipline, config defects |
| `exec-brief` | Writes or tightens any reply, follow-up, update or decision memo to a senior leader: What Changed / Why It Matters / What I Need, one ask, no invented numbers. Adapted from Yue Zhao's exec-skills (credit) |
| `exec-context` | Keeps a one-page record of what a stakeholder cares about now, in the Research Vault when configured, and preps you for the meeting or message. Adapted from Yue Zhao's exec-skills (credit) |
| `exec-practice` | Plays a skeptical executive or a whole buying committee so you can rehearse a call, then scores you. Adapted from Yue Zhao's exec-skills (credit) |
| `provision-gtm-engine` | Provisions the whole engine for a company from a single URL: context brief, ICP, fields, lists, sequences |
| `scrape-linkedin-posts` | Scrapes posts and comments into an Airtable base and pushes a digest back to the CRM. Standalone, batch, or scheduled |
| `jd-intake` | Turns a job posting into structured intake: Known/Unknown per field, an extended-search list, and interview questions |
| `company-deep-research` | Full sourced workup on a company: site sweep, funding and M&A, org map, customers, partners, competitors, code footprint |
| `gtm-architecture-composer` | Composes the five-layer GTM OS architecture and its 60-day / 6-month / 12-month sequence from a completed intake |
| `gap-closer` | Works the open-question list: persona-routed batches, drafts for human sending, answers written back as sourced facts |
| `event-attribution` | Reconciles an event attendee list against the CRM and tags every match, so field spend stops being unattributable |
| `environment-setup` | Diagnoses and wires the connectors, from whatever state you are already in |
| `play-builder` | Defines your plays (which accounts go to which list, sequence and persona) in your own words, and builds the Apollo fields, lists and inactive sequences each one needs |
| `gtm-os-demo` | The offline demo: the real decision logic over synthetic accounts, no connectors, no credits. Run it first, and again with your config before the first live scan |
| `gtm-os-feedback` | Files a bug, feature request or skill feedback upstream as a redacted issue you approve before it is sent; without `gh` it hands you the body and the right form. A field report (something that worked) is written as a redacted markdown file you share instead |
| `gtm-onboard` | The front door for a new deployment: connectors (strong recommendations, declines recorded), session mode, Project instructions to paste, the workspace and its audit, brand context from Brand Kit OS or from provenance-labeled files, hand-off to `provision-gtm-engine`, scheduled tasks last after a live-fire run |
| `pmf-five-gate-playbook` | Runs the product-fit exercise for any customer or project: scores segments on Pull, Prove, Pay, Use, Keep, builds the reverse ICP from the customer base, discovers buyer paths from evidence, and keeps an open-questions log |
| `evidence-register` | Builds the evidence behind a report: highlighted web screenshots with evidence IDs, breadcrumbs for internal sources, a claim ledger, and an engagement question database |
| `gtm-intelligence-report` | Produces the versioned GTM intelligence report PDF: label-first findings (KNOWN, INFERRED, UNVERIFIED), segments and reverse ICP, competitive landscape, five-gate plan, 30/60/90 plan, and evidence appendices generated from the engagement database |
| `signup-flow-cro` | Audits a signup, trial or waitlist flow for friction: sourced findings, quick wins, test hypotheses, and an optional redesigned field set. Adapted from coreyhaines31/marketingskills (MIT) |
| `competitor-alternatives` | Builds competitor comparison and alternative pages (vs, alternatives, competitor-vs-competitor) and audits existing ones. Adapted from coreyhaines31/marketingskills (MIT) |
| `free-tool-strategy` | Plans an engineering-as-marketing free tool: concept, gating, distribution, and whether it is worth building. Adapted from coreyhaines31/marketingskills (MIT) |
| `schema-markup` | Adds and fixes structured data (JSON-LD) for rich results. Adapted from coreyhaines31/marketingskills (MIT) |
| `copywriting` | Writes marketing page copy: clarity first, the customer's language, no AI tells. Adapted from coreyhaines31/marketingskills (MIT) |
| `email-sequence` | Designs lifecycle email sequences (welcome, nurture, re-engagement, onboarding). Cold outbound stays with gtm-blueprint and outreach-audit. Adapted from coreyhaines31/marketingskills (MIT) |
| `launch-strategy` | Plans a product or feature launch across owned, rented and borrowed channels. Adapted from coreyhaines31/marketingskills (MIT) |
| `marketing-psychology` | Applies behavioral-science principles and mental models to marketing decisions. Adapted from coreyhaines31/marketingskills (MIT) |
| `marketing-ideas` | Generates and prioritizes marketing ideas by stage, budget and channel. Adapted from coreyhaines31/marketingskills (MIT) |
| `social-content` | Creates and repurposes social posts and short-form video, and triages social listening. Adapted from coreyhaines31/marketingskills (MIT) |
| `pricing-strategy` | Designs pricing, packaging and tiers, and plans price changes. Adapted from coreyhaines31/marketingskills (MIT) |
| `copy-editing` | Edits existing marketing copy in focused passes without losing the core message. Adapted from coreyhaines31/marketingskills (MIT) |
| `frontend-design` | Gives new or reworked UI a distinctive, deliberate visual design, using Brand Kit OS when connected. Adapted from anthropics/skills (Apache-2.0) |

## Who this is for

**A good fit** if you run outbound yourself, want the machine to be inspectable, and
would rather own a system than rent a dashboard. You will be comfortable in a terminal
and willing to create custom fields in your CRM.

**A poor fit** if you want a no-code product, a managed service, or something that
works without configuring your own connectors. The setup is real work — an afternoon,
not a click.

## Operating principles

These hold across every skill, and they are the reason the engine is trustworthy
rather than merely fast:

1. **Show, don't tell.** Every outreach claim must be true for the specific recipient
   and grounded in captured research. If an email could be sent to a different company
   unchanged, it has failed.
2. **Human gates never automate away.** ICP sign-off, credit spend approval, catch-all
   enrollment policy, and pre-send review are gates, not steps. A catch-all domain accepts
   every address, so a wrong one never bounces and never announces itself; whether to
   enroll them is your decision to make once, on the record, with a bounce threshold armed.
3. **Credit-consuming actions state their cost first** and report actual burn after.
   Search is free; reveals are not. Ranking happens before spending.
4. **Everything the agent creates is labeled**, and human-managed assets are never
   edited by it.
5. **Every run appends to an audit log**, and every defect found becomes a permanent
   gate rather than a silent patch.
6. **Conversation memory is never the system of record.** Facts land in the Research
   Vault with source, method, capture date, and confidence, and they are appended and
   superseded rather than edited or deleted. Re-running research is then a mechanical
   diff: the set of facts a run superseded *is* the change report.

## Connectors

You choose the stack. [`references/platform-support.md`](references/platform-support.md)
says how well this engine speaks each platform and what you give up in each case. A
**generic** platform still runs the motion under the same gates and audits; what you lose
is the accumulated platform knowledge. A **not built** platform has no path here at all —
that one is genuinely unsupported, however good the vendor's own MCP server is. The list
below is the reference stack.

What a stack audit reads from each platform, which questions it asks your team, which
features teams commonly leave unused and which KPIs the platform can report are in its tool
profile under [`references/tool-profiles/`](references/tool-profiles/): Apollo and HubSpot
today.

- **CRM** (required) — Apollo is the reference implementation: signal source, CRM,
  enrichment, sequences, analytics.
- **Apify** (required *for post scraping*) — LinkedIn post and comment scraping.
  Skills that do not scrape run without it.
- **Airtable** (required *for the posts base*) — the posts archive. Build it from
  [`references/airtable-posts-base.md`](references/airtable-posts-base.md). A second,
  optional base is the **Research Vault**
  ([`references/research-vault.md`](references/research-vault.md)): the persistent
  research spine where every captured fact lands with its source, method, and
  confidence. Without it the research skills still produce their reports; they just
  cannot tell you what changed since last time.
- **CB Insights** (optional) — funding stage, named investors, commercial maturity.
- **Brand Kit OS** (optional, recommended) — supplies structured brand voice, positioning,
  and audience data as the seller-side context that `gtm-blueprint` and the content skills
  compose against. Declared in `.mcp.json`, so it appears on the Connectors tab with the
  rest. Without it, `gtm-onboard` builds the same context as files in your workspace, one
  per kit entity with provenance on every fact, and every skill reads those
  (`references/brand-context.md`); connect the kit later and the files import into it.
- **Google Drive / Box / OneDrive** (optional) — file home for briefs and audit logs.
  A local folder works too.
- **HubSpot** (generic CRM) — supported with native schema discovery: the engine maps your
  portal's properties and custom objects, then checks every write against that map before
  sending it ([`references/hubspot-adapter.md`](references/hubspot-adapter.md)).
- **GTM MCP** (parked): a hosted service for scraping, scoring, persona scores and the
  learning loop's analysis is designed but not part of any current version. Everything
  runs on your own connectors today and nothing in this repo calls the service. The
  contract it would meet is recorded in [`references/gtm-mcp.md`](references/gtm-mcp.md)
  for a future version.

## What output looks like

Say `run the demo` to see it without connecting anything: the `gtm-os-demo` skill writes
a labeled report of a full synthetic run, and
[`examples/demo-report.md`](examples/demo-report.md) is that report as committed.
[`examples/`](examples/) also holds a sample scan report, audit-log entry, and composed
blueprint. Every company and figure there is synthetic; real run artifacts live in
your own storage, never in this repo.

Cost discipline is documented in
[`references/apollo-credit-costs.md`](references/apollo-credit-costs.md), including
the score-before-you-reveal rule that keeps burn down.

## Reporting a bug, asking for a feature

Say **"report this bug"**, **"send feedback"** or **"request a feature"** and the
`gtm-os-feedback` skill files a redacted GitHub issue you approve before it is sent;
[`CONTRIBUTING.md`](CONTRIBUTING.md) says what it strips and what to expect back. The same
three forms are at <https://github.com/NicT89/gtm-os/issues/new/choose> if you would rather
type one.

Something that **worked** is a field report: say **"write a field report"** and the same
skill turns it into a redacted markdown file you share with the maintainer by whatever
route suits you. It is never filed. Learnings that hold for every install are recorded in
[`references/field-notes.md`](references/field-notes.md).

Nothing from your instance belongs in either: no IDs, no prospect or customer
names, no credentials. A credential or an instance value you find *in this repo* is a
security report, not an issue: [`SECURITY.md`](SECURITY.md).

## Versioning

Canonical source: <https://github.com/NicT89/gtm-os>

Every skill compares this repo's `VERSION` against your installed copy on invocation
and tells you when an update exists. **It notifies; it never blocks, and it never
auto-updates** — re-run the install flow to pull a new version.

## License

GTM OS is released under the **[PolyForm Noncommercial License 1.0.0](LICENSE)**.

- **Noncommercial use is free** — personal use, learning, research, and use by
  nonprofit, educational, or government organizations. Keep the notices intact and
  credit the source (see [`NOTICE`](NOTICE) for the exact line).
- **Commercial use requires a separate license.** Running it on client pipelines,
  bundling it into a paid offering, or operating it inside a for-profit company are
  commercial purposes. Requests are welcome — the terms exist to prevent silent
  commercial copying, not to prevent commercial use.

Contact **Nicolas Thatcher — nthatcher@realblockai.com** to arrange one, or with any
question about which side of the line you are on. A commercial grant is written per
organization, usually inside the engagement agreement that installs the engine for it; it
names the organization, covers its fork or private copy and every upstream release it
takes during the term, and does not pass to anyone the organization gives a copy to.

Copyright © 2026 Nicolas Thatcher, Launch99 Agency.
