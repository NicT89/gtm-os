# Working on this repo

**Are you here to USE the engine, or to CHANGE it?**

- **To use it** — you want to run a signal scan, compose a blueprint, audit a
  sequence, scrape posts: don't read this file. Install the plugin
  (`/plugin marketplace add NicT89/gtm-os`, then `/plugin install gtm-os@gtm-os`),
  work through [SETUP.md](SETUP.md), and invoke the skills by name or by describing
  what you want. [README.md](README.md) is the overview.
- **To set up your own environment** — connectors, bases, `instance-config.json`: the
  `environment-setup` skill drives it, over
  [references/environment-setup.md](references/environment-setup.md). That module is the
  single setup procedure; every skill that needs a connector routes there rather than
  carrying its own. This file
  is not yours to edit — it governs changing the plugin; [SETUP.md](SETUP.md) Step 7 shows
  you how to write a project `CLAUDE.md` for your *own* workspace instead.
- **To set it up for a company from scratch** — the `provision-gtm-engine` skill
  does that end to end from a single company URL, with human gates at ICP sign-off,
  credit spend, and sequence activation. Start there rather than wiring things by
  hand.
- **To change the repo itself** — read on. Everything below is for that.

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

---

This repo *is* the GTM OS plugin. It ships prose playbooks (skills)
plus a small amount of deterministic tooling. Editing it is editing what every
installed copy executes, so the conventions below are load-bearing.

For the release process, see [MAINTAINING.md](MAINTAINING.md). For what the plugin
does, see [README.md](README.md). This file is the part an agent needs before
changing anything.

Deployment-specific values are never written into skill bodies — they live in
`instance-config.json` and are referenced as `{KEY}`. See
[references/instance-config.md](references/instance-config.md) before adding any
value that differs between installs.

## Layout

```
.claude-plugin/    plugin.json + marketplace.json  (version lives in plugin.json)
skills/<name>/     SKILL.md, plus optional references/ and scripts/
references/        plugin-wide references shared across skills
                   (environment-setup, research-vault, run-manifest, fanout-harness,
                    airtable-posts-base, instance-config, mcp-coverage-map, ...)
examples/          redacted sample outputs — the format anchors for the skills
.github/workflows/ ci (every push/PR) + release (VERSION change on main)
VERSION            the single source of truth users' version checks read
```

Skill-local `references/` are for one skill. Root `references/` are for material
more than one skill cites — the credit table is the current example. When citing a
root reference from inside a SKILL.md, say "the plugin root's references/..." so it
is not confused with the skill's own folder.

## The rules that CI enforces

- **Both JSON manifests must parse.**
- **Every `skills/*/SKILL.md` needs YAML frontmatter with `name` and `description`,
  and `name` must equal the directory name.** The description is what triggers the
  skill, so it carries the trigger phrases, not just a summary of behavior.
- **`VERSION` and `.claude-plugin/plugin.json` must agree** —
  `scripts/check_version_sync.py`. Bump both in the same commit.

## The rules CI cannot enforce

- *(This rule changed in 1.7.1. It used to read "bump `VERSION` alone" and warn that
  no CI check could compare the two, because `release.yml` rewrote the manifest and
  pushed the fix to `main` itself. That bot push was the one thing preventing `main`
  from requiring a pull request, and GitHub does not offer Actions in a personal
  repo's ruleset bypass list. Bumping both in the PR removes the push; the sync step
  survives as a no-op safety net. See `scripts/check_version_sync.py`.)*
- **Never commit client data, run artifacts, or audit logs.** Those live in each
  user's own storage and are the personalized layer of the playbook. `.gitignore`
  blocks the common names; that is a safety net, not permission to try.
- **Never commit a credential.** `.env` and `.env.*` are ignored. The audit is
  `python3 scripts/scan_secrets.py --history`, which must exit 0. It runs in CI
  against the working tree; the `--history` pass is the pre-release check.
  It replaced `git log --all -p | grep -iE 'APOLLO|APIFY|API_KEY'`, which matched
  vendor *names*: 271 hits on this repo's own prose and not one credential. An
  audit that can never come back clean teaches everyone to ignore it.
