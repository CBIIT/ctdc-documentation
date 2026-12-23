# 🎫 CTDC Ticket Templates

One file per Jira artifact type. Each template file holds its own section order, content rules, canonical example, and version notes; this page is the index and the decision tree for picking the right one. Full version history is in [`../CHANGELOG.md`](../CHANGELOG.md) and in each template's own version notes.

Recurring process SOPs (what to do per cadence) are in [`../workflows/`](../workflows/). Retired templates are in [`../archive/`](../archive/).

Drafting tickets with your own Claude? Start with [`USING-WITH-CLAUDE.md`](./USING-WITH-CLAUDE.md): the one-time setup and the project instructions to paste.


> **Who creates tickets.** Only the TPMs, Gina Kuffel and Stephanie Singleton, create Jira tickets. Everyone else asks one of them; these templates are published so the whole team knows what a ticket will contain.
---

## 🧭 The Two Functions of the CTDC Team

Templates in this library map to one of the team's two primary functions. Knowing which lane a piece of work belongs in is the first step in picking the right template.

### Software development
Designing, coding, testing, and releasing the React frontend, the Java backend, the microservices, and the infrastructure. Verified against application *behavior*. Tracked with the User Story, Epic, Design Task, DevOps Task, Release, and Bug templates.

### Data management
Managing CRDC submissions, modeling the shape of CTDC's data, and loading data into CTDC's databases. Verified against application *contents* (row counts, page renders, downloadable artifacts) and against schema state (node types, properties, relationships, version numbers).

**Every study submission is one Data Submission Epic** (DO-EPIC, since 2026-09-25). The epic carries study identity (Submission Details, lifecycle, risks, chronology) and closes when the study is verified in Production. It replaces the Data Submission user story (DO-STORY, retired). Study submissions no longer sit under the Data Integration epic (CTDC-1664), which stays open as the standing epic for cross-study integration work that no single submission owns. The submission's tasks hang off it, and they fall into **two sub-functions**:

- **Loading data**: taking a CRDC submission's *contents* into CTDC's databases. Four work patterns, all children of the submission epic through the Epic Link and linked to each other with `Relates`, never `Blocks`:
  - **Consent-group gate**: running the `dbgap_validatation_prod` Prefect deployment against the released submission so its consent group / ACL values reconcile with dbGaP before anything is indexed or loaded. Use the **dbGaP Validation Task** (DO-DBGAP).
  - **IndexD registration**: registering the submission's Data Hub-generated file GUIDs through the external DCF handoff. Runs in parallel with the load; file downloads resolve once the GUIDs are registered and spot-checked. Use the **IndexD Registration Task** (DO-INDEX).
  - **End-to-end load**: promoting metadata through Dev, QA, Stage, and Prod with one Prefect data loading run on the Dev tier and an OpenSearch backup and restore into each tier, checking counts against the Release Packages at each tier. Use the **Data Loading Task** (DO-LOAD).
  - **Megazip**: bundling the study's object files into one `.zip` per `data_file_type` and submitting their metadata to the CRDC Submission Portal (metadata-only, with Data Concierge-generated GUIDs, since the Portal assigns GUIDs only to CLI-uploaded object files), then indexing them with a hand-authored `indexd.tsv`. Use the **Megazip Creation Task** (DO-ZIP); the megazips are loaded on a paired **Data Loading Task** (DO-LOAD) titled `Data Loading: <token> Megazips`.
- **Modeling data**: changing the *shape* of what CTDC's databases can hold. **Every model change records in a CDE Request Workbook; there is no "no workbook" path.** The two work patterns split on the *driver* of the change, and the driver selects which workbook holds the term-level truth:
  - **Study-driven model changes**: properties, enums, or permissible values requested by an incoming study submission, anchored on that **study's** CDE Request Workbook (owned by the study's Data Concierge). Use **Data Modeling for Study Submission** (DO-MODEL). The task is a child of the Submission Data Modeling epic and links to the study's submission epic with `Relates`.
  - **Internally / CTDC-driven model changes**: changes initiated by the CTDC project itself (the application roadmap or the data team), across the full range from a single additive optional property to a breaking multi-repo refactor, anchored on the single persistent **internal CTDC CDE Request Workbook** (owned by the CTDC project, no individual owner). Use the **Data Model Update Task** (DO-INTMODEL), a child of the Internal Data Modeling epic.

The two modeling templates share one shape except for a single section: DO-MODEL (v11) carries a study-specific ⭐ Data Concierge section (6 sections), while DO-INTMODEL deliberately stays at 5. Otherwise they differ only by context: which workbook holds the term-level truth, and which surface is the close trigger.

