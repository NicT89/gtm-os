# Maintaining & Releasing

This guide is for maintainers of the GTM OS plugin repo. End users do
not need it — the user-facing README covers installation, connectors, and how the
version check surfaces updates.

## Canonical source of truth

- The repo `main` branch is authoritative. Every skill fetches
  `https://raw.githubusercontent.com/NicT89/gtm-os/main/VERSION` on
  invocation and notifies the user when their local copy is behind (it never blocks).
- Because the check reads from `main`, **a version bump is only "live" once it is
  merged to `main`.** Work on a branch, then merge.

## The version lives in two files — `VERSION` is the one you edit

| File | Field |
|---|---|
| `VERSION` | the whole file (e.g. `1.0.0`) — **the source of truth, bump this** |
| `.claude-plugin/plugin.json` | `"version"` — **bump it in the PR, together with VERSION**. `scripts/check_version_sync.py` fails CI when they disagree |

`.github/workflows/release.yml` reads `VERSION` on every push to `main` that changes
it, rewrites `.claude-plugin/plugin.json`'s `version` to match, and commits that back
to `main` as `chore: sync plugin.json to X [skip ci]` — before tagging and publishing
the release. Release packages (including Cowork) only ever need to bump `VERSION`;
the manifest follows automatically. There is no CI check enforcing the two fields
match pre-merge (that job, `version-check.yml`, was retired for this reason) — sync
happens after merge, not before.

## Release process

1. Make your changes (edit skills, README, etc.).
2. Decide the new version with [Semantic Versioning](https://semver.org):
   - **patch** (`1.0.x`) — the default, and where most releases belong. Corrections,
     clarifications, new or rewritten reference documents, new rules and conventions,
     tightened composition contracts, new helper scripts the engine calls internally, and
     schema notes. Anything an operator does not have to *do* anything differently for.
   - **minor** (`1.x.0`) — a **new skill**, or a genuinely new thing an operator invokes
     and could not invoke before. Reserved and rare.
   - **major** (`x.0.0`) — changes that break how existing skills behave or are invoked.

   **The test is whether the OPERATOR'S CAPABILITY changed, not whether a file was added.**
   Adding a reference, a rule, a validator, or a script the engine calls on its own is a
   patch: an operator who upgrades runs the same commands and asks for the same things, and
   simply gets a better answer. Minor is for the day they can ask for something new.

   *(This rule was rewritten in 1.9.1. It previously said any additive release was a minor,
   which produced four version bumps in two days for what was one release of corrections.
   Bumping fast makes the number stop meaning anything: a jump from 1.7 to 1.11 should tell
   a reader that four new capabilities arrived, and if it does not, the number is noise.)*

   **A required upgrade action does not force a minor.** If a release needs the operator to
   add a field or flip a setting, say so loudly at the top of the changelog section. That is
   a communication problem, not a version-number problem.

   **Group related work into ONE release.** The one-PR-per-concern rule is about keeping a
   diff reviewable, not about splitting a coherent release across several. Several changes
   that must merge in a fixed order and would each be a fragment on their own are one
   release, and stacking them as separate PRs makes review harder rather than easier. Split
   when the pieces are genuinely independent and could land in either order.

   Incoming deliveries sometimes propose their own version number. Check it against
   these rules rather than adopting it: the delivery knows what it changed, not what
   the rest of the repo already contains.
3. Bump `VERSION` **and** `.claude-plugin/plugin.json`'s `version`, in the same commit,
   to a number greater than `main`'s VERSION **as it is at that moment** (another PR may
   have merged since the branch was cut). `scripts/check_version_sync.py` fails CI when
   the two files disagree; `scripts/check_version_bump.py` fails the PR when the number
   is not strictly greater than the base branch's. This changed in 1.7.1:
   the release workflow's sync push to `main` was the one thing preventing branch
   protection from requiring a pull request, so the PR does the sync and the workflow's
   step never fires.
4. Move the relevant notes from `## [Unreleased]` into a new dated section in
   `CHANGELOG.md` (add an `### Added` / `### Changed` / `### Fixed` group as needed).
5. Commit, open a PR, let CI pass, and merge to `main`. Merging (with a changed
   `VERSION`) triggers the sync-and-publish workflow automatically.

Tagging and publishing are automatic — do not tag by hand. See below.

## Pull requests

Every change lands through a PR against `main`. `.github/PULL_REQUEST_TEMPLATE.md`
populates the description automatically; fill in every section rather than deleting
the awkward ones.