- **Do not invent numbers. This is a rule, not a preference, and it has no exceptions.**
  The skills demand "one hard number, verifiable, true for this specific recipient" and
  forbid fabrication. The standard applies to the repo's own documentation too: if a figure
  for the adopter's own pipeline is not in hand, leave the placeholder rather than inventing
  a plausible one.

  **A number that is derived is invented unless its inputs are sourced.** Observed
  2026-09-09 in a live workspace: a draft asserted a role was "a $130K-$180K hire" costing
  "$13K-$19K per month", from a job posting that publishes no compensation at all. The range
  was plausible, the arithmetic on top of it was sound, and the whole thing was fabricated.
  Plausibility is what makes this class dangerous: nobody stops to check a number that
  sounds about right.

  **Every quantity in composed output needs a source you can name in the same breath**, and
  a market rate, an industry average, or a benchmark is not a source unless you cite the
  specific one and can link it. When there is no figure, write the qualitative claim instead
  and lose nothing: "an open req your team is carrying" says what "a $130K-$180K hire" was
  trying to say, and is true.

  **This rule binds anything that writes into a field the engine reads**, including plays
  and automations configured outside this repo. The engine cannot validate a field another
  system populated, so a play that fabricates a number puts it one merge away from a send
  with nothing in between. Audit those separately; a composed field is only as trustworthy
  as the least careful thing with write access to it.
- **Keep `README.md` shippable as-is.** It is the README installed copies carry.
  Maintainer-only material goes in MAINTAINING.md or here.

## Editing skills

A `SKILL.md` loads on *every* invocation of that skill; `references/` load only when
the skill reaches for them. That is the whole basis for what goes where:

- SKILL.md holds the decision flow, the gates, and anything needed on every run.
- references/ hold lookup material — field dictionaries, templates, cost tables,
  rubrics — that is consulted at one specific step.

When a SKILL.md grows past roughly 80 lines, that is usually a sign a reference
should be split out rather than that the skill got more complex.

Four structural conventions every skill in this repo follows:

1. **Version check first, never blocking.** The procedure lives in
   `references/version-check.md` (a three-source fallback chain and three outcomes) and a
   SKILL.md cites it rather than restating it; `tests/test_version_check_cited.py` fails on a
   skill that carries its own copy.
2. **Human gates are named and explicit.** There are four: **ICP sign-off**, **credit
   spend**, **catch-all enrollment policy**, and **pre-send review**. Do not add a step
   that automates past one. Catch-all joined the list in 1.9.1: `gtm-signal-scan` Step 5
   already required the operator to choose exclusion or enrollment, record the decision
   with a date and a reason, and arm a bounce threshold, but it was written as prose and
   was not registered as a gate, so nothing enumerating the gates included it. A gate
   nobody lists is a gate nobody checks for. (Some skills also gate **sequence
   activation**, which is a per-skill gate rather than one of the four.)
3. **Credit-consuming actions state the total before spending** and report actual
   burn after, costed from `references/apollo-credit-costs.md`.
4. **Everything Claude creates in Apollo carries "[Claude]" in its name.**
   Human-managed assets are never edited.
5. **Connector preflight routes to one place.** A skill that needs a connector says what
   it degrades to without it and sends the user to the `environment-setup` skill and
   [references/environment-setup.md](references/environment-setup.md). Do not write
   setup instructions into a SKILL.md: they drift, and a user then gets a different
   procedure depending on which skill they happened to run. The framing that module
   enforces is load-bearing and belongs in any prose you add about it — **not set up does
   not mean not owned.** Most users already have the tool and have simply never shaped it
   for this engine, so probing beats asking and asking beats recommending a signup.

## Deterministic where it is universal, guided where it is theirs

Decide, for every field or rule you add, whether it is the same for every organization that
installs this plugin or whether it differs between them. The answer decides how it is built.

- **Universal → deterministic.** Scoring arithmetic, reachability tiers, credit math, field
  completeness, the shape of a config file, naming rules. Write code, with tests that prove
  the check can fail.