Application pages updating when new data is loaded is the application working as designed: it does not mean software work is involved. The model is stable, the code is unchanged; only the contents shift. Schema changes are a different sub-function within data management, not software development, because the *concern* is data shape: the cascading loader code and frontend rendering updates are owned by the data management ticket as children of the model change.

---

## 🎫 Template Inventory

### Software development lane

| Template | File | Status | Canonical Examples |
|---|---|---|---|
| **User Story** | [`user-story-template.md`](./user-story-template.md) | ✅ v4.2 (2026-11-02) | CTDC-1691 |
| **Epic (lean v2)** | [`epic-templates.md`](./epic-templates.md) | ✅ v2.1 (2026-10-13) | CTDC-1802 |
| **Data Epic Variant** | [`epic-templates.md`](./epic-templates.md) | ✅ v1 (2026-09-25) | CTDC-2217, CTDC-1801 |
| **Design Task** | [`design-task-template.md`](./design-task-template.md) | ✅ v5 (2026-11-13) | CTDC-2044, CTDC-2045 |
| **DevOps Task** | [`devops-task-template.md`](./devops-task-template.md) | ✅ v1.2 (2026-12-23) | CTDC-2261 (RDS MySQL engine upgrade) |
| **General Task** | [`general-task-template.md`](./general-task-template.md) | ✅ v1.6 (2026-12-10) | CTDC-2274 |
| **Release Ticket Templates** | [`release-ticket-templates.md`](./release-ticket-templates.md) | ✅ v8.6 (2026-12-18) | CTDC-2295 (FY27 epic), CTDC-2130 (FDQA epic), CTDC-2128 (Stage), CTDC-2129 (Prod), CTDC-2254 (Prod) |
| **Bug** | [`bug-template.md`](./bug-template.md) | ✅ v1 (2026-11-03) | none yet (shared canonical: ICDC-4312) |
| **Invicti Scan Remediation Epic** | [`invicti-scan-epic-template.md`](./invicti-scan-epic-template.md) | ✅ v1.3 (2026-11-30) | Lockstep with ICDC |
| **Invicti Finding Task** | [`invicti-finding-task-template.md`](./invicti-finding-task-template.md) | ✅ v1.3 (2026-11-30) | Lockstep with ICDC |

### Data management lane

> **Template IDs are stable Data Operations (DO) codes** (since 2026-07-23; SKILL.md Section 7, "Data Management Templates"). A code is assigned once and never reused; a retired template keeps its code, marked retired. Operational order is carried by the Step column. Crosswalk from the older letter IDs:
>
> | DO code | Legacy ID (2026-06-16 to 2026-07-23) | Legacy ID (before 2026-06-16) |
> |---|---|---|
> | DO-EPIC | none (added 2026-09-25) | none |
> | DO-STORY *(retired 2026-09-25)* | `7e` | `7j` |
> | DO-MODEL | `7f` | `7g` |
> | DO-INDEX | `7g` | `7h` |
> | DO-LOAD | `7h` | `7e` |
> | DO-ZIP | `7i` | `7i` |
> | DO-INTMODEL | `7j` | `7f` |
> | DO-DBGAP | `7k` | none |

**Study Submission Flow**

| Step | Template | File | Work pattern | Status | Canonical Examples |
|---|---|---|---|---|---|
| 1 | **DO-EPIC · Data Submission Epic** | [`data-submission-epic-template.md`](./data-submission-epic-template.md) | Submission: one epic per study submission | ✅ v1.2 (2026-10-13) | CTDC-2110 (CMB v6, pilot) |
| 2 | **DO-MODEL · Data Modeling for Study Submission** | [`data-modeling-study-submission-template.md`](./data-modeling-study-submission-template.md) | Modeling data: study-driven | ✅ v11 (2026-07-22) | CTDC-2051 (NCI-MATCH Arm Z1D); CTDC-2111 (CMB v6, current link pattern) |
| 3 | **DO-DBGAP · dbGaP Validation Task** | [`dbgap-validation-task-template.md`](./dbgap-validation-task-template.md) | Loading data: consent-group gate | ✅ v2 (2026-09-16) | CTDC-2141 (first of the pattern); CTDC-2233 (CMB v6, first under a submission epic) |
| 4 | **DO-INDEX · IndexD Registration Task** | [`indexd-registration-task-template.md`](./indexd-registration-task-template.md) | Loading data: IndexD registration | ✅ v11 (2026-10-22) | None in v9 shape yet (ICDC-4194 is the reference) |
| 5 | **DO-LOAD · Data Loading Task** | [`data-loading-task-template.md`](./data-loading-task-template.md) | Loading data: end-to-end load | ✅ v11 (2026-12-10) | AHEP0731 load (CTDC-2063) |
| 6 | **DO-ZIP · Megazip Creation Task** | [`megazip-creation-task-template.md`](./megazip-creation-task-template.md) | Creating a megazip (CTDC-created artifact) | ✅ v5 (2026-11-24) | CTDC-2207 (CMB v6) with CTDC-2297; v3: CTDC-2220, CTDC-2221 |
| 6a | **DO-ZIP attachment** | [`megazip-indexd-template.tsv`](./megazip-indexd-template.tsv) | Hand-authored `indexd.tsv` skeleton attached to every Megazip Creation Task | n/a | n/a |
| retired | ~~**DO-STORY · Data Submission User Story**~~ | [`data-submission-user-story-template.md`](../archive/data-submission-user-story-template.md) | Submission: former parent user story | ⛔ Retired 2026-09-25 | CTDC-1666 (historical) |