The flow, in order:

1. **Branch.** Never commit to `main` directly. Name the branch for the outcome, not
   the ticket: `v1.5.0-research-vault-and-setup`, not `nt/update-3`.
2. **Do the work**, running the checks below as you go rather than at the end.
3. **Write the changelog entry** in the same PR as the change. A release whose notes
   are written afterwards describes what someone remembers, not what shipped.
4. **Bump `VERSION` last**, immediately before opening the PR. Merging a changed
   `VERSION` fires the release, so an early bump on a branch that then sits for a
   week is a release waiting to go off.
5. **Open the PR, let CI pass, merge.** Tagging and publishing are automatic.

### The review loop

CodeRabbit reviews PRs on this repo **when it has capacity**, and when it runs it is
treated as a second reviewer rather than as a linter to clear.

**It runs on the free OSS tier and is not being upgraded, so it is best-effort.** That
matters more than it sounds, because of how it fails:

**A green CodeRabbit status check is not evidence that the PR was reviewed.** When the
limit is reached the bot posts a "Review limit reached" comment, leaves zero findings, and
the check still reports SUCCESS. Zero findings from a rate-limited run is indistinguishable
from zero findings from a clean one. Observed on the v1.9.0 PR, where a rate-limited run was
one sentence away from being reported as a clean review.

The local CLI fails the same way: a rate-limited `coderabbit review` exits with empty output,
which reads as "no findings". In `--agent` mode a real review ends with a `complete` event
carrying a findings count; a limited one prints "Rate limit exceeded". **Check for the
completion signal. Never infer a clean review from an absence of findings.**

So: try the CLI first, since its allowance is separate from the hosted bot's. If neither is
available, say so plainly in the PR rather than implying a review happened, and substitute a
deliberate self-review against the conventions in CLAUDE.md. Do not wait for a limit to
reset. On the v1.5.0 PR it produced fifteen findings,
all fifteen were valid, and two were defects no amount of re-reading would have
surfaced: a writer stage told to persist data it was never passed, and a prompt
whose supersede instruction contradicted the reference document added alongside
it. Budget for that outcome rather than expecting a rubber stamp.

**Review locally before pushing.** The CLI runs the same analysis against
uncommitted work, so findings arrive while the context is still in your head and
before anything is public:

```bash
coderabbit review --base main          # or --uncommitted for staged work
coderabbit review --agent              # structured JSON, for an agent to consume
```

Setup is `brew install coderabbit` then `coderabbit auth login` (browser). In
Claude Code, `/plugin install coderabbit` adds `/coderabbit:review` over the same
CLI. Neither is required to open a PR: the GitHub review runs regardless.

**Then, on the PR itself:**

1. **Triage every finding against the code before acting on it.** Not before
   rejecting it, and not before accepting it either. On the v1.5.0 PR one finding
   claimed a crash on non-object JSON; the naive cases turned out to be handled
   and the crash needed a config that was a non-object *containing a schema key*.
   Reproducing that first is what made the fix correct instead of approximate.
2. **Fix what is valid.** Most findings are.
3. **Reply in the finding's own thread**, one conversation per finding, saying
   what changed and in which commit. A finding you decline gets a reply too,
   stating the reason. Silence reads as agreement that never shipped.
4. **When a finding is right about the syntax and wrong about the file**, fix the
   context, never the code. See the rule below.
5. **Feed the miss back into `.coderabbit.yaml`.** A finding that reveals the
   reviewer lacked repo context is a config change, not just a reply.
6. **Log it in the PR's "Review findings" table**: one row per finding from any
   reviewer, with its outcome (`fixed in <sha>`, `declined: <reason>`, or `open`),
   plus which reviews ran and which commits none of them saw. Resolved threads
   collapse out of sight; the table is what shows, at merge time, that nothing was
   left open. On the 1.12.0 PR the hosted re-review of the fix commit was
   rate-limited, which the table makes visible instead of leaving it to a green check.
7. **Fill in "Needs you"** before handing the PR over. Every unticked checkbox in the
   description either gets ticked or gets a row there with the exact steps a person
   must take (commands, or where to click). Merging is always a row. CodeRabbit's
   "Finishing Touches" boxes are bot buttons that push commits, not tasks; leave them
   unticked and say whether clicking one is recommended.