- **Organization-specific → free text with guidance.** A play's entry criteria, a persona, an
  angle: anything that is wildly different from one company to the next. Do NOT turn these
  into a list of options to choose from; an enumerated vocabulary forces every company onto
  the axes of whichever company it was written for. Instead write guidance for the field (what
  it is for, the bar it has to clear, a weak and a strong example, a test) and let the model
  apply it. `skills/play-builder/references/play-fields.md` is the model to copy.

The two meet at the boundary: a guided field still gets a deterministic SHAPE check (present,
non-empty, a sentence rather than a keyword), never a content check. `check_plays.py` is the
pattern. A field that was made deterministic when it should have been guided shows up as
operators forcing their situation into the nearest option; one that was left free when it is
universal shows up as two runs disagreeing about arithmetic.

## The plugin is the open part; GTM MCP is the closed part

**Status: GTM MCP is parked (2026-10-28).** It is a future-version integration; no current release wires it in, and public docs describe it as parked, not "not live yet". The design rules below still govern anything written for it.

From 1.12.0 GTM OS is designed as two parts. This repo is public and ships the skills, the
human gates, connector setup, structure checks, and the **contracts** a customer's systems
must match. The hosted **GTM MCP** (`references/gtm-mcp.md`) will hold scraping, the scoring
and ranking engine, persona scores, the learning loop's analysis, and the Brand Kit OS link.

- **Write the contract here, never the engine.** A new capability that belongs to GTM MCP
  gets its inputs, outputs and gates documented in `references/`, plus a checker for the
  shape, and nothing about how the service computes the answer.
- **The customer's connectors do every write.** GTM MCP returns data; nothing in this repo
  may assume the service holds a customer's credentials.
- **Never trust an id from the client.** Identity comes from the key, server-side. The
  identity keys in instance-config.json are references for the customer's agent.
- **Nothing changes for an install until GTM MCP is live.** `score.py` and `rank_people.py`
  stay here until the service replaces them, and the offline demo must always run without a
  key. The connector block waits in `examples/gtm-mcp/plugin-connector.json`, and
  `tests/test_gtm_mcp_connector.py` fails if it reaches the manifest early.

## A tool a skill names must exist in the live connector

`references/apollo-tool-names.md` is the list of tool names the Apollo connector exposes,
read from a live session and dated. `scripts/check_tool_names.py` fails CI when a skill,
reference or script names an `apollo_*` tool that is not on it. The defect it exists for:
three files told the operator to call a field-creation tool for weeks; the connector never
had one, the name was written from an assumption and copied twice, and nothing could
notice because the only place the real names lived was a session's tool list.

Two rules follow. **Refresh the list from a live connector, never edit it to make the check
pass**; a name added by hand is the original defect with a passing check on top. **A skill
that depends on a tool it has not seen in the live list says so and offers the UI path**,
as `play-builder`'s `references/standard-fields.md` now does for field creation. The same
pattern applies to any connector; Apollo got the check first because it is where the
defect was found.

## Apollo accepts fields it then discards: read the write back

Three separate Apollo endpoints have now accepted a field, returned `success`, and silently
dropped the value:

- `apollo_accounts_create` took picklist OPTION ids where field ids belong, returned
  `custom_field_errors: {}`, and stored nothing.
- `apollo_tasks_bulk_create` took `standalone_outreach_task_message` with a subject and body,
  created the tasks, and produced messages containing only the sender's signature — no subject
  key at all in the response.
- The same class is why `label_names` on contact create is documented as ignored.

That is a vendor pattern, not three coincidences. **After any Apollo write, read the specific
field back out of the response and confirm the value, not the status.** `success: true` and an
empty error object are both compatible with having stored nothing. A run that trusts the
status writes empty fields that every later stage treats as researched.

What IS verified, by test rather than assumption (2026-09-13): `typed_custom_fields` on
`apollo_contacts_update` MERGES — sending two new field ids left an existing third field
intact. Do not resend a whole field set defensively on that endpoint. The same is not
established for `apollo_accounts_update`; until someone tests it, send the full set there.

Where a value cannot be written safely at all, say so and hand it to the operator. Apollo
sequences are the worked example: there is no additive label call for them, and the update
call deletes every step omitted from its payload. That is a UI action, and attempting the API
path to save a manual step risks destroying live sequence steps irreversibly.

