# 🤖 Sprint Command Center Skill

This folder holds [`SKILL.md`](./SKILL.md), the operational knowledge base for the **CTDC Sprint Command Center** Claude project: session recovery, domain context, JQL recipes, stakeholder document standards, ticket writing standards, the Jira custom field reference, deck and Slack standards, and the CTDC repo and data model references.

## How it is used

- The Sprint Command Center project instructions on claude.ai point at `claude/SKILL.md`. **Keep this path stable**; if the file ever moves, update the project instructions in the same change.
- Behavioral guardrails (Jira access recovery, scope boundaries) are mirrored in those project instructions. When one changes, update the other.
- `SKILL.md` holds standards and reference data. Discrete components live in their own folders so they can be linked and changed independently:

| Need | Go to |
|---|---|
| A Jira ticket template, or which template to use | [`../jira-templates/`](../jira-templates/) |
| A recurring workflow or SOP | [`../workflows/`](../workflows/) |
| A technical architecture reference | [`../architecture/`](../architecture/) |
| Dated lessons learned | [`../lessons-learned/`](../lessons-learned/) |
| How things changed over time | [`../CHANGELOG.md`](../CHANGELOG.md) |

Repository conventions (naming, writing style, adding a template) are in [`../CONTRIBUTING.md`](../CONTRIBUTING.md).
