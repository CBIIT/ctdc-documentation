---
name: ctdc-sprint-command-center
description: "Operational knowledge base for the CTDC Sprint Command Center Claude project. Contains SOPs, workflow templates, JQL recipes, stakeholder doc standards, demo day artifacts, retro format, deck standards, and session recovery procedures for the Clinical and Translational Data Commons (CTDC) engineering team."
---

# 🚀 CTDC Sprint Command Center: Skill Knowledge Base

> **Project:** Clinical and Translational Data Commons (CTDC)
> **Ecosystem:** Cancer Research Data Commons (CRDC)
> **Team:** React web application engineers
> **Claude Project:** Sprint Command Center
> **Last Updated:** 2026-12-03 (Section 16g: assay modeling rules)

---

## 📋 How This File Works

This SKILL.md contains **operational knowledge**: workflows, SOPs, templates, and domain context. It is loaded by Claude when relevant to a task.

**Behavioral guardrails** (like Jira access recovery and scope boundaries) are mirrored in the **Claude.ai Project Instructions** for the Sprint Command Center project. When updating one, update the other.

---

## 1. 🌐 Session Recovery & Infrastructure

### 🌐 Jira Access Recovery

Jira (`https://tracker.nci.nih.gov`, Jira Data Center) is reached through **Claude in Chrome** using the user's own signed-in session; the REST API v2 is called with `fetch('/rest/api/2/...')` from inside a signed-in tracker tab. There is no Atlassian MCP and no Docker container (both retired 2026-11-02; see `archive/jira-atlassian-mcp-legacy.md`).

If Jira can't be reached (no browser tools, the extension is disconnected, or pages redirect to the NIH login page), do not attempt workarounds and do not ask for pasted ticket data. Surface the issue immediately:

> "🌐 I can't reach Jira right now. Please make sure Chrome is open with the Claude in Chrome extension connected, and that you're signed in to tracker.nci.nih.gov. Let me know when it's ready and I'll pick up right where we left off."

Wait for the user to confirm before retrying any Jira operations. A `GET /rest/api/2/myself` response can be served from the browser cache, so confirm a session with a fetch that uses `cache: 'no-store'` from a real tracker page rather than by opening that URL directly.

---

## 2. 🧬 Domain Context

### About CTDC

The **Clinical and Translational Data Commons (CTDC)** is part of the NCI's Cancer Research Data Commons (CRDC). It provides researchers with access to clinical trial data and translational research datasets, enabling discovery across multiomics and clinical data types.

- **Frontend:** React web application (Bento Framework)
- **GitHub org:** CBIIT
- **Canonical entry point:** `CBIIT/crdc-ctdc-starter-kit`: a meta-repo that pins all CTDC component repos as git submodules. This is the source of truth for which repos are part of the active CTDC system. See Section 17.
- **Key repos (active):** `crdc-ctdc-ui`, `crdc-ctdc-backend`, `crdc-ctdc-files`, `crdc-ctdc-authn`, `crdc-ctdc-dataloader`, `crdc-ctdc-interoperation`, `bento-ctdc-static-content`, `ctdc-deployment`, `ctdc-model`, `ctdc-readMe-content`
- **Sister project:** Integrated Canine Data Commons (ICDC); same ecosystem, separate Jira project
- **Jira project key:** `CTDC`
- **Jira board ID:** `641`

### Multiomics Context

The team works with multiomics data: this means datasets that combine multiple biological measurement types (genomics, proteomics, transcriptomics, etc.). When writing tickets or summaries for stakeholders, explain multiomics concepts simply: *"data that measures many different biological signals from the same samples, like reading both the DNA instructions and the proteins those instructions produce."*

---

## 3. 🗺️ Scope Boundaries: Which Claude Project to Use

| Task | Go To |
|------|-------|
| Sprint planning, ticket management, daily standups | 🚀 **Sprint Command Center** (this project) |
| Portfolio-level planning, roadmaps, cross-project priorities | 📁 **Portfolio & Roadmap** project |
| Browser testing, screenshots, UI automation | 🌐 **QA & Testing** project |
| Microsoft/Azure documentation lookup | 🔍 Web search or dedicated project |

---

## 4. 🔍 JQL Recipes

Frequently used JQL queries for the CTDC project.

### Current Sprint
```
project = CTDC AND sprint in openSprints() ORDER BY priority DESC
```

### Specific Named Sprint
```
project = CTDC AND sprint = "CTDC Sprint 25"
```
> **Always verify the sprint name matches the sprint you intend to review.** Use `GET /rest/agile/1.0/board/641/sprint?state=active` to confirm start/end dates align with your meeting date. Active sprint is different from the sprint being reviewed.

### Blocked Items
```
project = CTDC AND sprint in openSprints() AND status = "Blocked" ORDER BY updated ASC
```

### Epic and All Child Issues
```
project = CTDC AND ("Epic Link" = CTDC-XXXX OR parent = CTDC-XXXX) ORDER BY issuetype DESC, status ASC
```

### Recently Updated (last 24 hours: daily standup prep)
```
project = CTDC AND updated >= -24h ORDER BY updated DESC
```

### Overdue (past due date, not done)
```
project = CTDC AND due < now() AND status != Done ORDER BY due ASC
```

### Unassigned Open Issues
```
project = CTDC AND sprint in openSprints() AND assignee is EMPTY AND status != Done
```

### Items in Review/QA (good for standup)
```
project = CTDC AND sprint in openSprints() AND status in ("In Review", "QA", "Testing")
```

### Release Tickets by Fix Version (one per release)
```
project = CTDC AND fixVersion = "CTDC <YYYY> Q<N> Software Release" AND issuetype not in ("Test", "Test Set", "Test Execution")
```
Releases through 2026 used one Fix Version per component (for example `CTDC FE 1.3.0.3`); query those with `fixVersion in (...)` when looking back.

---

## 5. 📄 Stakeholder Document Standards

### Overview

Leadership and stakeholder summary documents are **never** Jira links: they are polished `.docx` files stored in the `epic-summaries/` folder at the root of this repository. Each epic gets its own subfolder with versioned files.

**Repository path:** `CBIIT/ctdc-documentation/epic-summaries/`
**Full SOP:** See `epic-summaries/README.md`

---

### 5a. Authorship & Affiliation

**Critical:** The preparer is affiliated with **Frederick National Laboratory for Cancer Research (FNL)**, not NCI or CBIIT. NCI/CBIIT is the federal sponsor. Always reflect this distinction.

| Field | Value |
|---|---|
| **Prepared By** | Gina Kuffel, Senior Technical Project Manager |
| **Organization** | Frederick National Laboratory for Cancer Research (FNL) |
| **Supporting** | NCI / Center for Biomedical Informatics and Technology (CBIIT) |
| **Program** | Cancer Research Data Commons (CRDC) |

---

### 5b. Brand & Formatting Standards

| Property | Value |
|---|---|
| **Page size** | US Letter (8.5" × 11"): NEVER A4 |
| **Font (docs)** | Arial throughout |
| **Font (decks)** | Georgia (headers) + Calibri (body): see Section 11 |
| **NIH Blue** | `#20558A`: section headers, cover accent bar, table header backgrounds |
| **NIH Red** | `#BE0000`: risk/blocker callouts, "At Risk" status badges, critical notes |
| **Light Blue** | `#EAF1F8`: alternating table rows, subtle backgrounds |
| **White** | `#FFFFFF`: header text on dark backgrounds |
| **Jira links** | Footnotes only in docs: never inline URLs (keeps docs readable in print) |
| **Jargon** | Minimize; always add plain-English parentheticals when technical terms are unavoidable |

---

### 5c. Document Structure

Every epic summary `.docx` follows this section order:

1. **Cover Page**
   - Document title (epic name + ": Epic Summary")
   - Jira key, version, date, status badge
   - Prepared by / organization block (FNL as preparer, NCI/CBIIT as sponsor)

2. **Executive Summary** (3–5 sentences, plain English)
   - What problem does this epic solve?
   - Why does it matter to researchers/users?
   - What is the expected outcome?

3. **Scope & Objectives**
   - In-scope deliverables (bullets)
   - Out-of-scope callouts

4. **Work Breakdown** (table)
   - Columns: Ticket Key | Summary | Type | Status | Assignee | Story Points
   - Grouped: Stories → Tasks → Bugs → Sub-tasks

5. **Progress Summary**
   - % complete, story points burned/total, sprint association

6. **Risks & Blockers** (table)
   - Columns: Ticket | Issue | Impact | Mitigation
   - If none: state explicitly

7. **Diagrams & Visuals**
   - Architecture diagrams, data flow diagrams, mockups from Jira attachments
   - If none: *"No diagrams attached to this epic at time of publication."*

8. **Next Steps & Open Questions**

9. **Document History** (version table at end)
   - Columns: Version | Date | Author | Summary of Changes

---

### 5d. Versioning Rules

Files are stored as: `CTDC-XXXX-summary-v{MAJOR}.{MINOR}.docx`

| Version Bump | When to Use |
|---|---|
| `v1.0` | First published version |
| `vX.(Y+1)` | Minor update: ticket status changes, assignee corrections, wording fixes |
| `v(X+1).0` | Major revision: scope change, re-planning, new phases added |

> **Never overwrite an existing file.** Always create a new versioned file and commit with a descriptive message.

---

### 5e. How Claude Generates Epic Summary Docs

1. Pull epic + all child tickets from Jira via `GET /rest/api/2/search` (use JQL: `"Epic Link" = CTDC-XXXX OR parent = CTDC-XXXX`)
2. Populate all template sections from ticket data
3. Generate `.docx` using `docx` npm package (US Letter, Arial, NIH Blue/Red branding)
4. Validate the file
5. Commit to `epic-summaries/CTDC-XXXX-short-name/CTDC-XXXX-summary-v1.0.docx`
6. Update `epic-summaries/README.md` Registered Epics table

---

### 5f. 🏛️ Architecture Leadership Documents (`.docx`)

A second category of leadership document exists alongside epic summaries: **architecture leadership overviews**. These are distilled, non-technical `.docx` files that translate technical architecture documents into stakeholder-readable summaries.