## Two axes, and never one word for both

**Signal type** (`hiring`/`funding`) is what sourced an account. **GTM motion** is the
target's own go-to-market shape, one of the five in
`skills/gtm-blueprint/references/motion-templates.md`. The opener anchors on the signal type;
the plan and the closer come from the motion. `references/signals-doctrine.md` defines both,
once.

A third term, **play**, is our own route to an account: its list, sequence, persona and
`play_fit` points. Plays belong to each deployment and are defined in its plays file;
`references/plays.md` says how. Until 1.11.0 plays were called "motions" and one operator's
five of them (M1-M5) shipped as if they were the engine's, which was the same collision a
third time.

The word "motion" named both until 1.9.4, and the collision was not cosmetic: `outreach-audit`
picked the closer from the signal type, named a closer string that exists in no template, and
the example everything is copied from carried that string under a motion whose closer it was
not — so the authoritative composition spec produced blueprints that failed the blueprint
skill's own quality gate. **When one word names two axes, some document will eventually route
on the wrong one.** Introducing a term that already means something else here is a defect, not
a style question.

The same rule covers copies. Nearly every finding in the 1.9.2 audit was a document restating
something another document owns — a taxonomy, a tier table, a field format, a closer list —
and then drifting from it. A restatement is not a convenience; it is a second thing to
maintain and it always loses. **Point at the source and say you are not restating it**, so
the next person does not helpfully summarize it back in.

## Shipping a change: the PR loop

