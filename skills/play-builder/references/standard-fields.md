# Standard and custom Apollo fields

**Standard** fields are the ones the engine's skills read or write for every customer,
whatever their plays. They are created once, at onboarding. **Custom** fields belong to a
play (or to an optional connector) and are created only when a play that needs them is
built. The line follows the repo rule: what is universal is fixed here; what differs by
organization is declared per play.

Each field's ID goes in `instance-config.json` under the key named here; the labels use the
deployment's field prefix (`{INSTANCE_FIELD_PREFIX}`), never "[Claude]", because a field
label becomes a merge token and "[Claude]" would land inside every
`{{contact.<prefix> Opener}}`.

## Standard (created at onboarding)

| Key | Object | Type | Written by |
|---|---|---|---|
| `APOLLO_CF_CONTACT_OPENER` | contact | multi-line text | `gtm-signal-scan` Step 6, per `outreach-audit`'s spec |
| `APOLLO_CF_CONTACT_BLUEPRINT` | contact | multi-line text | `gtm-blueprint` |
| `APOLLO_CF_CONTACT_LINKEDIN_PROFILE_SUMMARY` | contact | multi-line text | the enrichment workflow |
| `APOLLO_CF_CONTACT_RESEARCH_COMPANY_PROFILE` | contact | multi-line text | the research workflow or `company-deep-research` |
| `APOLLO_CF_CONTACT_LINKEDIN_POSTS` | contact | multi-line text | `scrape-linkedin-posts` |
| `APOLLO_CF_CONTACT_PERSONA_INTELLIGENCE` | contact | multi-line text | the enrichment workflow |
| `APOLLO_CF_ACCOUNT_LINKEDIN_COMPANY_SUMMARY` | account | multi-line text | the enrichment workflow |
| `APOLLO_CF_ACCOUNT_COMPANY_LINKEDIN_POSTS` | account | multi-line text | `scrape-linkedin-posts` |
| `APOLLO_CF_ACCOUNT_PLAY`, `APOLLO_CF_CONTACT_PLAY` | both | text | `gtm-signal-scan` Step 1.5: `CODE \| reasoning \| evidence` |
| `APOLLO_CF_ACCOUNT_PLAY_ASSIGNED_ON`, `APOLLO_CF_CONTACT_PLAY_ASSIGNED_ON` | both | date | `gtm-signal-scan` Step 1.5 |

## Custom (created with the play that needs them)

| Key | Needed by |
|---|---|
| `APOLLO_CF_ACCOUNT_GTM_JOBS_WITH_URL`, `APOLLO_CF_ACCOUNT_JD_SUMMARY`, `APOLLO_CF_ACCOUNT_ROLE_ARCHETYPES`, `APOLLO_CF_ACCOUNT_AVAILABLE_GTM_ROLES` | Plays fed by the hiring signal (the field gate requires the first three for it) |
| `APOLLO_CF_ACCOUNT_CBI_MOSAIC_SCORE`, `APOLLO_CF_ACCOUNT_CBI_COMMERCIAL_MATURITY`, `APOLLO_CF_ACCOUNT_NAMED_INVESTORS` | Only with the CB Insights connector |
| `APOLLO_CF_ACCOUNT_TECH_STACK_DETAILS`, `APOLLO_CF_CONTACT_HAS_LINKEDIN`, `APOLLO_CF_CONTACT_STARTUP_SMB_FIT` | Deployment-specific; create only if a play names them |

A play's own new fields go in its `fields.custom` with a purpose, and get an instance key only
if a skill needs to read them by key.

## Creating them

**Check the live tool list before promising a path.** As of 2026-11-28 the Apollo connector
exposes `apollo_fields_index` and no field-creation tool, so field definitions are created in
the Apollo UI and this skill produces the click-sheet for them. An earlier revision of this
file named a field-creation tool; two sessions' live tool lists (Nov 25 and Nov 27, 2026)
do not carry one, and `references/apollo-tool-names.md` is now the checked list. If a creation tool appears in a later connector version, the
first live use creates **one** field and reads it back before doing more; until then the
procedure is:

1. **Look first.** `apollo_fields_index` for the modality. Not set up does not mean not owned:
   a field with the same purpose may exist under another label. Reuse it and record its ID.
   The index is also known to be incomplete (a populated field can be absent from it), so for
   a record that should carry data, read its `typed_custom_fields` directly as well.
2. **Show the exact list and get approval per field**: modality, label, type. A field appears
   on every record of its modality, and picklist or enrichment fields cannot be cleanly undone.
3. **Hand the operator the click-sheet**: one row per field with modality, label and type,
   plain fields only (no AI or enrichment columns from this skill: composition belongs to the
   skills, where the gates are). The operator creates them on Apollo's field-definitions
   page for the matching object (under Settings, in the data-management area; Apollo moves
   and renames these menus, so the skill names the page by what it holds, the list of every
   contact or account field with its label and type, and not by a menu path).
4. **Read each field back** from `apollo_fields_index` and confirm label and type. Apollo has
   accepted writes and stored nothing before (CLAUDE.md, "read the write back"). The index is
   also known to omit fields that exist and hold data, so a field that step 1 found only in a
   record's `typed_custom_fields` is verified differently, in three parts, because the record
   knows the ID and the UI knows the label and neither knows the other:
   - **Where every verification write goes, first**: on a disposable record created for
     this purpose (named so it is obviously a test, deleted afterwards), never on a
     prospect's record. If a disposable record is impossible for this modality, read and
     keep the field's current value on the record you must use, and restore it at the end.
     No write in this step happens anywhere else.
   - **ID, persistence and label, by one sentinel write**: write a value nobody would type
     through the ID (for a text field, `L99-FIELD-CHECK-<ID's last 6 hex>`) and read it
     back through the API; that read-back is the persistence check. Then open the record in
     the Apollo UI: the labeled field showing the sentinel is this ID's label. For a
     picklist, where an option value is not unique to one field, snapshot the record's
     visible fields in the UI before the write, set one option through the ID, and the
     single field that changed is the one; if more than one field changed or none did, the
     mapping is ambiguous and the ID stays `(unlabeled)`. This is the only thing that ties
     an ID to a label; two index-omitted fields of the same type cannot be told apart any
     other way, and a wrong ID in `instance-config.json` fails silently for every later
     run. Delete the disposable record, or restore the saved value, once the label is
     recorded.
   - **Type, on the field-definitions page** (the same page as step 3): the definition's
     type, never inferred from the value's shape, which proves persistence and nothing else.
   Until all three are confirmed the ID is recorded with the label `(unlabeled)` and is not
   written into `instance-config.json`.
5. **If a creation tool exists in the live list**, steps 1, 2 and 4 are unchanged; step 3
   becomes one tool call per approved field, the first one read back before the next.