**Internal Modeling**

| Template | File | Work pattern | Status | Canonical Examples |
|---|---|---|---|---|
| **DO-INTMODEL · Data Model Update Task** | [`data-model-update-template.md`](./data-model-update-template.md) | Modeling data: internally / CTDC-driven | ✅ v14 (2026-07-20) | CTDC-2068 (Program curation properties) |

**Sprint rule.** Every ticket created from a DO task template goes into the standing `CTDC Data Related` sprint (board 641, sprint id 8612) at creation; a TPM pulls it into a numbered sprint when the work is scheduled. Epics are not placed in sprints.

---

## 🧭 Picking a Template

When the user asks Claude to draft a ticket or run a recurring workflow:

1. **First, decide which lane the work is in**: software development or data management. If data management, decide which sub-function and work pattern. Use this decision tree:
   - *Is a new study submission (or a new version of a study) starting?* → **Data Submission Epic (DO-EPIC)**; every task below for that submission hangs off it
   - *Has the submission been released and does it need its consent groups reconciled against dbGaP before indexing or loading?* → **dbGaP Validation Task (DO-DBGAP)**
   - *Are the files in this submission still pending IndexD GUID registration via the external DCF team?* → **IndexD Registration Task (DO-INDEX)**
   - *Is new data being loaded into the existing schema?* (new study, new files for an existing study) → **Data Loading Task (DO-LOAD)**
   - *Does the study need one downloadable zip per data file type?* → **Megazip Creation Task (DO-ZIP)**, plus a paired **Data Loading Task (DO-LOAD)** for the megazips
   - *Is the schema changing because an incoming **study submission** needs new properties / enums / permissible values, with that study's CDE Request Workbook as the spec?* → **Data Modeling for Study Submission (DO-MODEL)**: study-driven; records in the study's workbook (owned by the study's Data Concierge)
   - *Is the schema changing because the **CTDC project itself** decided to change it (the application roadmap or the data team), anywhere from a single additive optional property to a breaking multi-repo refactor?* → **Data Model Update Task (DO-INTMODEL)**: internally/CTDC-driven; records in the internal CTDC workbook (owned by the project, no individual owner)
   - *(Either way, a model change always records in a CDE Request Workbook; the driver just decides which one. There is no "no workbook" path.)*
   - *None of the above?* → software development family
2. **Check if a component exists for that task**: look in this folder (ticket templates), in [`../workflows/`](../workflows/) (recurring workflows), and in `claude/SKILL.md` Sections 7 and 12.
3. **If yes, follow the component exactly**: section order, emoji set, content rules, step order, all of it.
4. **If no component exists yet**, fall back to the closest adjacent component and note the gap to the user so it can be drafted.
5. **Point to the canonical component file** in chat replies or Jira comments when relevant, so the next person picking up similar work knows where the convention is documented. Ticket bodies stay lean and carry no such pointers.

---

## ➕ Adding or Retiring a Template

1. Create `<artifact-type>-template.md` in this folder (for example `bug-template.md`, `data-submission-epic-template.md`). Follow the standard structure: a usage statement, a "why this template" rationale, the section order and standing emoji set, required content rules, the publishing workflow, and dated version notes at the top.
2. Add a row to the inventory table above with the current version and canonical example. For a data management template, note the sub-function and work pattern.
3. A new data operations template gets a new permanent DO code (never a retired one) and a row in the DO tables and crosswalk in `claude/SKILL.md` Section 7.
4. To retire a template, keep its DO code, mark it retired in the inventory, and move the file to [`../archive/`](../archive/).
5. Record the change in [`../CHANGELOG.md`](../CHANGELOG.md). If the drafting produced reusable methodology insights, add a dated file to [`../lessons-learned/`](../lessons-learned/).

General repository conventions are in [`../CONTRIBUTING.md`](../CONTRIBUTING.md).