Every change lands through a PR. CodeRabbit reviews it as a second pair of eyes **when it
has capacity**: it runs on the free OSS tier here and is not being upgraded, so treat it as
best-effort. A green CodeRabbit check does NOT mean the PR was reviewed — a rate-limited run
leaves zero findings and still reports SUCCESS, which is indistinguishable from a clean pass.
Never report a PR as reviewed on the strength of an absent finding; check for the review's
own completion signal, and when it did not run, say so. Full process in [MAINTAINING.md](MAINTAINING.md#the-review-loop); the part
you need before starting:

1. **Branch.** Never commit to `main`.
2. **Build, running the checks as you go**, not at the end:
   ```bash
   python3 scripts/validate_skills.py
   python3 scripts/validate_instance_config.py
   python3 scripts/scan_secrets.py
   python3 scripts/check_workflow_script.py
   python3 scripts/check_failure_register.py
   python3 scripts/check_version_sync.py
   python3 scripts/check_tool_names.py
   python3 scripts/check_version_bump.py --base origin/main
   python3 -m unittest discover -s tests
   jq empty .claude-plugin/plugin.json .claude-plugin/marketplace.json
   ```
   That list is what CI runs, and `tests/test_docs_match_ci.py` fails if the two
   drift apart.
3. **Review locally before pushing**, if the CLI is authenticated:
   `coderabbit review --base main` (or `--agent` for structured JSON). Findings
   are cheaper here than on the PR.
4. **Review README.md against the change.** Every PR that adds, renames or removes a
   skill, connector, script, reference or setup step re-reads README.md end to end and
   amends it: the skill table, the connector list, the Get Started block (edit
   `references/get-started.md` and re-sync the three copies; never hand-edit one) and any
   section that describes the changed behavior. `tests/test_skills_listed_are_shipped.py` fails on
   a shipped skill missing from the table, but it cannot see prose drift; the read is the
   check. Do the same pass on SETUP.md and AGENTS.md when the change touches setup or the
   agent landing page, and on `docs/ROADMAP.md` when the change touches release mechanics
   or ships something the roadmap lists as next: that file described a release flow
   retired in 1.7.1 until 1.18.0, because no PR step named it.
5. **Bump `VERSION` last**, immediately before opening the PR — merging a changed
   `VERSION` fires the release, so an early bump on a branch that sits is a
   release waiting to go off. Additive is **minor**, not patch. **Read `main`'s VERSION
   at that moment, not the one the branch started from**: two sessions once bumped the
   same base to the same 1.17.1, and the second fix sat unshipped under a colliding
   number. A branch that waited while something else merged rebases and takes the next
   number; `scripts/check_version_bump.py` fails the PR if its VERSION is not strictly
   greater than the base's.
6. **Open the PR**, fill in every template section, and label it (`release`,
   `area: *`, `safety-review` when it touches redaction, credentials, client
   data, or instance IDs).
7. **Work the review**, per the rules below.

### Working a CodeRabbit review

**Verify each finding against the code before acting on it — before accepting it,
not just before rejecting it.** Agents reviewing agents produce confident, precise
prose either way. On the v1.5.0 PR a finding described a crash whose obvious
repro did not actually crash; the real precondition was narrower, and reproducing
it first is what made the fix correct rather than approximate. Do not take a
finding at face value, and do not dismiss one because it is inconvenient.

**Reply in each finding's own thread**, one conversation per finding, naming what
changed and in which commit. A finding you decline still gets a reply with the
reason.

**Log every finding in the PR's "Review findings" table** as well, with its outcome, and
name any commit no reviewer has seen. Threads collapse once resolved; the table is the
record of what was raised and what became of it, including when the hosted review was
rate-limited and a later commit went unreviewed.

**Every unticked box in a PR description gets a "Needs you" row or gets ticked.** The row
names what a person must do and the exact commands or clicks to do it. An unticked box
with no explanation is a task nobody owns; observed on PRs 21 and 22, where a skipped
local review and two dropped checklist items were left for the maintainer to discover.
Bot action buttons (CodeRabbit's "Finishing Touches") are not tasks: leave them unticked
and say so.

**When a finding is right about the syntax and wrong about the file, change the
context, not the code.** Never exclude a file from review to silence a false
positive: the first attempt at this excluded `fanout_workflow.js`, which would
have suppressed the prompt-injection finding that file's review produced.
Suppress the specific class in `.coderabbit.yaml`'s `path_instructions` instead.

**Treat a finding about a broken check as the highest-value kind.** Two on that PR
showed audits that could not fail. A check that cannot fail is worse than no
check.

## Prove every new check can fail, before you trust it

This repo has now shipped four checks that could not fail, and two of them were
written *specifically* to prevent the thing they then failed to catch:

- `git log --all -p | grep -iE 'APOLLO|APIFY|API_KEY'` matched vendor names. 271
  hits on this repo's own prose, zero credentials.
- `node --check fanout_workflow.js` exits 0 on a file with a real syntax error,
  because node stops checking once it sees `export` in a `.js` file.
- `test_critic_is_also_fenced` passed on the word "untrusted" appearing anywhere,
  so it would have survived deleting the fence it was named after.
- `test_platform_support` scanned every markdown file in `skills/` and
  `references/` — including the claim document whose claims it existed to check.
  Every needle was present in the claim, so deleting all the real evidence left it
  green.

The pattern is the same each time: the check reads the wrong surface, and passing
proves nothing. It is not carelessness, it is that a passing check looks identical
whether it is working or vacuous, and nobody re-reads a green check.

**So the rule: before you trust a new check, break the thing it checks and watch it
fail.** Delete the fence, corrupt the syntax, remove the evidence file, plant the
credential. If it still passes, the check is decoration. This costs a minute and is
the only evidence that a check does anything at all.

Two habits that follow from it:

- **Never let a check read the document that makes the claim.** Evidence and claim
  must be separate files, or the claim proves itself.
- **Assert the specific thing, not a word that co-occurs with it.** A test that
  greps for "untrusted" passes on prose about untrusted input; a test that asserts
  the tokenized delimiters match each other cannot.

### A check that only sees presence cannot see order

Everything above is about checks that cannot fail. This is the neighboring class: a check
that *can* fail, works exactly as written, and is pointed at the wrong property.

Every validator in this repo asserted presence — a field exists, a name matches a
directory, a number has a source. `gtm-signal-scan` did every required thing and did two of
them in the wrong order: it added contacts to the enrichment trigger list in Step 5 and
scraped their LinkedIn posts in Step 6, while Apollo's summarize-posts step fires on list
membership and reads the posts field. So the summary was written from an empty field and
reported success, and a contact who posts weekly produced the same bytes as one who has
never posted. Presence was perfect. Fixed in 1.9.3.

**When a rule contains the word "before", the check for it has to compare positions.**
`tests/test_posts_before_list_add.py` is the shape: it reads the rule at its source and the
procedure that must obey it, from two different files, and compares indexes. Any rule about
sequencing — scrape before enrich, gate before spend, verify before send — is unchecked
until something compares an order rather than counting occurrences.

Where a check is genuinely hard to falsify by hand, pin it the way
`tests/test_fanout_workflow.py` does: reintroduce the defects into an in-memory copy
and assert each one is caught.

**Then improve the reviewer.** `.coderabbit.yaml` carries per-path instructions;
when a finding shows it lacked repo context, that is a config change and not just
a reply. It already scopes the two rules easiest to get wrong from outside — "do
not invent numbers" means a number a reader could act on as fact, not colloquial
duration; "no client data" whitelists the synthetic names. CodeRabbit also reads
this file, so a convention written here reaches the reviewer.

## Scripts

`skills/gtm-blueprint/scripts/field_gate.py` is the model: standard library only, a
docstring with usage, meaningful exit codes (0 pass / 1 fail / 2 usage error), and
JSON on stdout so results are loggable to the audit trail. New scripts should match
that shape and ship with tests under `tests/`.

Run the tests with `python3 -m unittest discover -s tests -v`.

`scripts/fanout_workflow.js` is the exception to that shape: it is a Workflow-tool
orchestration script, not a CLI, so it has no exit codes and no unit tests. Its rules
instead are that it stays **tokenized** (instance IDs arrive through `args` at call time,
never in the file), it never reads the clock (`as_of_date` is passed in), and its writer
stage is the single place the Vault provenance rules are enforced, so a researcher that
emits a malformed fact fails validation instead of polluting the base. The contract is
[references/fanout-harness.md](references/fanout-harness.md).

**It does not parse as a standalone ES module, and that is correct.** The Workflow tool
wraps the script body in an async function before executing it, which is what makes the
top-level `return` and `await` legal and what injects `args`, `log`, `phase`, `agent`,
and `pipeline`. A module parser reports "Illegal return statement" plus a list of
undefined globals; every one of those findings is right about the syntax and wrong about
the file, and the only way to "fix" the return is to delete the script's output. The file
is not excluded from review: `.coderabbit.yaml` suppresses the known-false syntax
findings specifically and directs the reviewer at the prompt construction instead,
which is where its real risks live.

It is still **syntax**-checked, in CI, by `scripts/check_workflow_script.py`: that
rewrites the one top-level `return` into an assignment and parses the result as a real
module, so every brace and template literal is verified as written. Do not substitute
`node --check` on the `.js` file — node stops checking entirely once it sees `export`
in a `.js` file and exits 0 on a file with a real syntax error, which is how this file
went unchecked in the first place. For behavior, review against the harness reference.

## Connectors

Apollo, Airtable, Apify and Firecrawl are each required, conditionally: Airtable for the
posts base, Apify for post scraping, Firecrawl as the default web extractor. Google Drive,
CB Insights, Brand Kit OS and a warehouse are optional, and each skill degrades explicitly
when one is missing rather than guessing. Six connectors are declared in `.mcp.json` (Apollo,
HubSpot, Airtable, Apify, Firecrawl, Brand Kit OS), each as the vendor's own OAuth server with
no credential in the file; `tests/test_plugin_connectors.py` pins the hosts. HubSpot, as the CRM, is generic with native schema
discovery (`references/hubspot-adapter.md`), and GTM MCP is the hosted dependency described
above, parked for a future version. The authoritative per-connector list is
[references/environment-setup.md](references/environment-setup.md); this paragraph called
Airtable and Apify optional and omitted Firecrawl entirely until 1.9.2. The Research
Vault base is optional in the same way: with its keys empty, the research skills produce
their reports and persist nothing, and say so. Note that
interactively-authenticated MCP connectors may be unavailable in headless or
scheduled runs — a skill that hard-stops on a missing connector will hard-stop
there, which is correct behavior but worth knowing when scheduling a run.