**The pattern:**
- The **source of truth** is a `.md` architecture reference file in `architecture/` in this repo (e.g., `architecture/file-download-and-auth-stack.md`)
- The **leadership deliverable** is a `.docx` distilled from it, stored in the **CTDC Architecture** folder in SharePoint
- The two are maintained in parallel: the `.md` evolves with engineering details; the `.docx` is updated when the leadership-facing content materially changes
- The `.docx` version is **independent** from the `.md` version: start at `v1.0` for the first published `.docx` regardless of what version the source `.md` is at

**Document structure for architecture leadership overviews** (7 sections, in this order):

1. **Purpose**: what this document covers and who it's for
2. **Background**: what types of data/files exist and how they're accessed (use a table)
3. **Integration Points**: what NCI/CRDC services are involved and why (explain in plain English; no service internals)
4. **How It Works**: numbered plain-English step-by-step flow of the end-to-end process
5. **Access Model**: table summarizing authentication and access control rules
6. **Audit & Compliance**: what gets recorded per download/event, and any known gaps
7. **Key Notes for Leadership**: bullet summary of the most important facts for a program officer or CIO

**Naming convention:** `[PROJECT]_[Topic]_LeadershipOverview_v{MAJOR}_{MINOR}.docx`
- Example: `CTDC_FileDownload_LeadershipOverview_v1_0.docx`

**Versioning:**

| Version Bump | When to Use |
|---|---|
| `v1.0` | First published `.docx` for this topic |
| `vX.(Y+1)` | Minor update: wording, corrections, clarifications |
| `v(X+1).0` | Major revision: significant new content, structural change, or underlying architecture changed |

> **Never overwrite an existing file.** Always create a new versioned file.

**Storage:** SharePoint → **CTDC Architecture** folder

**Source `.md` location:** `CBIIT/ctdc-documentation/claude/architecture/`

**When to update the `.docx`:** When the source `.md` changes in a way that affects leadership-relevant content (e.g., a compliance gap is resolved, an access model changes, a new integration point is added). Purely technical corrections to the `.md` that don't change the leadership narrative do not require a new `.docx`.

---

## 6. ☀️ Sprint Reporting Templates

### 6a. Daily Standup Prep Checklist
Run these checks before each standup:
1. Pull blocked items: `status = "Blocked"` in current sprint
2. Pull items with no update in 48+ hours: `updated <= -48h` in current sprint
3. Surface anything that moved to Done since yesterday
4. Flag any tickets past their due date
5. Note any tickets with no assignee

---

### 6b. 🔢 Verify Before You Count: A Rule, Not a Suggestion

**Always verify Jira totals in code before building charts, narrative, or deck content.** Never hand-count from a JSON dump.

**Required workflow:**
1. Pull the sprint/release/epic tickets with a single `GET /rest/api/2/search` call (page with `startAt`)
2. Write a short Node or Python script that reads the raw JSON, tallies by status / type / assignee, and prints counts
3. Use those verified counts to populate the deck, doc, or Slack message
4. Never guess or eyeball the totals from chat or JSON

**Why this matters:** Confusing "In Progress" with "In Progress + Ready for Review + Ready for QA + Testing" is easy when they're all `In Progress` category. Confusing "Reopened" with "Open" is easy. Hand-counting a 40-ticket sprint across 8 statuses is where mistakes land in stakeholder materials.

**Also verify before building:**
- **Sprint name**: the sprint being reviewed is NOT the active sprint (active = next one). Use `GET /rest/agile/1.0/board/641/sprint` to confirm dates match the meeting date.
- **Ticket counts per metric**: total, done, carry-over, by status, by type, by assignee. All should sum correctly.
- **Release scope**: one Fix Version per Production release (`CTDC <YYYY> Q<N> Software Release`, `CTDC <YYYY> Q<N> Hot Fix`). Cross-reference the release notes against that Fix Version and the microservice versions against the package's `versions.yaml`. Gaps reveal tagging hygiene issues.

---

### 6c. Sprint Review Summary Format (Enhanced)

```
## Sprint [N] Review: CTDC
**Sprint Dates:** [start] → [end] (pulled from Jira, not memory)
**Sprint Goal:** [exact goal text from Jira sprint record]

### 🎯 Goal Scorecard
[X] of [Y] goals delivered. Each goal scored: ✓ DELIVERED / ▲ PARTIAL / ✗ NOT STARTED.
Score against the Jira-recorded sprint goal, not raw ticket completion.

### 📊 Velocity (story points first, ticket counts alongside)
Story Points = `customfield_10042`. The team has always used story points; the points trend starts with Sprint 32. Completion = `resolutiondate` on or before the sprint end; status at close comes from changelogs. Epics are excluded from the counts (data submission epics are long-running and do not count toward velocity).
- Total: P pts (T tickets)
- Closed at close: Y pts (Z%) · (N tickets, M%)
- In Motion (In Progress + Ready for Review + Ready for QA + Testing): A pts (tickets)
- On Hold: B pts (tickets)
- Open / Reopened: C pts (tickets)
- Carry-over: (Total − Closed) pts (tickets)

### 🧩 Breakdown by Work Type
- User Stories: closed pts / total pts (closed tickets / total tickets)
- Tasks: closed pts / total pts (closed tickets / total tickets)
- Bugs: closed pts / total pts (closed tickets / total tickets)

### 👥 Who Closed What
Credit the builder from the Developer field (`customfield_23650`, first listed), shown next to assignee at close. The assignee on a closed ticket is usually QA (Valentina), so recognize her separately for the QA gate. DevOps tickets closed by Michael Fleming are credited to the Developer (usually Charles Ngu).

### 🚀 Release Scope (if a release shipped in this sprint)
- Versions shipped (FE, BE, File Service, Auth, Interoperation, DMN Core, DMN Standalone)
- Tickets in the release's Fix Version
- Data gaps worth naming (a changed microservice version with no ticket pull request in that repository; tickets shipped without the release Fix Version)

### ✅ Completed Work
[table: key | summary | type | assignee]

### 🔄 Carried Over
[table: key | summary | status | assignee | reason]

### 🚩 Risks & Flags
[list with color coding: 🟥 high / 🟨 medium / 🟩 info]

### 🎤 Demo Schedule (if combined with release demo)
[table: slot | time | feature | demo lead | supporting | tickets]

### 🔄 Retro Format
Liked · Lacked · Learned (not Start/Stop/Continue). 10-min silent brainstorm.
Retro board URL: [varies per sprint; confirm with TPM]
```

---

### 6d. 🔄 Retrospective Format

**The CTDC team uses Liked · Lacked · Learned.** Do not default to Start/Stop/Continue: it is wrong for this team.

