---
name: exec-context
description: Build and keep a one-page context file on a senior stakeholder (a prospect's executive, a buying-committee member, a customer's leader), then prep for a meeting or message with them. Use when the user says "build a stakeholder file on", "what does their VP care about", "how will the CFO react to this", "prep me for the meeting with their leadership", "map the buying committee", or before exec-brief or exec-practice when no context on the person exists yet.
---

# Exec Context

Adapted from the `exec-context` skill in [theuncommonexec/exec-skills](https://github.com/theuncommonexec/exec-skills)
at commit `d7de8e5`, from "Be Brief. Be Brilliant. Be Gone." by Yue Zhao (The Uncommon
Executive), published in Lenny's Newsletter. Free to use and share with credit to Yue Zhao;
terms and other sources are in this folder's `ATTRIBUTION.md`.

## Version check (run first, never block)

Run the check in the plugin root's `references/version-check.md` (three sources in order, three outcomes, never blocks) and continue.

## Why

Executive communication is really communication with individual executives. Know what is top
of mind for each one right now, so every ask, answer, update and outreach connects to it.
`exec-brief` and `exec-practice` read what this skill records.

## Where it lives

- **Research Vault configured** (the plugin root's `references/research-vault.md`): the person
  is an Entity; each point is a Fact with its provenance. Map the tags below to the Vault's
  Confidence scale: their own words or actions with a source URL are `verified` or `high`;
  something a colleague told the operator is `low`, with who and when in the Description;
  your interpretation is `inferred`. Only `verified` and `high` may be quoted to anyone.
- **No Vault:** a markdown file in the operator's own workspace, `context-<first-last>.md`.
  Never in this repo.

Check for an existing record first and add to it; never start a second one for the same person.

## Sources, in order

1. **The operator's own knowledge.** Ask for a few lines: their goals, past conversations,
   pushback. Usually the most valuable input.
2. **People who know them.** A champion, a recruiter, an assistant, a colleague. Ask the intel
   questions in `references/intel-questions.md`; ask for advice, not commitment.
3. **Company sources.** Their careers page (hiring shows priorities), filings, funding news,
   press, `company-deep-research` output.
4. **Shared meetings.** Notes or transcripts of meetings the operator attended: the question
   they ask first, what they push back on, the metric they treat as the north star.
5. **Public sources.** Their posts, talks and interviews. Confirm it is the right person;
   same-name people at other companies are common.

## Template (one page)

```
# [Name], [Role], [Company]
Last updated: [date]
## Priorities right now        what they own this quarter, the one or two metrics, success
## Role in this decision       decider, influencer, blocker or user; who they listen to
## Who they answer to          peers, boss, board, customers, market pressure
## In now / avoid now          topics and language that land; topics out of favor
## What gets their attention   evidence, framing, outcomes they respond to
## What makes them push back   recurring objections, sensitivities, past friction
## How they communicate        written or live, data or story, detail, pace, how they decide
## Open threads                commitments and pending asks, with dates
```

## Rules for what you write

- Every point carries its provenance tag or Vault confidence. Keep inferences few.
- Work behavior only: priorities, preferences, decision patterns. Nothing about personality,
  personal life, health or family.
- Write it as if the person might read it one day. Good: "Skeptical of new tools unless tied
  to rep productivity [observed, kickoff call, date]." Bad: "Insecure about her standing."
- This plugin's no-invented-numbers rule applies (the plugin `CLAUDE.md`).

## Preparing for a meeting or message

Read the record for everyone involved and give:

1. For each person, the so what of the topic for them in one sentence.
2. For each person, their likely first question with a one-sentence answer, and their most
   likely objection.
3. Where their priorities conflict, and how to frame the point so it works for the room.
4. An opening line written from the most senior person's priorities.
5. Who to brief one-on-one beforehand so nothing surprises them, and the question to answer
   before they ask it.
6. Topics to avoid raising.
7. When two or more people matter, offer an `exec-practice` panel run.

## Keeping records current

Add dated notes; never overwrite earlier ones, which is also how the Vault supersedes facts.
Flag a changed priority or a new objection at the top. Never override a correction the
operator made by hand.