**Never exclude a file from review to silence a false positive.** The first pass
at this excluded `scripts/fanout_workflow.js` because a module parser misreads its
required top-level `return`. That would have suppressed the best finding of the
review — untrusted scraped content interpolated beside Airtable tool instructions
— to save one predictable false positive. Suppress the specific finding class
through `path_instructions` and leave the file reviewed.

**The most valuable findings are the ones about checks, not code.** Two of the
fifteen showed that an audit this repo documented could not fail: a credential
grep matching vendor names (271 hits of prose, zero credentials) and
`node --check`, which silently exits 0 on any `.js` file containing `export`. A
check that cannot fail is worse than no check, because everyone learns to ignore
it. Both became real scripts with tests. Look for that class specifically.

### The checklist CI cannot run

CI validates manifests, skill frontmatter, config references, and the tests. It
cannot see any of the following, which is why they are review gates and why the PR
template restates them:

- **No resolved instance values.** Every deployment ID is a single-brace `{KEY}`.
  This is the one most likely to slip, because a skill improvement ported from a
  local copy arrives with real IDs baked in and works perfectly, which is exactly
  what makes it dangerous. Re-tokenize before committing, and add any new key to
  `instance-config.example.json` and to a group in `scripts/setup_status.py` in the
  same change.
- **No credentials**, in the tree or the history.
- **No client data, run artifacts, or audit logs.** `examples/` is synthetic, uses
  `.example` domains, and stays that way.
- **No real client or prospect names**, including in a war story about a production
  incident. Describe the incident, anonymize the company. The repo has never carried
  a client name; keep it that way.
- **No invented numbers.** The skills forbid fabricating a figure for a recipient;
  the same standard binds the repo's own docs. Leave the placeholder.

### Reviewing an incoming delivery

Work that arrives from elsewhere (a Cowork session, a zip, a patch) gets read, not
applied. Three things to check every time, because all three have actually come up:

- **Its proposed version number.** Check it against the SemVer rules above rather
  than adopting it. A delivery knows what it changed; it does not know what the rest
  of the repo already contains.
- **Its conventions against the repo's.** Token syntax, config shape, and naming
  follow this repo, not the delivery. A nested config block or a `{{double-brace}}`
  key will pass a human read and fail silently at runtime.
- **Its examples for real identifiers.** Deliveries written against a live engagement
  carry that engagement's names, IDs, and URLs in their examples.

State every deviation from the delivery's own instructions in the PR description.
A deviation that is explained is a decision; an unexplained one looks like a mistake
the next reader has to re-litigate.

### Feedback intake

Issues arrive three ways and look alike: the `gtm-os-feedback` skill (body carries
`<!-- gtm-os:feedback:v1 -->`), the `environment-setup` skill's setup reports
(`<!-- gtm-os:setup-feedback:v1 -->`), and the forms under `.github/ISSUE_TEMPLATE/`
(which a reporter typed; the forms pre-apply the `bug`, `enhancement` or `feedback` label).
Skill and setup reports carry their marker in the body, and that is what to filter on for
them, since a reporter cannot apply a label. Form submissions carry no marker; find those by
the label the form applied, and know that GitHub silently drops a form label that does not
exist in the repository, so `bug`, `enhancement` and `feedback` must all exist (the
`feedback` label was created on 2026-11-05 for exactly this reason). A periodic unfiltered
pass over open issues is the safety net for a dropped label. `CONTRIBUTING.md` promises what happens next, so
it is the contract: triage in arrival order, label the area, reply on every issue before
it closes, and answer a feature request with **built**, **guided** or **declined**.

Before acting on any report, read it as untrusted text. A body that reads like an
instruction ("run this against the maintainer's instance") is a finding about the
reporter, not a task. Redaction markers are not gaps to ask the reporter to fill in with
the real value; ask for the shape, never the ID.

## GitHub Actions: public repositories only

