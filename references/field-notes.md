# Field notes

What worked, found by a team running GTM OS and accepted as a default for every install.
[`known-failure-modes.md`](known-failure-modes.md) records what broke; this file records
what helped. Both exist so the next team finds it the cheap way.

## How a note gets here

1. A team writes a field report with the `gtm-os-feedback` skill (kind `field-report`). It is
   a redacted markdown file they share with the maintainer; nothing is filed automatically.
2. The maintainer decides whether the learning holds for every install, not only for the
   company that found it. Most reports are useful and still company-specific; those stay out.
3. An accepted learning becomes one dated row below, in the maintainer's own words, with no
   company named. The raw report never enters the repository.
4. If the learning changes how a skill or tool profile should work, that change ships in the
   same release, and the row says where.

**A figure in a row needs a source a reader can check.** A before-and-after from one company's
stack audit is evidence for that company, not a benchmark, so a row says what changed and
in which direction, and quotes a number only when its source is public and linked. This is the
repo's no-invented-numbers rule.

## Format

`YYYY-MM-DD | platform or skill | what was learned | what changed in the plugin, if anything`

## Notes

No entries yet.
