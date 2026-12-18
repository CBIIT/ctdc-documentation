# 🧬 CTDC Domain Context

What CTDC is, which systems and repositories make it up, and how data moves into, through, and out of it. Moved out of `claude/SKILL.md` Section 2 on 2026-12-18, matching ICDC (`CBIIT/icdc-documentation → architecture/domain-context.md`). This is the canonical home for this content.

---

## About CTDC

The **Clinical and Translational Data Commons (CTDC)** is part of NCI's Cancer Research Data Commons (CRDC). It gives researchers access to clinical trial and translational research data (for example the Cancer Moonshot Biobank and NCTN trial studies), so they can explore participants, diagnoses, therapies, biospecimens, and data files across studies, and download or analyze the files they are authorized to use.

* *Public site*: `https://clinical.datacommons.cancer.gov`
* *Pages*: Home, Studies, Study Detail, Explore (the faceted dashboard), Participant Detail, Program Details, Portfolio, Search, Cart, and the Data Model Navigator. [`../ui-property-map/`](../ui-property-map/) traces every value on these pages to the model property behind it.
* *Jira*: project `CTDC`, board 641
* *Sister project*: the Integrated Canine Data Commons (ICDC), in the same ecosystem with a separate Jira project. ICDC data is open access; CTDC data includes controlled-access files.

### Multiomics context

The team works with multiomics data: datasets that combine several kinds of biological measurement (genomics, proteomics, transcriptomics, imaging) from the same samples. When writing for stakeholders, explain it simply: *"data that measures many different biological signals from the same samples, like reading both the DNA instructions and the proteins those instructions produce."*

---

## Systems and repositories

The source of truth for which repositories are part of active CTDC is the `.gitmodules` file in [`CBIIT/crdc-ctdc-starter-kit`](https://github.com/CBIIT/crdc-ctdc-starter-kit). A repository not pinned there is historical or unrelated, even if its name looks right (see `claude/SKILL.md` Section 17 for the deprecated look-alikes).

| Component | Repository | What it does |
|---|---|---|
| Frontend | `CBIIT/crdc-ctdc-ui` | React web application (Bento Framework) |
| Backend | `CBIIT/crdc-ctdc-backend` | Spring Boot GraphQL API; reads Memgraph and OpenSearch through custom Java DataFetchers |
| File service | `CBIIT/crdc-ctdc-files` | Turns a file request into a signed download URL: sends the user's RAS Passport to CRDC Fence, which authorizes the file |
| Auth service | `CBIIT/crdc-ctdc-authn` | NIH Researcher Auth Service (RAS) login at IAL2, Passport validation, and sessions |
| Data loader | `CBIIT/crdc-ctdc-dataloader` | Loads study metadata; run by the Prefect data loading pipeline |
| Interoperation | `CBIIT/crdc-ctdc-interoperation` | Cross-CRDC services, including the export of file manifests to the Cancer Genomics Cloud |
| Static content | `CBIIT/bento-ctdc-static-content` | Static page text and images |
| Help content | `CBIIT/ctdc-readMe-content` | User-facing help content |
| Data model | `CBIIT/ctdc-model` | The CTDC data model (MDF YAML); `prod` is the released branch |
| Deployment | `CBIIT/ctdc-deployment` | Deployment configuration and the versions deployed to each tier |

**Stack note.** Some repository READMEs still describe Neo4j and a Neo4j GraphQL plugin. That is out of date: CTDC's metadata store is **Memgraph** (migrated from Neo4j), search and counts come from **OpenSearch**, and the backend uses custom Java DataFetchers.

### Tiers

| Tier | URL | What it holds |
|---|---|---|
| Dev | `https://clinical-dev.datacommons.cancer.gov` | Newest beta builds; engineering integration |
| QA | `https://clinical-qa.datacommons.cancer.gov` | Beta builds under QA regression |
| Stage | `https://clinical-stage.datacommons.cancer.gov` | The release candidate; pre-production validation |
| Prod | `https://clinical.datacommons.cancer.gov` | The public release |

Every change follows Dev → QA → Stage → Prod. The release process is in [`../workflows/software-release-playbook.md`](../workflows/software-release-playbook.md).

---

## How data moves

CTDC has three distinct data pathways. Mixing them up is the most common error in tickets and stakeholder writing.

### 1. Study data in: CRDC submission → Prefect → Memgraph → OpenSearch

* A study submits its data through the **CRDC Submission Portal** (Data Hub). When the submission is released, the Data Hub produces a **Release Package**: the metadata loading TSVs plus an `indexd.tsv` manifest of the files and their Data Hub-generated GUIDs.
* For controlled-access studies, the submission's consent groups are first reconciled with dbGaP (the dbGaP Validation Task).
* The **Prefect data loading pipeline** runs `crdc-ctdc-dataloader` once per load: it loads the study through a local Neo4j into a single **Memgraph**, the canonical metadata store. Each tier's **OpenSearch**, which the frontend reads, is then populated by backup and restore. There is no Jenkins step for data loading.
* The accounts, buckets, Prefect flows, and promotion path behind this are in [`data-pipeline.md`](./data-pipeline.md).
* The data management templates in [`../jira-templates/`](../jira-templates/) (Data Submission Epic, dbGaP Validation, IndexD Registration, Data Loading, Megazip) cover each step; [`../workflows/data-submission-workflow.md`](../workflows/data-submission-workflow.md) is the end-to-end process.

### 2. Files out to a user: RAS Passport → Fence and IndexD → signed URL

* Each data file is registered in **IndexD** (CRDC's file index) under its GUID, through the DCF team (the IndexD Registration Task). Until registration, the file appears in CTDC but does not download.
* A user signs in through the NIH Researcher Auth Service (RAS) at IAL2, which replaced the eRA Commons login in the 2026 RAS release (in Production since November 6, 2026). Login gives the user a RAS **Passport** carrying their dbGaP approvals (Visas).
* When the user requests a file, the file service sends the Passport to **CRDC Fence**, the Passport broker in the Data Commons Framework (DCF). Fence verifies the Passport, looks up the file's study in **IndexD**, checks the Visas against it, and returns a time-limited signed URL. The user downloads directly from cloud storage.
* Detail: [`file-download-and-auth-stack.md`](./file-download-and-auth-stack.md).

### 3. Files out to analysis: export to the Cancer Genomics Cloud

* From the Cart, a user exports a file manifest to the **Cancer Genomics Cloud (CGC)**, where the files can be analyzed without downloading them. The researcher tutorials on the public tutorial site ([`../tutorials/`](../tutorials/)) walk through it.

### The data model

The shape of all of this is the CTDC data model in `CBIIT/ctdc-model`. Changes to it are data management work (the two modeling templates), go through a CDE Request Workbook, and are versioned and published through MDB and STS. [`../data-model-ecosystem/`](../data-model-ecosystem/) explains the full chain.
