---
name: exec-brief
description: Write or tighten any email, reply, follow-up, status update or decision memo to a senior leader (C-suite, VP, Head of, Director, founder, owner) using Be Brief, Be Brilliant, Be Gone (What Changed / Why It Matters / What I Need). Use when the user says "email this VP", "write to the founder", "reply to the CEO", "tighten this exec email", "make this update brief", "draft a decision memo", "follow up with their head of sales", or is drafting any message to a leader outside an enrolled sequence. Sequence openers and blueprint fields keep the shape outreach-audit and gtm-blueprint define; this skill adds the leader framing on top and never restates them.
---

# Exec Brief

Adapted from the `exec-update` skill in [theuncommonexec/exec-skills](https://github.com/theuncommonexec/exec-skills)
at commit `d7de8e5`, from "Be Brief. Be Brilliant. Be Gone." by Yue Zhao (The Uncommon
Executive), published in Lenny's Newsletter. Free to use and share with credit to Yue Zhao;
the terms and the other sources this skill draws on are in this folder's `ATTRIBUTION.md`.

## Version check (run first, never block)

Run the check in the plugin root's `references/version-check.md` (three sources in order, three outcomes, never blocks) and continue.

## What this skill owns, and what it does not

**Owns:** the order and framing of any message to a leader: replies, follow-ups after a reply,
one-off notes outside a sequence, customer and stakeholder updates, asks, and decision memos.

**Does not own:** the sequence opener (its four beats, length and falsifiability tests are
`outreach-audit`'s composition spec, the authoritative opener contract) and the blueprint
field (`gtm-blueprint`). For those, write to their spec and use this skill only for the check
in Step 4 that the observation lands in the leader's own metric. Do not restate either
contract here or in output.

## The three moves

1. **Be brief.** Lead with the single fact this leader most needs, from their seat: the result
   or the outcome for them. Cut team introductions, chronology, methodology and what was done.
2. **Be brilliant.** Tie the point to what they are accountable for now, then widen the
   altitude: other functions, customers, revenue, risk, the long term. More value per word,
   not the fewest words.
3. **Be gone.** One ask with who, what and by when, then stop. No second ask, no P.S.

## Step 1: their priority

Write one line for yourself: "They are accountable for ___ right now." Source it from the
Research Vault's facts on the person and company (the plugin root's
`references/research-vault.md`), the play's persona, `company-deep-research` output, their own
posts, or the conversation. Only `verified` or `high` facts may be quoted to them; anything
`inferred` shapes the angle and is never stated as fact. If you have nothing, say so and ask.

## Step 2: list, then pick

Take the user's notes as they come. List every fact, then pick the one the leader most needs:
what is the so what of the so what, and what is most unexpected? Watch for four habits:
opening with who the sender is, telling events in order, describing what was done instead of
what was found, and framing around the sender's goals instead of the leader's.

## Step 3: write it

Three parts, one or two sentences each, about 30 seconds to read. Drop the labels in
prospect-facing messages; the order carries the structure. The per-message-type mapping
(prospect reply, customer update, ask, decision memo, answer to a question) and the cold-note
and decision-memo modes are in `references/message-types.md`.

1. **What Changed:** the result or the outcome for them.
2. **Why It Matters:** the impact in their metric (revenue, pipeline, retention, cost, risk,
   speed). Don't make them guess.
3. **What I Need:** a specific action, owner and date. An FYI still ends with a next step:
   thank someone, share context, or say "no action needed".

**Numbers:** this plugin's no-invented-numbers rule applies in full (the plugin `CLAUDE.md`).
Every figure comes from the user's data or a source you can name; otherwise write the
qualitative claim or a `[bracketed placeholder]` and ask one question at most.

## Step 4: check before showing it

- Could the leader act after reading only the first sentence?
- Framed around their priority, not the sender's product or work?
- Impact in their metric, sourced or placeholdered? For an opener, does the observation beat
  land in that metric?
- Exactly one ask, with nothing after it but the signature?
- No jargon they don't use, no hedging ("just", "I think", "hopefully"), no em dashes?
- Within any length limit the calling skill or play sets? The shorter limit wins.

## Output

1. The message. Drafts only: this skill never sends. Sending is the operator's call at the
   **pre-send review** gate.
2. What was cut, reordered or broadened, and why.
3. Parked details: facts that were cut, each with a one-sentence answer for a likely follow-up.

Worked before-and-after examples are in `references/examples.md`.