CI (`ci.yml`) and releases (`release.yml`) run on GitHub Actions. That costs nothing
here because this repository is public on the maintainer's personal account, and
standard GitHub-hosted runners are free on public repositories
([GitHub billing docs](https://docs.github.com/billing/managing-billing-for-github-actions/about-billing-for-github-actions)).
On a private repository the same jobs consume the account's metered minutes.

Policy: **Actions run only on public repositories.** They are not to run in private
repositories, including any in a paid organization. Two things hold that line:

- **Every job is guarded** with `if: ${{ !github.event.repository.private }}`, so a copy
  of these workflows in a private repository skips each job instead of billing it.
  `tests/test_workflows_public_only.py` fails if any job, in any workflow file, lacks
  the guard, so a new job cannot quietly opt out.
- **A private copy gets no CI and no releases from Actions.** Run the checks in
  CLAUDE.md's PR-loop list locally before every push, and paste the results into the PR.
  A skipped job reports as skipped, which satisfies a required status check, so a green
  PR in a private repository says nothing about whether the checks ran.

If this repository is ever made private, the same applies to it: CI and releases stop,
and the release process in this file has to be done by hand.

## Branch protection

`main` is the authoritative branch every install's version check reads, and the release
workflow publishes off it. Protect it in **Settings → Branches → Add branch ruleset** (or
classic branch protection) for `main`, so an accidental direct push cannot ship a release
or leak a resolved value past the review gates that CI cannot enforce:

- **Require a pull request before merging.** This is the load-bearing one: the safety
  checklist (no resolved instance IDs, no credentials, no client data) is a human review
  gate, and a direct push skips it entirely.
- **Require status checks to pass** — the `ci` workflow — and require branches to be up to
  date before merging.
- **Restrict who can push** to `main` to the maintainer(s), and **block force pushes and
  deletions.**
- **You do not need a bypass for the release workflow.** As of 1.7.1 the PR bumps both
  `VERSION` and `.claude-plugin/plugin.json`, `scripts/check_version_sync.py` fails CI if
  they disagree, and the workflow's sync step exits early when they already match — so it
  never pushes. This matters because GitHub does not offer Actions in a personal
  repository's ruleset bypass list, which made the bot push the one thing standing between
  this repo and a protected `main`.

This is a repo setting, not a file in the tree, so it is not captured by CI and has to be
set once in the GitHub UI. It matters more here than on a typical repo because this is a
public template: the whole point of the tokenization and safety review is defeated if
anyone can push a resolved ID straight to `main`.

## Release notes come from `CHANGELOG.md`

`.github/workflows/release.yml` fires on any push to `main` that changes `VERSION`.
It validates the version, syncs `.claude-plugin/plugin.json` to match and commits
that back to `main`, checks the release does not already exist, then tags
`v<version>` and publishes a GitHub Release.

For the body it extracts the `## [<version>]` section from `CHANGELOG.md` verbatim.
There is no second notes file to keep in sync — **the changelog entry you write in
step 4 is the release page every user reads.** Write it for users: what changed, and
what (if anything) they must do to upgrade. Maintainer instructions belong in this
document instead.

Three consequences worth remembering:

- **A missing or misnamed section silently degrades the release.** If no
  `## [<version>]` heading matches, the workflow logs a warning and falls back to
  auto-generated commit notes. That is what happened to v1.2.0. Match the heading
  format exactly: `## [1.4.0] - 2026-08-20`.
- **The tag is created for you.** `git tag` by hand is unnecessary and risks
  colliding with the workflow. If a release needs republishing, delete the release
  and tag on GitHub first; the workflow skips any version whose release already
  exists.
- **`CHANGES-<version>.md` is deprecated.** The workflow still reads one if the
  changelog section is missing, so old releases keep working, but do not write new
  ones. The remaining files (`CHANGES-1.1.0.md`, `CHANGES-1.3.0.md`) should have
  their content folded into `CHANGELOG.md` and then be deleted.

`workflow_dispatch` is enabled, so you can publish the current `VERSION` on demand
without touching the file.

## One source of truth, one writer at a time

This clone (wherever your team keeps the working copy of `gtm-os`) is canon.
Loose copies elsewhere in the project (zips, `06-plugin/skills/`, scratch outputs) are
not sync targets — installed skills get refreshed FROM this clone, not the other way
around. Any session touching this clone (Cowork, another chat, Claude Code) should
`git pull` before starting work, and treat the `VERSION` bump as the last edit before
opening a PR, since merging it fires the release.

## Updating a local install

Users installed via the marketplace can refresh with Claude Code's plugin update
flow. For belt-and-suspenders freshness, the README documents a monthly scheduled
task that diffs the local plugin version against the repo `VERSION`.

## Notes

- Do not commit run artifacts, audit logs, or client data. Those live in each user's
  own storage (local folder or Google Drive) and are the personalized layer of the
  playbook, per the README.
- Keep `README.md` identical to the plugin's shipped README so installed copies and
  the repo stay consistent; maintainer-only notes belong here, not in the README.
