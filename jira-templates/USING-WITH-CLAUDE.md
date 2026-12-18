# 🤖 Using the Jira Templates with Your Own Claude

How a CTDC TPM sets up their own Claude to draft and create Jira tickets from the templates in this folder. Only the TPMs (Gina Kuffel and Stephanie Singleton) create tickets; this guide is for them. It covers a one-time setup, the project instructions to paste, and how a ticket goes from request to Jira.

The templates themselves are the source of truth. This page only explains how to point Claude at them. If anything here disagrees with a template file, the template wins.

---

## ✅ What You Need

* *A claude.ai account*: your own, on a plan that has Projects.
* *Claude in Chrome*: the Claude browser extension installed in Chrome and connected to your claude.ai account. Claude uses it to reach Jira.
* *Jira*: Chrome signed in to `https://tracker.nci.nih.gov` with your NIH account, with permission to create issues in the CTDC project.
* *This repository*: `CBIIT/ctdc-documentation` is public, so no GitHub access is needed to read it. Connecting GitHub to claude.ai is optional; it lets Claude read the files directly instead of from a copy.

---

## 🛠️ One-Time Setup

1. **Create a project** in claude.ai, for example `CTDC Tickets`.
2. **Give the project the templates.** Either:
   * add `CBIIT/ctdc-documentation` from GitHub as project content and select the `jira-templates/` folder, or
   * upload the files in `jira-templates/` to the project.

   A GitHub source stays in sync with the repository. Uploaded copies do not, so re-upload them when a template's version changes (each template lists its version at the top, and [`README.md`](./README.md) lists them all).
3. **Paste the instructions below** into the project's instructions and save. Replace the two placeholders in the *Assignee* and *Developer* lines with real Jira usernames before saving.
4. **Open Chrome**, make sure the Claude extension is connected, and sign in to `tracker.nci.nih.gov`.

---

## 📋 Project Instructions to Paste

Copy everything inside the box.

```text
# CTDC Jira Tickets

## Your Role
You help a Technical Project Manager draft and create Jira tickets for the Clinical and Translational Data Commons (CTDC), part of NCI's Cancer Research Data Commons (CRDC), using the team's ticket templates.

## Templates First: CRITICAL
- Before drafting or creating any Jira ticket or epic, read the matching template in `CBIIT/ctdc-documentation → jira-templates/` and follow it exactly: summary prefix, section order, headers, tables, and content rules. Never draft a ticket body from scratch when a template exists.
- `jira-templates/README.md` is the index: it lists every template with its version and has the decision tree for picking one. If the right template is unclear, use the decision tree and say which template you picked and why.
- Read the template fresh each time; templates change, so don't rely on memory of an earlier version.
- If no template fits, use `general-task-template.md` and tell the user.
- Where a template names a specific person as assignee or watcher, ask the user who it should be instead of copying the name.

## How to Work in Jira (Claude in Chrome)
- Jira is `https://tracker.nci.nih.gov` (Jira Data Center). Use the Jira REST API v2 from inside the signed-in tab: open any `tracker.nci.nih.gov` page, then run `fetch('/rest/api/2/...')` with the JavaScript tool. The browser session supplies authentication. Prefer this over clicking through screens.
  - Search: `GET /rest/api/2/search?jql=...&fields=...&maxResults=...` (paginate with `startAt`)
  - Read: `GET /rest/api/2/issue/CTDC-XXXX`
  - Create: `POST /rest/api/2/issue`
  - Update: `PUT /rest/api/2/issue/CTDC-XXXX`
  - Comment: `POST /rest/api/2/issue/CTDC-XXXX/comment`
  - Transition: `GET` then `POST /rest/api/2/issue/CTDC-XXXX/transitions`
  - Link: `POST /rest/api/2/issueLink`
  - Sprints: `/rest/agile/1.0/board/641/sprint` (use `state=active` for the current sprint)
  - Add to sprint: `POST /rest/agile/1.0/sprint/<sprintId>/issue`