| Rule | Value |
|---|---|
| **Format** | Liked · Lacked · Learned |
| **Silent brainstorm duration** | 10 minutes |
| **Full retro block** | 20 minutes (10 silent + 10 group/discuss/vote) |
| **Retro tool** | [retrotool.io](https://retrotool.io) |
| **Board URL** | Varies per sprint: **always confirm with the TPM before referencing in materials** |
| **Action items** | Owner + deadline required or they won't happen |

**Facilitation flow:**
1. Open board link (10 min silent brainstorm: everyone drops cards, no talking)
2. Group similar cards
3. Discuss as a team
4. Dot-vote the top 3 action items
5. Assign owners and deadlines

**Sprint-in-motion caveat:** When a retro happens mid-sprint (next sprint has already started), action items coming out of the retro can't go into next sprint planning because that's already happened. Triage options: insert into the in-flight sprint as additions, or defer to the following sprint. State this explicitly when opening the retro so the team calibrates expectations.

---

## 7. 🎫 Ticket Writing Standards

### 7a. 📖 User Story Template (Drafted v4.2)

The user story template lives in `jira-templates/user-story-template.md`: three sections (👤 User Story · ✅ Acceptance Criteria · 🚫 Out of Scope), canonical CTDC-1691. It mirrors ICDC's `user-story-template.md` and is kept in lockstep.

### 7b. 🏛️ Epic Template (Lean v2.1)

The epic templates live in `jira-templates/epic-templates.md`: one lean template for every epic (card line plus 🎯 Epic Statement · 🧬 Description · 🗺️ Scope · ✅ Definition of Done · 📝 Notes, under 600 words), the standing data epic variant (7b-D), and the universal epic conventions (7b-shared). It mirrors ICDC's `epic-templates.md` and is kept in lockstep. Data submission epics use `data-submission-epic-template.md` (DO-EPIC); monthly Invicti scan epics use `invicti-scan-epic-template.md`.


---

### 7c. 🐞 Bug Template (v1)

The bug template lives in `jira-templates/bug-template.md` (v1, 2026-11-03): 🐞 Bug Summary (with Environment, Severity, and Reported in bullets) · 🔁 Steps to Reproduce · ✅ Expected Behavior · ❌ Actual Behavior · 📋 Logs & Screenshots. Issue type `Bug`, no summary prefix, severity table in the template, Priority left for TPM triage, no fix in the body. It replaced the plain-label Bug Format that used to live here and mirrors ICDC's `bug-template.md`; the two are kept in lockstep.

---

### 📚 Data Management Templates (Component Library)

Data management ticket templates live in the component library at **`jira-templates/`**, not inline in this SKILL.md. The component library is the canonical location; this section is the entry-point pointer.

> **Data Operations.** The data operations templates carry stable **DO codes**: permanent identities that never change when the flow is reordered (see the Template ID crosswalk and ID governance note below). Operational order is carried by the **Step** column. These IDs are referenced throughout this section and in the inventory in `jira-templates/README.md`; each template lives as its own file in `jira-templates/`:
>
> **Study Submission Flow**
>
> | Step | ID | Template | File |
> |---|---|---|---|
> | 1 | **DO-EPIC** | Data Submission Epic | `data-submission-epic-template.md` |
> | 2 | **DO-MODEL** | Data Modeling for Study Submission | `data-modeling-study-submission-template.md` |
> | 3 | **DO-DBGAP** | dbGaP Validation Task | `dbgap-validation-task-template.md` |
> | 4 | **DO-INDEX** | IndexD Registration Task | `indexd-registration-task-template.md` |
> | 5 | **DO-LOAD** | Data Loading Task | `data-loading-task-template.md` |
> | 6 | **DO-ZIP** | Megazip Creation Task | `megazip-creation-task-template.md` |
> | retired | ~~DO-STORY~~ | Data Submission User Story (retired 2026-09-25, replaced by DO-EPIC) | `data-submission-user-story-template.md` |
>
> **Internal Modeling**
>
> | ID | Template | File |
> |---|---|---|
> | **DO-INTMODEL** | Data Model Update Task | `data-model-update-template.md` |
>
> **Template ID crosswalk (legacy 7x -> DO code).** Renumbered from the legacy Section 7 letter scheme to stable Data Operations codes on 2026-07-23. Legacy references resolve as: 7e = DO-STORY, 7f = DO-MODEL, 7g = DO-INDEX, 7h = DO-LOAD, 7i = DO-ZIP, 7j = DO-INTMODEL (internal), 7k = DO-DBGAP. DO-EPIC (Data Submission Epic) was added on 2026-09-25 with no legacy letter; DO-STORY was retired the same day and stays a deprecated code, never reused.
>
> **ID governance.** DO codes are permanent identities: assigned once, never reused, never renumbered when the flow is reordered. Operational order is carried by the Step column and is the only thing edited when the sequence changes. A new template receives a new DO code and is placed by its Step, not inserted into a letter sequence. A retired template keeps its code, marked deprecated, and the code is never recycled. This crosswalk is maintained permanently so historical 7x references stay resolvable.

**Templates available:**

| Template | File | Use When |
|---|---|---|
| **Data Submission Epic** | [`data-submission-epic-template.md`](../jira-templates/data-submission-epic-template.md) | One **epic per study submission** (DO-EPIC, v1 2026-09-25): the Data Concierge's record from request to Production. Carries study identity (Submission Details), lifecycle, acceptance criteria, risks, and chronology; the dbGaP validation, IndexD, loading, and megazip tasks are its children through the Epic Link. Closes when the study is verified in Production. |
| **Data Submission User Story** *(retired 2026-09-25)* | [`data-submission-user-story-template.md`](../archive/data-submission-user-story-template.md) | Retired: replaced by the Data Submission Epic (DO-EPIC). Kept for history; do not create new ones. |
| **Data Loading Task** | [`data-loading-task-template.md`](../jira-templates/data-loading-task-template.md) | Loading a CRDC submission's contents into CTDC's databases. Schema is stable; data is changing. |
| **IndexD Registration Task** | [`indexd-registration-task-template.md`](../jira-templates/indexd-registration-task-template.md) | Registering a submission's Data Hub-generated file GUIDs via the external DCF handoff. Runs in parallel with the paired Data Loading Task (linked with `Relates`, not blocking): file downloads for the study resolve once the GUIDs are registered and spot-checked. |
| **dbGaP Validation Task** | [`dbgap-validation-task-template.md`](../jira-templates/dbgap-validation-task-template.md) | Runs the established `dbgap_validatation_prod` Prefect deployment (`check_consent_group` on) to reconcile a released submission's consent group / ACL values against dbGaP. A consent-group gate that runs after release and **before** IndexD registration (DO-INDEX) and Data Loading (DO-LOAD). Since v2 (2026-09-16) it links to both with `Relates`, never `Blocks`: the gate is a process rule, not a Jira link. |
| **Data Modeling for Study Submission** | [`data-modeling-study-submission-template.md`](../jira-templates/data-modeling-study-submission-template.md) | An incoming **study submission** drives schema additions (new properties, enums, permissible values). Study-driven; records in that study's CDE Request Workbook (owned by the study's Data Concierge). |
| **Data Model Update Task** | [`data-model-update-template.md`](../jira-templates/data-model-update-template.md) | Model changes initiated by the **CTDC project itself** (application roadmap or data team): the full range from a single additive optional property to a breaking multi-repo refactor. Internally/CTDC-driven; records in the internal CTDC CDE Request Workbook (owned by the project, no individual owner). |
| **Megazip Creation Task** | [`megazip-creation-task-template.md`](../jira-templates/megazip-creation-task-template.md) | A study's object files are bundled into one downloadable `.zip` **per `data_file_type`** (v4, 2026-10-27). The Data Concierge splits the release package's `file.tsv` into one file list per type (never listing the shared object-files directory, which holds every study's files); DevOps runs the Prefect megazip job against each list (filename `<program>_<study>_<data_file_type>_<version>.zip`, program omitted when none and version omitted at v1, checked for collisions); the Data Concierge submits the megazip metadata to the CRDC Submission Portal as a **metadata-only** submission, which assigns each megazip's GUID in its own release package, then indexes through the standard DCF Google Drive + CRINTAKE handoff. Each section names its owner, ends with a Handoff Log entry and a reassignment, and records every value in the ticket's Artifacts table. **Loading is a paired DO-LOAD ticket**, `Data Loading: <token> Megazips`. Created after the submission is marked **Complete** (the trigger that moves the object files into the S3 bucket). |

**Submission Portal states → load & megazip sequencing.** The CRDC Submission Portal moves **Released → Complete**. At **Released**, the release package (metadata) is generated: per-file indexing (DO-INDEX) runs downstream, and the study's metadata is loaded **to Dev only** (object files not yet in the bucket) so the team can spot-check the study in the application and iterate with the submitter. Only after Dev testing passes is the submission marked **Complete**, the trigger that moves the physical object files into the AWS S3 bucket. The **megazip (DO-ZIP)** is then created (it needs the files in the bucket) and submitted to the Portal as a metadata-only submission; its own release package is loaded on a paired DO-LOAD ticket (`Data Loading: <token> Megazips`), and a short gap with no megazip download after the study load is acceptable. **QA, Stage, and Prod loads all occur after Complete.** The megazip task links to its paired megazip load and to the study's Index/Load tasks with `Relates`, never `Blocks`.

**Sprint rule (2026-09-17).** Every ticket created from a DO-* template goes into the standing `CTDC Data Related` sprint (board 641, sprint id 8612) at creation, via `POST /rest/agile/1.0/sprint/8612/issue`. Never leave one in the backlog, and do not put one in a numbered development sprint at creation; a TPM pulls one into a sprint when the work is scheduled. Links within a study's task family are always `Relates`.

**Decision tree** (matches `jira-templates/README.md`):

- *Is a new study submission (or a new version of a study) starting?* → **Data Submission Epic** (DO-EPIC); every task below for that submission hangs off it
- *Is new data being loaded into the existing schema?* → **Data Loading Task** (DO-LOAD)
- *Are the files in the submission still pending IndexD GUID registration via the external DCF team?* (paired with a planned Data Loading Task: the two run in parallel) → **IndexD Registration Task** (DO-INDEX)
- *Is the schema changing because an incoming **study submission** needs new properties/enums/permissible values, with that study's CDE Request Workbook as the spec?* → **Data Modeling for Study Submission** (DO-MODEL): study-driven; records in the study's workbook
- *Is the schema changing because the **CTDC project itself** decided to change it (application roadmap or data team), anywhere from a single additive optional property to a breaking multi-repo refactor?* → **Data Model Update Task** (DO-INTMODEL): internally/CTDC-driven; records in the internal CTDC workbook
- *(Either way, the change always records in a CDE Request Workbook: the driver just decides which one. There is no "no workbook" path. As of DO-MODEL v11 the two templates diverge by exactly one section: DO-MODEL carries a study-submission-specific **⭐ Data Concierge** section (6 sections) while DO-INTMODEL has no study Data Concierge and deliberately stays 5-section. Otherwise identical; pick by driver, then follow the matching template's context.)*

**Universal pattern for data submissions** (revised 2026-09-25 with DO-EPIC on CTDC-2110; first verified 2026-05-20 on CTDC-1666 ↔ CTDC-2051 and CTDC-1804 ↔ CTDC-1799):

Every CTDC data submission generates multiple tickets: the **submission epic** for the submission as a whole, a dbGaP validation task, an IndexD task, a loading task, a megazip task, usually a modeling task for schema additions, and possibly supporting tasks (documentation review, mapping work, anonymization options). The **submission epic carries study identity** (program, study name, dbGaP ID, submitter, chronology, document references, study context). The validation, IndexD, loading, and megazip tasks are its children through the Epic Link and relate to each other with `Relates`; the modeling task stays a child of the Submission Data Modeling epic and links to the submission epic with `Relates`. Every task reuses the epic's title token (`<Program Short Name> <Study Short Name> <version>`) and **does not duplicate study identity** in its description. No `Supports` links.

See `jira-templates/README.md` for the full template inventory, `workflows/README.md` for the workflow index, `workflows/data-submission-workflow.md` for the internal end-to-end Data Submission Process SOP (the process order and which artifact/template to create at each step), and `lessons-learned/2026-05-20-data-modeling-templates.md` for the methodology lessons that produced this convention.

---

## 8. 👥 Key Contacts & Roles

### Team Roster

| Name | Role | Username | Account Key | Slack ID |
|---|---|---|---|---|
| Gina Kuffel | Senior TPM | `kuffelgr` | `JIRAUSER57501` | `U025MCK7MD3` |
| Stephanie Singleton | Co-TPM | `singletonss` | `JIRAUSER62602` | `U073X1J8FM2` |
| Yizhen Chen | Tech Lead / Full Stack | `cheny39` | `cheny39` | `UJ59LJYU9` |
| Nahom Tesfatsion | Frontend Engineer | `tesfatsionnh` | `JIRAUSER56020` | `U01TUNBB02K` |
| Adam Davenport | Backend Engineer | `davenportaw` | *(not confirmed)* | `U06GM3BFWLU` |
| Eric Miller | Backend Engineer | `millerer` | `JIRAUSER60101` | `U03SEJFGU7L` |
| Nathan Huang | Frontend Engineer  | `huangn4` | `JIRAUSER65560` | `U07LB6W2RMH` |
| Valentina Epishina | QA Engineer | `epishinavv` | `JIRAUSER58300` | `U02PMPFHBRN` |
| Patrick Breads | Data Engineer | `breadsp2` | `JIRAUSER55423` | *(not confirmed)* |
| Charles Ngu | DevOps Engineer | `nguca` | `JIRAUSER61006` | `U04L21QJGNM` |
| Michael Fleming | DevOps Engineer | `flemingme` | `flemingme` | *(not confirmed)* |

### Cross-Team Contacts

| Name | Role | Team | Slack ID |
|---|---|---|---|
| Alec Mattu | Core DMN / Bento Framework | CRDC-DH | `U045N4QQRT9` |
| Ambar Rana | Dev Lead | ICDC | *(email: ambar.rana@nih.gov)* |

### Stakeholder Roles
- 🏛️ **Stakeholders:** NCI leadership, data submitters, research community
- 🧑‍💼 **Senior Technical PM** owns the Sprint Command Center Claude project; manages both CTDC and ICDC

---

## 9. 🔧 Maintenance Notes

- This file lives at `CBIIT/ctdc-documentation/claude/SKILL.md`
- The companion **Project Instructions** live in the Claude.ai Sprint Command Center project settings: keep both in sync when making changes
- Update JQL recipes when Jira workflow statuses change
- Update domain context when new repos or major architectural changes occur
- Review stakeholder doc standards before each major release cycle
- New SOPs or workflow patterns discovered in Claude conversations should be added here via PR
- When a new epic summary is published, update the **Registered Epics** table in `epic-summaries/README.md`
- When a new architecture leadership `.docx` is published, note it in Section 5f and update the source `.md` header if applicable
- Update the team roster (Section 8) when team membership changes; confirm Slack IDs and Jira account keys when a new member is added
- When the epic template (7b, or the data variant 7b-D) evolves: new sections, emoji changes, content rules, or new gotchas: update the template here. Existing epics follow the sweep rules in 7b, "Migration of v1 epics" (swept 2026-09-24/25)
- When a new active CTDC repo is added to (or an old one removed from) the starter-kit `.gitmodules` file, update Section 17 to keep the canonical-repo list in sync

### 9a. Template Status and Lessons Learned

The template inventory (current version and canonical example for every template) lives in [`jira-templates/README.md`](../jira-templates/README.md); it is the single status tracker. Version history is in each template file and in [`CHANGELOG.md`](../CHANGELOG.md).

Dated lessons learned live in [`lessons-learned/`](../lessons-learned/), one file per session. They are history: entries written before 2026-11-02 name Atlassian MCP tools, and current mechanics are in Section 10 and the templates. Former subsections 9b to 9g moved there:

- **9b** Lessons Learned from 2026-04-30 Normalization Pass: [`lessons-learned/2026-04-30-normalization-pass.md`](../lessons-learned/2026-04-30-normalization-pass.md)
- **9c** Lessons Learned from 2026-05-06 Local Find Epic Creation (CTDC-2042): [`lessons-learned/2026-05-06-local-find-epic-repo-identity.md`](../lessons-learned/2026-05-06-local-find-epic-repo-identity.md)
- **9d** Lessons Learned from 2026-05-06 User Story Template Drafting (CTDC-1691): [`lessons-learned/2026-05-06-user-story-template.md`](../lessons-learned/2026-05-06-user-story-template.md)
- **9e** Lessons Learned from 2026-05-11 (CTDC-1922 Programs Page Rewrite): [`lessons-learned/2026-05-11-programs-page-rewrite.md`](../lessons-learned/2026-05-11-programs-page-rewrite.md)
- **9f** Lessons Learned from 2026-05-20 (Data Modeling Template Iteration): [`lessons-learned/2026-05-20-data-modeling-templates.md`](../lessons-learned/2026-05-20-data-modeling-templates.md) (the full record; the Section 9 summary moved to that file's top)
- **9g** Lessons Learned from 2026-09-14 (CTDC-1802 Export to CGC Epic Close-Out): [`lessons-learned/2026-09-14-export-to-cgc-epic-closeout.md`](../lessons-learned/2026-09-14-export-to-cgc-epic-closeout.md)

---

## 10. 🗃️ Jira Custom Field Reference

> **How calls are made (since 2026-11-02).** Every call below is a Jira REST API v2 request made with `fetch` from a signed-in `tracker.nci.nih.gov` tab in Claude in Chrome. Write requests (`POST`/`PUT`) need the headers `X-Atlassian-Token: no-check` and `Content-Type: application/json`. The Atlassian MCP call shapes these replaced, and the MCP-only quirks, are kept in `archive/jira-atlassian-mcp-legacy.md` in case the connector is reinstated.
>
> **Critical.** The NCI tracker (`tracker.nci.nih.gov`) has non-standard field configurations. Standard Jira field IDs do NOT work reliably. Always use the confirmed field IDs below.
>
> These fields are confirmed on **Task** and **Epic** issue types in both **CTDC** and **ICDC** projects: they are consistent across both.

### ✅ Confirmed Writable Fields (via `PUT /rest/api/2/issue/<KEY>`)

| Field Name | Custom Field ID | Value Format | Notes |
|---|---|---|---|
| **Epic Link** | `customfield_12350` | `"CTDC-XXXX"` (plain string) | Set via `fields` parameter. Confirmed working on Task type. Re-parent existing children by setting this on each child, not on the epic. Verified on CTDC-1691 re-parent to CTDC-2042, 2026-05-06. |
| **Epic Name** | `customfield_12351` | `"Epic display name"` (plain string) | The Epic Name field is separate from Summary on this tracker. Set this in `fields` on epic creation. Verified on CTDC-2042 creation, 2026-05-06. |
| **Developer** | `customfield_23650` | `[{"name": "username"}]` (array of objects) | Multi-value user picker. Set via `fields` parameter. |

### ⚠️ Known Gotcha: Batch Read Inconsistency

**Batch search results sometimes return `null` for populated custom fields.** This was observed with `customfield_23650` (Developer) on CTDC-1718: the batch query returned `null`, but a single-ticket read confirmed the field was populated with `huangn4`.

**Rule:** When a custom field appears empty in a batch `GET /rest/api/2/search` result, **always verify with a single-ticket `GET /rest/api/2/issue/<KEY>` before acting on it as "empty."** Flagging a field as empty in a stakeholder document (or asking the user to investigate) is a real cost: don't pay it on a false negative.

### ⚠️ Description Field: Escape Curly Braces

**Curly braces `{...}` in description text are treated as Jira-wiki macro syntax** and corrupt parser state for the surrounding block when the macro name is unknown. Symptoms include adjacent headers rendering as literal `h3.` text, bullets losing list context, and entire sections disappearing. **Fix:** escape every curly brace in description text as `\{...\}`. See "Write notes" in `jira-templates/epic-templates.md` (7b-shared) for the full diagnostic and workflow. Other fields (priority, summary, custom fields, status, labels) are not routed through the wiki renderer and are unaffected.

### ⚠️ Comment Body Quirks

Comment bodies (added with `POST /rest/api/2/issue/<KEY>/comment`, or with a `comment` in the `update` block of a transition) pass through the same Jira-wiki renderer as descriptions:

- **Plus signs (`+`) get silently stripped**: interpreted as inserted-text markup. Use "and" or "plus" instead, or escape with backslash.
- **Curly braces** must be escaped as `\{...\}` per the description rule above.

Verified on CTDC-1658 closure comment, 2026-05-06.

### 🧯 Closing Tickets via Transitions

The NCI tracker workflow has two relevant gotchas when closing tickets through the API:

**Resolution naming:** Use `Won't Fix`, not `Won't Do`. The newer `Won't Do` resolution does not exist on this older Jira instance. `Duplicate` is also valid for genuine duplicates. Both have been verified on the `Open → Close` transition (id 191).

**Resolution requirement varies by source state:**

| Source Status | Transition ID | Resolution Required? | Notes |
|---|---|---|---|
| `Open` | 191 (`Close`) | Yes: must be one of the allowed values | Confirmed: `Won't Fix`, `Duplicate` both work. `Won't Do` does NOT work. |
| `Testing Hold` | 731 (`Move to Closed`) | No: accepts `null` | Issue closes with no resolution recorded. Follow up with a manual UI edit if reporting hygiene matters. |
| Any (Epic) | 31 (`Closed`) | No: the shared epic workflow (since 2026-10-01) has no resolution screen, and none is wanted | Epics close with status only; the closing comment says delivered or retired. Replaces the old `In Progress` → 231 (`Close`, resolution `Completed`) path verified on CTDC-1802, 2026-09-14. Verified on CTDC-2237 and ICDC-31, 2026-10. |

**Discovery pattern:** there is no API that enumerates allowed resolutions per transition. Discover by trial. When closing, pick the most semantically appropriate resolution first; fall back to `Won't Fix` if it fails. After a successful transition, the resolution field is **not editable** via `PUT /rest/api/2/issue/<KEY>` ("Field 'resolution' cannot be set"): you must set it during the transition itself, or accept the gap.

### ❌ Fields That Do NOT Work via API on This Instance

| Field | Why It Fails |
|---|---|
| `customfield_10014` | Not on edit screen for CTDC Tasks: "cannot be set" error |
| `customfield_10100` | Not on edit screen for CTDC Tasks: "cannot be set" error |
| `customfield_18250` | "Developer Legacy": single user picker, not rendered on Task screens |
| `customfield_10657` | Visible in UI but blocked on REST API edit screen for Tasks |

### 📝 Usage Examples

Run from a signed-in `tracker.nci.nih.gov` tab with the JavaScript tool. Every example uses:

```js
const H = {'Content-Type': 'application/json', 'X-Atlassian-Token': 'no-check'};
```

**Set Epic Link and Developer** (either field can be sent alone):
```js
await fetch('/rest/api/2/issue/CTDC-2010', {method: 'PUT', headers: H, body: JSON.stringify({fields: {
  customfield_12350: 'CTDC-2008',
  customfield_23650: [{name: 'millerer'}]
}})});
```

**Create an Epic with Epic Name and a placeholder description, then push the body:**
```js
const r = await fetch('/rest/api/2/issue', {method: 'POST', headers: H, body: JSON.stringify({fields: {
  project: {key: 'CTDC'},
  issuetype: {name: 'Epic'},
  summary: 'CTDC Local Find (Participant)',
  customfield_12351: 'CTDC Local Find (Participant)',
  description: 'Description being applied in a follow-up update.',
  priority: {name: 'Major'},
  labels: ['Task-1.3.7.3']
}})});
const {key} = await r.json();
// Then immediately:
await fetch('/rest/api/2/issue/' + key, {method: 'PUT', headers: H, body: JSON.stringify({fields: {
  description: '<full Jira wiki body>'
}})});
```

**Close a ticket with resolution and a comment:**
```js
await fetch('/rest/api/2/issue/CTDC-826/transitions', {method: 'POST', headers: H, body: JSON.stringify({
  transition: {id: '191'},
  fields: {resolution: {name: "Won't Fix"}},
  update: {comment: [{add: {body: 'Closed as stale per CTDC Local Find epic restart 2026-05-06...'}}]}
})});
```

A successful `PUT` or transition returns HTTP 204 with no body; read the ticket back with `GET /rest/api/2/issue/<KEY>` to verify.

### 🔍 How to Discover New Fields

When a field is set manually in the Jira UI and the API equivalent is unknown:
1. Pull the ticket with `GET /rest/api/2/issue/<KEY>?fields=*all` before and after the manual edit
2. Diff the `customfield_XXXXX` values: the one that changed from `null` to a value is the writable field
3. Note the value format (string vs. object vs. array) and replicate it exactly

### 🔗 Issue Link Type Names

When linking issues with `POST /rest/api/2/issueLink`, this tracker uses the following confirmed link type names. Some commonly-tried names do NOT exist here.

| Link Type | Status | Notes |
|---|---|---|
| `Blocks` | ✅ Works | Use this to express "ticket A blocks ticket B": send A as `inwardIssue` and B as `outwardIssue`: `{"type": {"name": "Blocks"}, "inwardIssue": {"key": "A"}, "outwardIssue": {"key": "B"}}` |
| `is blocked by` | ❌ Fails | "No issue link type with name 'is blocked by' found": use `Blocks` with the issue order reversed instead |

**Rule of thumb:** When a link operation needs to express a blocking relationship, always use `Blocks` and reason about which issue is the inward (the blocker) vs the outward (the blocked). Don't try to use the inverse phrasing: it fails on this instance.

---

## 11. 🎨 Sprint Review & Release Demo Deck Standards

Combined Sprint Review + Release Demo + Retro decks follow this standard. Built with the `pptxgenjs` npm package and delivered as `.pptx`.

### 11a. Build Tool & Setup

- **Package:** `pptxgenjs` (global npm install: `npm install -g pptxgenjs`)
- **Layout:** `LAYOUT_WIDE` (13.333" × 7.5")
- **QA workflow:** Build → convert to PDF via `soffice` → rasterize with `pdftoppm` → inspect each slide image → fix defects → re-render once. Stop after one fix cycle unless a new user-visible defect appears.

### 11b. Palette & Typography

| Element | Value |
|---|---|
| **Primary (NIH Blue)** | `#20558A` |
| **Primary dark (NIH Blue Dark)** | `#143458`: dark slide backgrounds |
| **Accent light** | `#EAF1F8`: alternating rows, soft card backgrounds |
| **Accent red (NIH Red)** | `#BE0000`: sparingly, for risk callouts and the single repeat motif |
| **Supporting green** | `#16A34A`: "Done" / delivered / positive |
| **Supporting amber** | `#D97706`: carry-over / warning |
| **Text ink** | `#1F2937` |
| **Muted text** | `#64748B` |
| **Subtle dividers** | `#E2E8F0` |
| **Header font** | Georgia (bold) |
| **Body font** | Calibri |

### 11c. Standard Slide Order: Sprint Review + Retro (default, 60 minutes)

**Shared generator (aligned 2026-10-09):** ICDC and CTDC build this deck from the same generator, `tools/sprint-review-deck/build-deck.js`, plus a per-sprint `config.sprintNN.json` and `tickets.sprintNN.json` (see that folder's README). Each repo keeps its own identical copy: when one changes, copy it to the other in the same session. Do not hand-build slides.

**Velocity is Fibonacci story points.** Every chart except the slide 3 status wheel is in story points (`customfield_10042`); ticket counts go in the labels or parentheses. Pointed coverage (`pointed: X of Y tickets`) goes in the slide 3 speaker notes, not on the slide. `excludeTypes` in the config drops issue types that are not sprint work (`["Epic"]`, since data submission epics are long-running).

1. **Cover** (dark bg, red left edge stripe): eyebrow `CANCER RESEARCH DATA COMMONS · CTDC`, "Sprint N", "Sprint Review & Retrospective", short red rule, three label/value rows (Sprint dates · Meeting · Reviewing: Sprint N (closed) · Sprint N+1 is now active), prepared-by card bottom-right
2. **Today's Agenda**: six alternating rows (Georgia number, title, muted detail, minutes right-aligned), "Total: NN minutes". Meeting length is set per project in the config (CTDC: 60 minutes; with a demo slot 5 · 8 · 5 · 12 · 10 · 20, without 5 · 10 · 8 · 10 · 7 · 20)
3. **Sprint N by the Numbers**: big "P of Q pts" story-points card (ticket count underneath) + four stat cards, built by the generator, in this order: **Tickets in the sprint** (`C closed + K carried over`), **Closed** (`P of Q story points`), **Carry-over tickets** (amber, `All K moved into Sprint N+1`), and **Scope creep (story points)** as its own red card whenever points were added after the start (`+A`, `X tickets added mid-sprint; Y removed (R pts): S at start → Q`; A is the same number as the Velocity slide's scope creep card). Under them, **"How the M tickets break down"** is a table with columns **Status · Tickets · Story points**, one row per wheel status plus a Total row, and each row filled in **exactly** its wheel color (no tints, no lighter shades). Right: doughnut "wheel" of **ticket status** (ticket counts, one slice per Jira status: Closed / Ready for Review / Ready for QA / In Progress / On Hold / Open, empty statuses dropped). The wheel is tickets, not points, because unpointed tickets make a points wheel misleading (changed 2026-10-23, ICDC Sprint 52). The slide shows the sprint's own totals only: no "closed inside the sprint window" or before/inside/after splits, no "closed since" counts and no pointed-coverage line (decided 2026-11-20, CTDC Sprint 35)
4. **Velocity Trend** (REQUIRED for ICDC and CTDC, decided 2026-11-17): clustered columns of story points **committed at sprint start** (pale blue) vs **completed** (green) for the last 7 sprints, from Jira's Velocity Chart (`/rest/greenhopper/1.0/rapid/charts/velocity?rapidViewId=<board>` → `velocity.sprints`), + four computed cards (this sprint completed of committed, 3-sprint average, N-sprint average vs committed, and an amber **Scope creep after sprint start** card) + a three-row "What the trend tells us" panel (`velocity.points`). **Scope creep is always called out by name**: points from tickets added after the sprint started plus re-estimates on tickets already in it, pulled from Jira's Sprint Report (`/rest/greenhopper/1.0/rapid/charts/sprintreport?rapidViewId=<board>&sprintId=<id>`: `issueKeysAddedDuringSprint`, and `estimateStatistic` vs `currentEstimateStatistic`) into `velocity.scopeCreep`. Tickets the Sprint Report lists as removed after the start (`puntedIssues` that were in the start commitment) go in `velocity.scopeCreep.removed` and are subtracted, so start + added − removed reconciles to the slide 3 at-close total; the build warns when it does not. Sub-tasks are not on the Sprint Report: count a pointed sub-task added mid-sprint in `added`. The build fails if `velocity` is missing
5. **Goal Scorecard**: if the Jira sprint has a goal, the banner quotes it verbatim (`sprint.goal` in the config); otherwise the banner names the workstreams and the subtitle says "Scored against the N workstreams the sprint carried". "X OF Y DELIVERED" pill, then up to five rows, each led by one status badge (a single pill holding mark and word, never a glyph stacked over a label: they collide on five-row slides): ✓ DELIVERED (green), ▲ PARTIAL (amber) or ✗ NOT STARTED (red), with title, detail and ticket refs; red rule and one-line bottom summary
6. **Breakdown by Work Type**: horizontal stacked bar of **story points** Closed vs Carried over by issue type, labels `Type (closed of total tickets)`, axis titles on both axes ("Story points" along the bottom, "Issue type (tickets closed of total)" on the side) and the value axis along the bottom, + "What the shape tells us" panel. The panel's card stripes are always neutral NIH Blue
7. **Who Did the Work** (awards wall): one card per person, 3 across, each with an emoji badge, a makeshift award title, the name, a "N tickets · P pts" stat computed from the Developer field (`customfield_23650`) and a one-line reason. Awards come from `team.awards` in the config (`dev` = Jira username; an entry with no `dev`, such as the QA Gatekeeper, gives its own `name` and `stat`); any Developer without an entry still gets a generic "Shipped It" card. Never credit by Assignee. Awards are celebratory and specific to the sprint's real work (changed 2026-10-23, ICDC Sprint 52)
8. **Carry-Over into Sprint N+1**: horizontal bar of **unfinished story points by status**, each bar in its status color, labels `Status (tickets)` + big amber "points carried" card that also says how many of the unfinished tickets are in Sprint N+1 (verified against `sprint = <nextId>`) + four fact cards, the first always "Sprint N+1 is NN% inherited". Carry-over is work already in motion, not future work
9. **Team Announcements** (eyebrow `Announcements`, subtitle `What everyone should know going into the rest of Sprint N+1`): three to five rows framed as announcements, not decisions or risks (decided 2026-11-20). Each row has a short blue topic tag (`label`, e.g. `CMB V6`, `THERAPY UI`, `MEVAL`), a Georgia title, a muted detail and a bold blue "What's next:" naming the owner or next step. No HIGH/MEDIUM severity colors. When a feature ships as a first iteration ahead of its final design (e.g. CTDC Best Response with CMB v6), say so here: what ships now, what the final state is, and that the final state replaces it. Never list a mid-sprint scope cut
10. **Data Loading on the Horizon** (include whenever new study data is coming; `cfg.horizon`): a table of **new study data whose release packages are coming to us for loading**: Stage (`NEXT UP` / `FURTHER OUT`) · Study · What's coming · Where it stands · Epic, taken from the open Data Submission epics. Only new data we must load: leave out corrected or metadata-only resubmissions that only need uploading in the Submission Portal to get back in sync, megazips of studies already loaded, and on-hold studies
11. **Demo / Presenter Intro** (one per slot, `cfg.demos`, see the Presenter Intro section): **always the last slides before the retro**, after Data Loading on the Horizon (decided 2026-11-20)
12. **Retrospective** (dark bg): "Liked · Lacked · Learned", five numbered steps, "10 min" on step 1, "20 minute block", ⚠ "A note on timing" card for the sprint already in flight
13. **Open the Board and Start Dropping Cards**: clickable retrotool URL (confirm the board with the TPM), three LIKED/LACKED/LEARNED cards with sprint-specific prompts, ground-rules bar

Optional, only when applicable: **Release [version] Overview** (dark section break, 4 stat cards) and **Demo Schedule** table, placed just before the Presenter Intro slides so demos stay last before the retro. A demo slot is either something confirmed deployed to QA/Stage or a walkthrough of approved designs (the presenter shares their own screen); no release overview unless a tagged release shipped in the sprint.

**Every number describes the sprint as of close** (decided 2026-11-20, CTDC Sprint 35). Status comes from Jira changelogs at the sprint close; never mention tickets that closed after the sprint ended, anywhere in the deck (cards, goal details, carry-over facts, awards stats, announcements, retro prompts). Goal details say "in progress at close", not "finished afterward".

**Agenda follows the slide order**: numbers, goal scorecard, work type and awards, carry-over / announcements / data loading, design walkthrough or demo, retro.

Every slide except cover and section breaks carries a red eyebrow label above the title, a Georgia 32pt title, an italic muted subtitle, and a thin footer rule with `CTDC · Sprint N Review & Retrospective · Month D, YYYY` and the page number.

### 11c-2. Release Demo variant (only when a release shipped in the sprint)

When the review doubles as a release demo, insert these just before the retro break, after Data Loading on the Horizon (demos are always last before the retro):
- **Release [version] Overview** (dark bg, section break): 4 stat cards
- **Demo Schedule**: table of slot | time | feature | presenter(s) | tickets
- **Presenter Intro Slides**: one per demo slot (see 11e)

### 11d. Design Rules (what NOT to do)

- **Never put red accent bars under slide titles.** Accent lines under titles read as AI-generated slop. Use whitespace or a dark background instead. A red motif line elsewhere on the slide (between content blocks, not attached to a heading) is OK.
- **Never let big stat numbers overflow their text box.** `fontSize: 72` in an `h: 1.2` box with `valign: "middle"` will clip the top of the glyph. Use `fontSize: 64` in `h: 1.3` with valign middle, or size the box generously.
- **One color per status, everywhere.** The generator's `STATUS` map is the only source of status colors (slide 3 wheel, slide 7 bars): Closed green `#22C55E` · Ready for Review yellow `#FACC15` · In Progress blue `#60A5FA` · On Hold purple `#A78BFA` · Open gray `#CBD5E1` · Ready for QA teal `#2DD4BF` (chosen by Gina, 2026-10-23). Fills are mid-tone so the dark ink data labels read on every slice. Amber is never a status color. Slide 3 follows the wheel: the delivered-points number and every card about closed work are Closed green, and the breakdown table fills each row in exactly its wheel color: the table and the wheel must match, with no tints. Slide 5's Closed bars and slide 6's developer cards use the same green. Only the carry-over card stays amber; the scope creep card is red. Do not color status bars one flat color (ICDC Sprint 52, slide 7).
- **Green and amber mean one thing.** On any slide with a Closed vs Carried over chart, green means Closed and amber means Carried over, nothing else. Takeaway cards beside a chart use a neutral NIH Blue stripe, never a severity color, or the audience reads an amber card as "all of these carried over" (ICDC Sprint 51, slide 5).
- **Georgia titles need slack.** LibreOffice QA renders Georgia with a wider substitute, so a title that wraps in QA usually wraps in PowerPoint too. Keep goal, fact-card and risk titles short enough for one line; shorten the text rather than the font.
- **Never use em dashes** anywhere on a slide (or in Slack, or in docs). Use colons, middle dots (`·`) or a comma. En dashes in date ranges are fine.
- **No Jira hygiene on slides.** Missing sprint goal, missing epic links, resolution-date quirks and similar record-keeping observations do not go on the deck, in the Slack post or in retro prompts.
- **Multi-presenter slots** get a single slide with two presenter cards stacked vertically on the left, "What you'll see" bullets on the right. Allocate 8 min instead of 5–6 for two-presenter demos.

### 11e. Presenter Intro Slide Structure

Each demo slot gets one intro slide with this layout:

- **Top-left:** `SLOT N` in red eyebrow caps
- **Top-right:** duration (e.g., `8 MINUTES`) in muted caps
- **Title:** feature name in large Georgia bold
- **Subtitle:** plain-English "why this matters" in italic NIH Blue
- **Left column (1 or 2 cards):** Role eyebrow + Name in Georgia + focus sentence in muted Calibri
- **Right column:** "What you'll see" bullets (use square bullets, `bullet: { code: "25A0" }`)
- **Bottom-right:** Ticket references in muted + bold NIH Blue

---

## 12. 🎤 Demo Day Artifacts Workflow

A combined Sprint Review + Release Demo + Retro meeting produces a specific set of artifacts. Build them in this order and deliver on this schedule.

### 12a. The Five Artifacts

| # | Artifact | Format | Destination | Timing |
|---|---|---|---|---|
| 1 | **Slack announcement** | Slack message in `#ctdc-discussions` | Channel `CQ4ABNA4T` | 24–48 hours before meeting |
| 2 | **Sprint Review deck** | `.pptx` | Used live in meeting | Ready 24h before meeting |
| 3 | **Per-presenter prep sheets** | `.md` per presenter | DM to each presenter | 24h before meeting |
| 4 | **Retro board** | retrotool.io board | URL in deck + Slack announcement | Created by TPM before meeting |
| 5 | **Goal scorecard framing** | Built into deck slide 4 | n/a | Built with deck |

### 12b. Per-Presenter Prep Sheets

**One sheet per person**, not per slot. If a presenter owns two slots, both go in their one sheet.

Each prep sheet contains:
- Meeting date/time + slot(s) + total airtime
- Pre-meeting checklist (what to open, what to test, what to pre-load)
- Context on what they're showing and why
- Talking points with suggested wording (not a script: they can borrow or discard)
- Step-by-step live demo walkthrough
- Likely questions with prepared answers
- "If something goes wrong" fallbacks
- Ticket reference list

**Distribution:** DM each prep sheet privately 24 hours before the meeting (not the channel; they contain presenter-specific prompts). Thursday afternoon is the sweet spot for a Friday meeting; earlier and presenters forget.

### 12c. Goal Scorecard Framing

Always pull the sprint goal from Jira (`GET /rest/agile/1.0/board/641/sprint`, then check the `goal` field on the sprint object). Score each goal against the real outcome in the sprint:

| Marker | Meaning |
|---|---|
| ✓ **DELIVERED** | Goal fully met |
| ▲ **PARTIAL** | Progress made but not complete |
| ✗ **NOT STARTED** | Goal not addressed |

Headline format: *"X of Y goals delivered."* This reframes a sprint more favorably for leadership than raw ticket completion % alone. When the raw completion rate is low (e.g., 28%) but major goals were delivered (e.g., release shipped, major data load completed), the scorecard tells a more accurate story.

---

## 13. 📦 Release Tagging Hygiene Checklist

Before declaring a release "ready to announce," verify these Jira/GitHub hygiene items. Gaps found during Sprint 25 / Release 1.3.0.3 review are what motivated this checklist.

### 13a. Pre-Release Checklist

- [ ] **Every shipped ticket carries the release's Fix Version, and only that release's.** Tickets in the release branch but missing it get surfaced in JQL gap queries (see 13b below); a slipped ticket is moved to the next release's Fix Version, not left on both.
- [ ] **Every shipped ticket has the Developer field populated** (`customfield_23650`). Empty Developer fields on shipped work are a signal something slipped past the workflow gate.
- [ ] **Every changed component traces to tickets.** For each microservice whose version changed in `versions.yaml` since the last Production package, at least one ticket in the release's Fix Version has a pull request in that repository. If File Service moved to a new version but no ticket's pull request is in the File Service repository, surface the gap: either the bump was infrastructure-only (document it as such) or tagging is slipping.
- [ ] **Cross-reference the GitHub release notes against the Fix Version query** and the Build Details against `versions.yaml` at the deployed package's tag.
- [ ] **Verify all release tickets resolve to confirmed developers via the Developer field (not just the Assignee).** The Assignee on a shipped ticket is often the QA who closed it, not the dev who built it. Use the Developer field for demo attribution.

### 13b. Gap-Finder JQL Queries

**Tickets in the release-associated epic that are closed but have no Fix Version:**
```
project = CTDC AND "Epic Link" = CTDC-XXXX AND status = Closed AND fixVersion is EMPTY
```

**Tickets with the release Fix Version but no Developer field set:**
```
project = CTDC AND fixVersion = "CTDC <YYYY> Q<N> Software Release" AND "Developer" is EMPTY
```

**Tickets tied to the user story of a shipped feature but not tagged with the release Fix Version (catches the CTDC-1670 class of miss):**
```
project = CTDC AND "Epic Link" = CTDC-1650 AND status = Closed AND fixVersion is EMPTY
```

### 13c. When Tagging is Inconsistent

If gaps are found during pre-release review, you have two options:
1. **Back-fill tags retroactively** before announcing the release. Right for small gaps.
2. **Acknowledge the gap in the release retro** and fix the process going forward. Right when gaps reveal systemic tagging failures across multiple components.

Either way, surface the gap to the team: don't paper over it. Data gaps in release tagging erode the ability to generate release notes automatically.

---

## 14. 💬 Slack Communication Reference

### 14a. Channels

| Channel | Purpose | ID |
|---|---|---|
| `#ctdc-discussions` | Team-wide announcements, sprint/release posts | `CQ4ABNA4T` |
| `#ctdc-dev` | Engineering-focused discussion | `C03CM2T302J` |
| `#ctdc-software-releases` | Standing release channel: every software release and hot fix, builds, QA sign-off, Stage and Prod deployments (renamed from `#cmb-v6-software-release`) | `C0CM323N8EL` |
| `#ctdc-security` | Invicti and Twistlock scan intake, triage, and dispositions | `C0ATZPERNJU` |

### 14b. Slack Message Formatting: Known Failures

Real failures encountered when building release announcements. Avoid these patterns.

- **`---` horizontal rules trigger `invalid_blocks` errors.** Slack's block validator rejects them. Use blank lines or a `:large_blue_diamond:` / `:white_medium_square:` as a visual break between sections instead.
- **Arrow characters (`→`) combined with user mentions can fail validation.** Use plain text labels ("Presenters:", "Tickets:") instead of decorative arrows in the same line as `<@U123>` mentions.
- **User mentions render as `<@U123456>`.** If you see `<mailto:@U123...>` in a message (often in pasted content from Slack exports), that's a malformed mention: strip and re-format.
- **For `@channel` notifications, use `<!channel>` in the API payload.** Slack UI renders it as `@channel` and pings the channel on send.
- **Bot-sent messages show bot attribution** (e.g., "sent by Claude"). To post as yourself, copy the message text and paste it in the Slack UI directly. The draft tool solves this for new messages: drafts created via MCP send as the user when they hit "Send."

### 14c. Draft Tool Behavior

- Drafts created via `slack_send_message_draft` attach to a specific channel. They appear **only when you navigate to that channel**, not in the global "Drafts & Sent" sidebar view. If a user says they don't see the draft, the most likely cause is they're looking at the global Drafts view instead of the target channel.
- **Only one attached draft per channel at a time.** Creating a new draft may replace an existing draft.
- When the user has already reviewed the message in chat, `slack_send_message` is appropriate. If they haven't, use `slack_send_message_draft` so they can review in the Slack UI.

### 14d. Standard Slack Announcement Template

Use this structure for Sprint Review + Release Demo announcements in `#ctdc-discussions`:

```
<!channel>  (optional: use only if you need to notify the full channel)
:rocket: *Sprint [N] Review + Release [version] Demo Day!* :rocket:

[Hook sentence: what's happening and why it matters]

:calendar: *When:* [Day] at [Time] [Timezone]

*What's on the docket:*
• Sprint [N] review: what we shipped, what's carrying over ([goal scorecard tease])
• Live demos from the devs on every feature and bug fix
• Retrospective: Liked / Lacked / Learned on our retro board
• Action items

Full release notes: <[github release URL]|[release tag]>

:microphone: *Demo Schedule; who's on deck:*

*Slot N ([N] min)*: [Feature name]
Presenter(s): <@[slack_id]>
Tickets: [CTDC-XXXX, CTDC-YYYY]

[repeat for each slot]

<@[QA Slack ID]> will be in the room to back up QA acceptance: thank you for shepherding *[N] tickets* through QA this sprint! :test_tube: :trophy:

:clipboard: *Retro board; bookmark before Friday:*
<[retrotool URL]|[retrotool URL]>
Format: *10 min silent brainstorm* → group similar cards → discuss → dot-vote top 3 actions

*Demo presenters: quick prep ask (24h before):*
• [Prep item 1]
• [Prep item 2]

*Shout-outs from the release:* :gift:
• [Cross-team wins, on-time delivery, notable collaboration]

See you [day] at [time]! :raised_hands: Drop questions, heckles, or demo tips in the thread.
```

---

## 15. 🛠️ CTDC Backend Repo Reference

> **Critical for backend tickets.** When writing backend stories or investigating backend behavior, use this section to ground file paths in reality. Do not guess.

### 15a. Repo Identity

| Property | Value |
|---|---|
| **Repo URL** | `https://github.com/CBIIT/crdc-ctdc-backend` |
| **Default branch** | `master` (NOT `main`: different from the frontend) |
| **Build system** | Maven (`pom.xml`, `mvnw`) |
| **Language / framework** | Java 11+ / Spring Boot |
| **Containerization** | Dockerfile at repo root |
| **Canonical?** | Yes: pinned as a submodule in `CBIIT/crdc-ctdc-starter-kit`. See Section 17. |

### 15b. Architecture: Submodule Pattern

The backend is split between **shared core code** (a git submodule) and **CTDC-specific code**:

| Java Package | Source | Purpose |
|---|---|---|
| `gov.nih.nci.bento` | Git submodule → `CBIIT/bento-backend-core` | Shared Bento Framework backend code (do not edit here) |
| `gov.nih.nci.bento_ri` | Local: in this repo | CTDC-specific extensions, resolvers, and overrides |

**When a ticket says "edit the DataFetcher,"** the engineer should be looking at `bento_ri`, not `bento`. Changes to `bento` flow upstream through the submodule: that's a separate, broader change.

### 15c. Key File Locations (verified)

| What | Path |
|---|---|
| **GraphQL schemas** | `src/main/resources/graphql/` |
| ↳ Main CTDC private (authenticated) schema | `src/main/resources/graphql/crdc-ctdc-private-es.graphql` |
| ↳ CTDC public schema | `src/main/resources/graphql/crdc-ctdc-public-es.graphql` |
| ↳ CTDC full ES schema | `src/main/resources/graphql/crdc-ctdc-es-full.graphql` |
| ↳ Bento-extended shared schemas | `src/main/resources/graphql/bento-extended*.graphql` |
| **OpenSearch index mappings** | `src/main/resources/yaml/` |
| ↳ CTDC-specific index definitions | `src/main/resources/yaml/es_indices_ctdc.yml` |
| ↳ Bento shared index definitions | `src/main/resources/yaml/es_indices_bento.yml` |
| ↳ Facet search config | `src/main/resources/yaml/facet_search_es.yml` |
| ↳ Global search config | `src/main/resources/yaml/global_search_es.yml` |
| ↳ Single search config | `src/main/resources/yaml/single_search_es.yml` |
| ↳ Query specifications | `src/main/resources/yaml/queries-specification.yml` |
| **Java DataFetchers (CTDC-specific)** | `src/main/java/gov/nih/nci/bento_ri/model/` |
| ↳ Authenticated/private resolver: main one to edit for dashboard work | `PrivateESDataFetcher.java` |
| ↳ Public resolver | `PublicESDataFetcher.java` |
| **Spring Boot config** | `src/main/resources/application.properties` |

### 15d. Stack: Real vs README

The repo `README.md` describes the system using **Neo4j + GraphQL plugin** terminology. **That is outdated.** The active CTDC stack is:

| Component | Reality | README Says |
|---|---|---|
| Graph database | **Memgraph** (migrated from Neo4j) | Neo4j |
| Search/aggregation | **OpenSearch** | (not mentioned) |
| GraphQL plugin | Custom Java DataFetchers | "Neo4j GraphQL plugin" |

Treat the README as historical context only. When writing tickets that reference the data path, reference Memgraph and OpenSearch, not Neo4j and the GraphQL plugin. The OpenSearch index YAMLs in `src/main/resources/yaml/` are the authoritative source for what fields are indexed and queryable.

### 15e. Comparison with ICDC Backend

When mirroring an ICDC feature into CTDC, the equivalent files are:

| CTDC | ICDC Reference |
|---|---|
| `CBIIT/crdc-ctdc-backend` | `CBIIT/bento-icdc-backend` |
| `src/main/resources/graphql/crdc-ctdc-private-es.graphql` | `src/main/resources/graphql/icdc.graphql` |
| `src/main/resources/yaml/es_indices_ctdc.yml` | `src/main/resources/yaml/es_indices_icdc.yml` |
| `gov.nih.nci.bento_ri.model.PrivateESDataFetcher` | (same package path in ICDC repo) |

This mapping is helpful when writing tickets that say "implement the ICDC pattern in CTDC": point the engineer at both files in their respective repos for direct diffing.

### 15f. Search Tip: Don't Use Default GitHub Search Alone

GitHub's code search across `org:CBIIT` does not always surface this repo for terms like `searchParticipants` or `numberOfFiles` (verified 2026-04-27: zero hits). When investigating CTDC backend behavior, **scope your search to this repo explicitly**:

```
repo:CBIIT/crdc-ctdc-backend <term>
```

Or use the GitHub UI directly on the repo. Org-scoped searches can quietly miss this repo because of indexing quirks with the submodule structure.

---

## 16. 🧬 CTDC Data Model Reference

> **Critical for backend tickets that touch the graph.** Backend tickets often hinge on whether a relationship exists between two node types. Verify against this section before writing dependency blocks like "data model PR required": that prerequisite is sometimes already satisfied.

### 16a. Repo Identity

| Property | Value |
|---|---|
| **Repo URL** | `https://github.com/CBIIT/ctdc-model` |
| **Default branch** | `prod` (NOT `main` or `master`: different from both frontend and backend) |
| **Current version** | `v1.22.2` (verified 2026-04-27: check `Version:` line at top of model file for latest) |
| **Canonical?** | Yes: pinned as a submodule in `CBIIT/crdc-ctdc-starter-kit`. See Section 17. |

### 16b. Key File Locations

| What | Path |
|---|---|
| **Node + relationship definitions** | `model-desc/ctdc_model_file.yaml` |
| **Property definitions (CDE references, value sets, types)** | `model-desc/ctdc_model_properties_file.yaml` |
| **Visual model diagram (SVG)** | `model-desc/ctdc-model.svg` |
| **Loader configurations** | `model-desc/load/` |

When a ticket needs to know whether a relationship exists, the answer lives in `ctdc_model_file.yaml` under the `Relationships:` block. Read that file directly: never guess.

### 16c. The `associated_with` Relationship Pattern

**This is the single most important graph-modeling fact about CTDC.** CTDC consolidates many file relationships under a single relationship name (`associated_with`), distinguished only by source/destination node type. ICDC takes the opposite approach: every relationship has its own name (`of_case`, `of_study`, `of_sample`, `from_diagnosis`, etc.).

**CTDC's `associated_with` relationship has these `Src`/`Dst` pairs** (verified in v1.22.2):

| Source | Destination | Meaning |
|---|---|---|
| `file` | `specimen` | File attached to a specimen |
| `file` | `diagnosis` | File attached to a diagnosis |
| `file` | `participant` | File attached to a participant |
| `file` | `study` | **File attached directly to a study** (study-level files) |
| `associated_link` | `study` | External link about a study |
| `image_collection` | `study` | Image collection about a study |
| `file` | `assay` | File attached to an assay |
| `assay` | `specimen` | Assay run on a specimen |

**Implication for Cypher queries:** scope by destination label, not by relationship name. Example for "files attached directly to a study":

```cypher
MATCH (f:file)-[:associated_with]->(s:study)
RETURN f
```

**The same query in ICDC** would use a different relationship name (`of_study`):

```cypher
MATCH (f:file)-[:of_study]->(s:study)
RETURN f
```

When mirroring an ICDC backend pattern in CTDC, **always translate the relationship name**: do not copy ICDC's `of_*` patterns verbatim.

### 16d. Verification Workflow for "Does this relationship exist?"

When a backend ticket needs to know whether a given relationship exists between two node types:

1. Open `ctdc_model_file.yaml` on the `prod` branch
2. Find the `Relationships:` block (toward the bottom of the file)
3. Search for the `Src:` / `Dst:` pair you care about
4. If it exists, **no model PR is needed**: proceed with the backend Task
5. If it doesn't exist, the relationship must be added first via a model PR (coordinate with Patrick / data engineering)

**Example from the CTDC-2034 work:** The frontend Study Files tab needs the backend to return files attached directly to a study. Question: does `file → study` exist as a direct relationship? Searched `ctdc_model_file.yaml`, found `Src: file, Dst: study` under `associated_with`. Answer: yes. No model PR needed. Removed the upstream-data-model dependency from the Task.

### 16e. Comparison with ICDC Data Model

| Property | CTDC | ICDC |
|---|---|---|
| **Repo** | `CBIIT/ctdc-model` | `CBIIT/icdc-model` |
| **Default branch** | `prod` | (verify before assuming) |
| **File relationship convention** | Single `associated_with` relationship, distinguished by `Src`/`Dst` node types | Per-destination naming (`of_case`, `of_study`, `of_sample`, `from_diagnosis`, etc.) |
| **Cypher idiom for study files** | `MATCH (f:file)-[:associated_with]->(s:study)` | `MATCH (f:file)-[:of_study]->(s:study)` (or anonymous `-->`) |

**The takeaway:** never copy ICDC Cypher into CTDC verbatim. The semantic intent is portable; the relationship labels are not.

### 16f. Other Useful Knowledge for Backend Work

- **`participant`** is CTDC's equivalent of ICDC's **`case`**. When ICDC documentation refers to "case files" or "case-attached files," the CTDC translation is "participant-attached files" (going through `file -[:associated_with]-> participant`).
- **`specimen`** is CTDC's equivalent of ICDC's **`sample`**.
- **CTDC file UUID field** is `data_file_uuid`. **ICDC file UUID field** is `file_uuid`. These are not interchangeable: adjust query results and frontend keys accordingly.
- **CTDC study identifier field** is `study_accession`. **ICDC study identifier field** is `clinical_study_designation`. Translate when porting queries.

### 16g. Assay Modeling Rules

Decided 2026-12-03 during the assay node cleanup (Internal Data Modeling epic). Apply them to every assay-related model change, whoever the submitter is: submitters conform to the CTDC model, not the other way around.

* *`assay` node*: every assay record lives on the `assay` node. `assay_category` and `assay_type` **always** live on the `assay` node, never on a subtype node.
* *Assay categories*: `assay_category` (caDSR CDE 17137242) holds the CTDC-wide list of assay categories. The list itself lives in the internal CTDC CDE Request Workbook (PVs Needed), not in this file.
* *Assay types*: platforms and techniques (for example nCounter, CyTOF, Visium) are `assay_type` values (caDSR CDE 7789196). They are never assay categories and never nodes.
* *Subtype nodes*: an assay category gets its own subtype node **if and only if** it has assay-specific properties and metadata to capture, driven by requests from data submitters. A category with no submitter-driven properties gets no node: the `assay` record alone describes the run.
* *CDE and PV requests to SI*: do not prescribe NCIt codes. Concept mapping is the Semantics Infrastructure team's job.

Subtype nodes in place (model 4.8.0):

| Assay category | Subtype node | Properties driven by |
|---|---|---|
| Next Generation Sequencing | `next_generation_sequencing_assay` | CIMAC-CIDC, aligned to the General Commons model |
| Immunoassay | `immune_assay` | CIMAC-CIDC |
| Tissue Imaging | `cell_based_assay`, being renamed to `tissue_imaging_assay` | CIMAC-CIDC |

Every other category has no subtype node until a submitter brings assay-specific properties for it.

---

## 17. 🗂️ CTDC Repo Identity & Canonical Disambiguation

> **Critical when an epic or ticket touches CTDC code.** CTDC has historical/abandoned repos that share name fragments with the active canonical repos. Reading code from the wrong repo silently produces wrong technical claims in tickets, epics, and stakeholder documents. Always verify the canonical repo first.

### 17a. The Canonical Entry Point

The single source of truth for which repos are part of the active CTDC system is the **`.gitmodules`** file in `CBIIT/crdc-ctdc-starter-kit`. The starter-kit is a meta-repo that pins each CTDC component as a git submodule. If a repo is listed in that file, it is canonical. If it is not, it is either historical, deprecated, or unrelated to active CTDC delivery.

**Starter-kit URL:** `https://github.com/CBIIT/crdc-ctdc-starter-kit`
**`.gitmodules` URL:** `https://github.com/CBIIT/crdc-ctdc-starter-kit/blob/main/.gitmodules`

### 17b. Active Canonical Repos (from starter-kit `.gitmodules`)

| Component | Canonical Repo | Default Branch | Purpose |
|---|---|---|---|
| **Frontend** | `CBIIT/crdc-ctdc-ui` | `main` | React web application: see all earlier sections referencing frontend code |
| **Backend** | `CBIIT/crdc-ctdc-backend` | `master` | GraphQL backend: see Section 15 |
| **File service** | `CBIIT/crdc-ctdc-files` | (verify before assuming) | File delivery service |
| **Auth service** | `CBIIT/crdc-ctdc-authn` | (verify before assuming) | Authentication service (renamed from `crdc-ctdc-auth`; the old name still resolves via GitHub redirect) |
| **Data loader (CTDC-specific)** | `CBIIT/crdc-ctdc-dataloader` | (verify before assuming) | CTDC-specific data ingestion |
| **Data loader (shared ICDC base)** | `CBIIT/icdc-dataloader` | (verify before assuming) | Shared loader code |
| **Interoperation** | `CBIIT/crdc-ctdc-interoperation` | (verify before assuming) | Cross-CRDC interoperation |
| **Static content** | `CBIIT/bento-ctdc-static-content` | (verify before assuming) | Static HTML/text content |
| **Deployment** | `CBIIT/ctdc-deployment` | `main` | Deployment manifests |
| **Data model** | `CBIIT/ctdc-model` | `prod` | Graph model: see Section 16 |
| **ReadMe / help content** | `CBIIT/ctdc-readMe-content` | `prod` | User-facing help content |

> **Important:** verify branch names against the `.gitmodules` file or each repo's GitHub default before assuming. The frontend uses `main`, the backend uses `master`, the data model uses `prod`: they are not consistent across components. Also note that a renamed repo keeps resolving under its old name via GitHub's redirect, so `.gitmodules` will not reveal a rename: the auth service is still pinned there as `crdc-ctdc-auth`, but the live repo is now `crdc-ctdc-authn`. Confirm the current repo name on GitHub, not just the submodule pin.

### 17c. Historical / Deprecated Repos (DO NOT use as a source of truth)

These repos exist on `org:CBIIT` and may surface in name-based GitHub searches, but they are **not** part of the active CTDC system. Reading code from them or citing their file paths in tickets is a methodology error.

| Repo | Why It Surfaces in Searches | Status |
|---|---|---|
| `CBIIT/bento-ctdc-frontend` | Created June 2021, last pushed August 2023. Was the original CTDC frontend before the 2023 reboot. | **Abandoned.** The CTDC project was rebooted in July 2023 around the starter-kit + `crdc-ctdc-ui`. Any code or PRs in this repo predate the active production system. |
| `CBIIT/QA_TestComplete` | Holds 2020-era TestComplete scripts for ICDC + CTDC. | **Inactive** as of 2023. |
| `CBIIT/ctdc_uitesting` | 2020-era JUnit test scaffolding. | **Inactive** as of 2020. |
| `CBIIT/ctdc-data-processing` | 2019-era data processing scripts; superseded by `ctdc-dataloader`. | **Inactive** as of 2022. |
| `CBIIT/ctdc-deployments` (with the trailing `s`) | Older deployment artifacts. The canonical deployment repo is `ctdc-deployment` (no `s`). | **Inactive.** Confirmed by `.gitmodules` pin to `ctdc-deployment` (singular). |

When in doubt, the rule is: **if the repo is not in the starter-kit `.gitmodules`, do not treat it as part of active CTDC.**

### 17d. Verification Workflow When an Epic or Ticket Touches Code

1. **Open `CBIIT/crdc-ctdc-starter-kit/.gitmodules`** as the first step. Confirm the component you're investigating is pinned there and note the repo URL.
2. **Read inside the canonical repo only.** Do not read code from a name-similar repo without first checking it appears in `.gitmodules`.
3. **Verify the branch.** Use the default branch listed in Section 17b above, or check the repo's GitHub default if the table lists "verify before assuming."
4. **Cite repo paths in epics/tickets in the form `CBIIT/<repo-name>` with branch where ambiguity matters** (e.g., "branch `main`," "branch `master`," "branch `prod`"). This makes wrong-repo errors easier to catch in review.
5. **If a code search returns a name-matching repo not in `.gitmodules`, ignore it.** This is the most common path to a wrong-repo error: GitHub search treats the historical repo and the canonical repo as equivalent matches by name, but they are not.

### 17e. Why This Section Exists

This section was added 2026-05-06 after a near-miss during the CTDC-2042 (Local Find: Participant) epic creation. The session author searched GitHub for CTDC frontend repos, found both `bento-ctdc-frontend` (last pushed 2023) and `crdc-ctdc-ui` (actively developed), and used the recently-updated heuristic to pick `crdc-ctdc-ui`. That happened to land on the correct canonical repo, but only by coincidence. The user (Senior TPM) caught the methodology gap and pointed at the starter-kit as the source of truth. Section 17 formalizes that as the verified-first-step methodology so the next person doesn't have to rely on coincidence. See also `lessons-learned/2026-05-06-local-find-epic-repo-identity.md` for the lessons-learned record.
