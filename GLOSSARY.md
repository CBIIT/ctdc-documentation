# 📖 CTDC Glossary

Plain meanings for the terms and acronyms used across this repository, in standup, and in Jira. Data model terms have a fuller glossary in [`data-model-ecosystem/guide.md`](./data-model-ecosystem/guide.md#10-glossary).

---

## Programs and organizations

| Term | Plain meaning |
|---|---|
| **BACS** | Bioinformatics and Computational Science Directorate at FNL, where the CTDC TPMs sit |
| **CBIIT** | NCI's Center for Biomedical Informatics and Information Technology; federal leadership for CTDC |
| **CMB** | Cancer Moonshot Biobank, a CTDC study submitted in numbered versions (for example CMB v6) |
| **COP** | NCI's Comparative Oncology Program, the source of ICDC's canine studies |
| **CRDC** | Cancer Research Data Commons: NCI's family of data commons (CTDC, ICDC, and others) and the shared services they use |
| **CTDC** | Clinical and Translational Data Commons: this project |
| **ESI** | Essential Software Inc, the subcontractor that builds the CTDC application |
| **FNL** | Frederick National Laboratory for Cancer Research, the prime contractor |
| **ICDC** | Integrated Canine Data Commons, CTDC's sister project |
| **NCTN** | NCI's National Clinical Trials Network; several CTDC studies come from NCTN trials (for example NCI-MATCH arms) |

## Data submission and loading

| Term | Plain meaning |
|---|---|
| **CRDC Submission Portal** (Data Hub) | The CRDC website where submitters upload and validate study data |
| **Consent group** | The dbGaP category that says who may use a participant's data; the dbGaP Validation Task checks it before loading |
| **Data Concierge** | The team member who guides a study submission from request to release |
| **Data release** | New or updated study data reaching the site. Separate from a software release |
| **dbGaP** | NIH's database of controlled-access studies. Each has a `phs` accession number, and researchers apply to it for access |
| **DCF** | Data Commons Framework: the CRDC platform and team behind file access for the data commons. Runs Fence and IndexD, and registers CTDC's file records in IndexD |
| **DHDM** | The Data Hub Jira board that tracks data model change reviews |
| **DO code** | The permanent ID of a data operations template, such as DO-LOAD or DO-INDEX |
| **GUID** | The unique ID every data file gets; IndexD uses it to find the file |
| **indexd.tsv** | The manifest of files and GUIDs in a Release Package, used to register them in IndexD |
| **Megazip** | One `.zip` per data file type for a study, so a researcher can download a whole type at once |
| **Memgraph** | CTDC's graph database, the canonical store for study metadata (replaced Neo4j) |
| **OpenSearch** | The search engine behind the site's pages, counts, and filters; each tier has its own |
| **Prefect** | The workflow tool that runs CTDC's data loading pipeline |
| **Release Package** | What the Submission Portal produces when a submission is released: the metadata loading files and the `indexd.tsv` |

## Data model

| Term | Plain meaning |
|---|---|
| **caDSR** | NCI's registry of standard data definitions |
| **CDE** | Common Data Element: one standard definition from caDSR, often with its allowed values |
| **CDE Request Workbook** | The spreadsheet that records every term in a model change and its status |
| **DMN** | Data Model Navigator: the page that displays the data model |
| **MDB** | Metamodel Database: stores every commons' model and value lists |
| **MDF** | Model Description Format: the YAML layout the model is written in |
| **Node / property** | A type of record (such as `participant` or `specimen`) and one field on a node (such as `platform`) |
| **PV** | Permissible Value: one allowed answer for a property |
| **SI team** | Semantic Infrastructure: the NCI team that maintains caDSR |
| **STS** | Simple Terminology Service: the API that answers questions from MDB |

## Access and files

| Term | Plain meaning |
|---|---|
| **Controlled access** | Data that only researchers with an approved dbGaP application may download |
| **Fence** | The CRDC Passport broker in DCF: at download time it verifies a user's RAS Passport, checks the Visas against the file's study, and issues the signed URL. (Before RAS, it also brokered CTDC's eRA Commons login.) |
| **IAL2** | Identity Assurance Level 2: the identity-proofing level RAS requires |
| **IndexD** | The CRDC file registry: maps a GUID to where the file is stored |
| **Passport / Visa** | The signed record RAS issues at login: the user's verified identity (Passport) and each data access approval in it, such as a dbGaP study (Visa) |
| **RAS** | NIH Researcher Auth Service: how users sign in to CTDC, with an IAL2 identity provider such as Login.gov or ID.me |
| **Signed URL** | A time-limited link straight to a file in cloud storage |
| **CGC** | Cancer Genomics Cloud (Seven Bridges): where researchers can analyze CTDC files without downloading them |

## Software delivery

| Term | Plain meaning |
|---|---|
| **Beta / RC / Gamma** | Build stages: beta builds land on Dev and QA, the release candidate (RC) goes to Stage, the gamma build is the public release |
| **Bento** | The framework the CTDC frontend and backend are built on |
| **Final Design QA** | The designer's check of a release on the QA tier before it goes to Stage |
| **Fix Version** | The Jira field that ties a ticket to the release it shipped in |
| **Hot fix** | An urgent release outside the quarterly schedule |
| **Katalon** | The automated testing tool QA uses |
| **ServiceNow** | NCI's request system; upper-tier changes (Stage, Prod) need a ServiceNow request |
| **Starter kit** | `CBIIT/crdc-ctdc-starter-kit`, the repository that lists every active CTDC repository |
| **Tiers** | Dev, QA, Stage, Prod: every change moves through them in that order |

## Security

| Term | Plain meaning |
|---|---|
| **Disposition** | A formal decision by NCI Security that a scan finding is a false positive or an accepted risk |
| **Invicti** | The scanner NCI Security runs against CTDC each month |
| **ISSO** | Information System Security Officer, NCI Security's contact for CTDC |
| **SLA** | The number of days NCI allows to fix a finding, set by severity and whether the site is public |
| **Twistlock** | The container image scanner whose findings are also triaged in `#ctdc-security` |

## Team and Jira

| Term | Plain meaning |
|---|---|
| **Card line** | The first line of an epic description, shown on the Federal Leadership Kanban board |
| **Epic Link** | The Jira field (`customfield_12350`) that puts a ticket under an epic |
| **Spike** | A research task whose deliverable is a written assessment, not code |
| **Standing sprint** | `CTDC Data Related`: where data operations tickets wait until a TPM schedules them |
| **TPM** | Technical Project Manager |