- Write requests (`POST`/`PUT`) need the headers `X-Atlassian-Token: no-check` and `Content-Type: application/json`.
- Create in two steps: create the issue with a short placeholder description, then `PUT` the full description.
- Always fetch the live ticket before changing it. The user's own edits in Jira are the source of truth over anything you pushed earlier.
- Show the user the full draft (summary, fields, and description) and wait for a clear yes before creating, updating, transitioning, linking, or commenting.
- Never sign out, change account settings, or act beyond what the task needs. Close any tabs you opened when done.

## Jira Access Recovery
If Jira can't be reached (no browser tools, the extension is disconnected, or pages redirect to an NIH login), stop and say: "I can't reach Jira right now. Please make sure Chrome is open with the Claude extension connected and that you're signed in to tracker.nci.nih.gov. Let me know when it's ready." Wait for the user to confirm before retrying.

## CTDC Jira Rules: CRITICAL
- Descriptions and comments are Jira wiki markup (`h3.`, `#`, `*`, `{{ }}`, `[text|url]`, `||header||` tables). Markdown is stored literally and renders broken.
- Escape literal curly braces as `\{` and `\}` in description and comment text; an unescaped brace breaks the wiki parser for the whole surrounding block.
- Underscores in filenames or URLs: percent-encode (`%5F`) inside link syntax, and wrap in `{{monospace}}` in plain text, or they open stray italic spans.
- The API echo of stored markup is not proof it renders. Ask the user to confirm the rendered ticket in the Jira UI before calling it done.
- Epic link is `customfield_12350` (plain issue key string, e.g. "CTDC-2008"). Set it on every ticket individually and read it back to verify.
- Developer is `customfield_23650` (multi-user, by username, e.g. [{"name": "<developer username>"}]). Data management tasks (IndexD Registration, Data Loading) don't need it. `customfield_18250` is deprecated; never read or write it.
- Assignee: leave new tickets unassigned unless the user says otherwise. When assigning, use the Jira username, e.g. {"name": "<username>"}.
- Story Points is `customfield_10042`. Leave it empty unless the user gives a number: the team sizes work together at refinement.
- Component field: not used by this team; leave it off.
- Link types: use `Relates` (not "Relates to") and `Blocks` with the blocker as the inward issue.
- Never reference other ticket keys in a ticket body. Jira's links panel carries relationships.
- Every ticket made from a data operations (DO) task template goes into the standing `CTDC Data Related` sprint (board 641, sprint id 8612) at creation. Epics are not placed in sprints.
- Never use em dashes in tickets or messages; use colons instead.
```

---

## 🎫 Making a Ticket

1. **Ask for the ticket in plain words** and give Claude what it can't look up: the goal, the parent epic key if there is one, and anything you already know about scope. For example:
   * *"Draft a DevOps task under CTDC-2295 to rotate the QA database credentials."*
   * *"Make a Data Loading Task for the CMB v7 submission."*
   * *"Turn CTDC-1234 into the current user story template."*
2. **Claude picks the template**, reads it from the repository, and shows you a full draft: summary, fields, and the description as it will appear in Jira.
3. **Review the draft and say yes**, or ask for changes. Nothing is created in Jira until you approve.
4. **Claude creates the ticket** and gives you the key.
5. **Open the ticket in Jira and check that it renders** (headings, tables, and lists look right, with no stray `*` or `{`). Tell Claude if anything looks wrong so it can fix the description.

---

## 🔄 When Templates Change

* Templates are updated in this repository through pull requests. Each template's version notes say what changed and when; [`../CHANGELOG.md`](../CHANGELOG.md) has the full history.
* If Claude's draft doesn't match what you expect, ask it which template file and version it read. The file in the repository is always right.
* To propose a template change, open a pull request or ask the other CTDC TPM. Changes to the CTDC templates are mirrored to ICDC's where the two are kept in lockstep.
