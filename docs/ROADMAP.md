# Roadmap

Semver discipline: MINOR for additive capability, PATCH for fixes/wording, MAJOR only for breaking changes to how an existing skill is invoked or behaves. Release mechanics live in `MAINTAINING.md` and `CLAUDE.md` ("Shipping a change"): every change lands through a PR, `VERSION` and `.claude-plugin/plugin.json` are bumped together in that PR, and merging a changed `VERSION` to `main` fires the release. Nothing is pushed to `main` by hand. The release workflow's "Sync plugin.json" step survives as a safety net: it does nothing when `VERSION` and `plugin.json` agree (which CI guarantees for every PR) and only commits to `main` if they somehow differ; it stopped being the routine way the manifest got its version in 1.7.1.

## Shipped

Last reviewed 2026-11-28 at 1.17.2. `CHANGELOG.md` is the authoritative per-release record; this section names the structural state, not the versions:

- **Instance / playbook separation.** Every deployment value (Airtable base/table/field IDs, CRM custom-field IDs, list names, mailbox, field prefix) is a `{KEY}` token resolved once into a local, git-ignored `instance-config.json`. `instance-config.example.json`, `references/instance-config.md`, `scripts/validate_instance_config.py`, and `scripts/setup_status.py` support it. The repo never carries a resolved value.
- **Setup as a first-class module.** `SETUP.md` is the sequence; `references/environment-setup.md` and the `environment-setup` skill are the per-connector procedure and its invocable front door. One setup path, not one per skill.
- **The research spine.** The optional Research Vault base plus `company-deep-research`, `jd-intake`, `gap-closer`, `event-attribution`, `gtm-architecture-composer`, and the fan-out harness, all degrading to report-only when the Vault is absent.
- **Front door.** `CLAUDE.md` opens by routing a reader to USE (SETUP, skills) vs. CHANGE (repo conventions); the portable Airtable posts-base and per-connector guides are documented.
- **Motion selection is a choice, not a default.** The five presets (PLG, enterprise, founder-led, channel, regulated) live in `skills/gtm-blueprint/references/motion-templates.md`, plus a **custom-motion builder** (1.6.0) for companies none of the five fit: the same four-part framework (where pipeline hides, shortest honest path to a conversation, trustworthy reporting, closer) under the same falsifiability standard. `gtm-blueprint` Step 3 presents the classification as a recommendation the human can override, choose a different preset, or send to the custom path.

- **Plays, scoring and onboarding as files with shape checks.** A deployment's routes are a plays file (`references/plays.md`, `play-builder`), its scoring a config the engine validates (`gtm-signal-scan`), and `gtm-onboard` lays down the workspace and audits its shape; connectors are declared in `.mcp.json` and GTM MCP is parked (1.11.0 through 1.17.x).

## Next

The running list of confirmed fixes and decided work is kept outside this repo by the maintainer; items below are the open directions, not commitments.

- **Persona/motion presets as provisioning defaults.** The presets exist in `gtm-blueprint`; wiring them (and the custom path) into `provision-gtm-engine` as a first-run choice is the remaining half.
- **`commands/` surface:** `/gtm-scan`, `/gtm-audit`, `/gtm-blueprint`, `/gtm-status`, `/gtm-provision` as thin invocations over the skills.
- **`PLAYBOOK.md`:** the "why" layer (signal-based sourcing, tiered enrichment, show-don't-tell, human gates) for buyers and client teams.
- **Per-tool docs.** Started in 1.19.0 as tool profiles (`references/tool-profiles/`, a fixed six-section template checked by `scripts/check_tool_profiles.py`) for Apollo and HubSpot. The `stack-audit` skill that reads them shipped in 1.20.0 (baseline, recurring audits, KPIs, progress diffs, a paused weekly report). Next: profiles for Apify + Airtable, CB Insights and Brand Kit OS, then the growth-model playbooks starting with product-led.
- **Multi-LLM pastable prompt layer; Brand Kit OS fast-signup card integration.**

## Parallel track (not repo-versioned)

Connector directory submission; GTM-layer schema roadmap (ICP+, positioning, objections, signals, attack angles, structured anti-slop).
