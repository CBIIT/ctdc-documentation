# 🛠️ CTDC Data Pipeline Architecture

Where CTDC data lives and how it moves: the AWS accounts and buckets, the Prefect flows that load and promote it, and the databases each tier reads. It is the map behind the data management templates ([`../jira-templates/`](../jira-templates/)) and the data submission workflow ([`../workflows/data-submission-workflow.md`](../workflows/data-submission-workflow.md)). ICDC has a matching page in `CBIIT/icdc-documentation → architecture/data-pipeline.md`.

> **Status (verified 2026-12-18).** The pipeline is mid-transition. Jenkins is retired and every data job runs on Prefect, but the loader and the way data reaches QA, Stage, and Prod are changing under the MEVAL epic (CTDC-2277). Section 5 describes how a study reaches Prod today; Section 6 describes what is being built. Sources: the `dataops_ctdc_pipelines` branch of `CBIIT/ctos-dataops-pipelines`, `CBIIT/ctdc-deployment`, and the Jira tickets named in each section. Items not yet confirmed are listed in Section 8.

---

## 1. The picture

```mermaid
flowchart LR
    subgraph HUB["CRDC Submission Portal (Data Hub)"]
        RP["Release Package<br/>(loading TSVs + indexd.tsv)"]
    end

    subgraph CENTRAL["Central Prefect account (986019062625)"]
        WNP["Non-prod work pool<br/>crdc-curation-8gb / -16gb"]
    end

    subgraph NP["CTDC non-prod account (265135454114)"]
        META["nci-cbiit-clinicaltrialdatacommons-metadata-nonprod<br/>Release Packages"]
        SNAP["crdc-dev-ctdc-opensearch-snapshot-bucket<br/>lower-tier snapshots"]
        SYNCNP["crdc-nonprod-ctdc-sync"]
        subgraph DEVQA["Dev and QA"]
            MGD[("Memgraph Dev")]
            MGQ[("Memgraph QA")]
            OSD[("OpenSearch Dev")]
            OSQ[("OpenSearch QA")]
        end
    end

    subgraph PROD["CTDC prod account (101183076466)"]
        SYNCP["crdc-prod-ctdc-sync"]
        subgraph STGPRD["Stage and Prod"]
            MGS[("Memgraph Stage")]
            MGP[("Memgraph Prod")]
            OSS[("OpenSearch Stage")]
            OSP[("OpenSearch Prod")]
        end
    end

    WUP["Upper-tier workers<br/>crdc-curation-prod-16gb<br/>(read-only S3)"]

    subgraph CRDC["CRDC Data Management prod account (851725494162)"]
        OBJ["nci-crdc-data-bucket-prod<br/>object files"]
    end

    RP -->|written at release| META
    RP -->|object files at Complete| OBJ
    WNP -->|reads| META
    WNP -->|load| MGD
    WNP -->|index| OSD
    WNP -->|snapshot| SNAP
    SNAP -->|restore| OSQ
    SNAP -->|promote: copy| SYNCNP
    SYNCNP -->|one-way sync, about every 10 min| SYNCP
    WUP -->|reads| SYNCP
    WUP -->|restore| OSS
    WUP -->|restore| OSP
```

Every frontend and backend reads **OpenSearch** only: the CTDC backend's database connection to Memgraph is switched off in its deployment configuration. Memgraph is the canonical store the data is loaded into, queried for checks, and (once Section 6 lands) promoted between tiers.

---

## 2. AWS accounts and the security boundary

| Account | ID | What runs there |
|---|---|---|
| CTDC non-prod (`NIH.NCI.CBIIT.CRDC-CTDC.NONPROD`) | `265135454114` | Dev and QA: application, Memgraph, OpenSearch, the metadata and lower-tier snapshot buckets |
| CTDC prod (`NIH.NCI.CBIIT.CRDC-CTDC.PROD`) | `101183076466` | Stage and Prod: application, Memgraph, OpenSearch, the prod side of the sync pair, the `CTDC-PROD-PREFECT` KMS key and the Memgraph secrets |
| Central Prefect (non-prod) | `986019062625` | The shared CRDC non-prod Prefect work pool that runs Dev and QA flows |
| CCDI Manager prod (`NIH.NCI.CBIIT.CCDI-MANAGER.PROD`) | | The upper-tier Prefect workers for Stage and Prod |
| CRDC Data Management prod (`NIH.NCI.CBIIT.CRDC-DATA-MGMT.PROD`) | `851725494162` | `nci-crdc-data-bucket-prod`, the shared bucket for every data commons' object files |

**The boundary** (agreed with NCI Cloud One and the NCI Cybersecurity Branch, June 2026; CTDC-2186):

* Non-prod workers never read from or write to prod-account resources. Data crosses into prod only through the one-way sync bucket pair.
* Upper-tier workers have **read-only** S3 permissions (List and Get, no write) on the buckets they need, plus read access to their secrets and the KMS key.
* Memgraph credentials for Stage and Prod live in Secrets Manager in the CTDC prod account, encrypted with the `CTDC-PROD-PREFECT` KMS key.
* Every change to Stage or Prod infrastructure goes through an NCI ServiceNow request to CloudOne.

---

## 3. Buckets

| Bucket | Account | Holds | Written by | Read by |
|---|---|---|---|---|
| `nci-cbiit-clinicaltrialdatacommons-metadata-nonprod` | CTDC non-prod | Release Packages: one directory per submission release (`<timestamp>-<submission-id>/`) with the loading TSVs, `indexd.tsv`, and `release-info.json` | CRDC Submission Portal, at Release | Loading, dbGaP validation, megazip, and IndexD work |
| `nci-cbiit-clinicaltrialdatacommons-metadata` | CTDC non-prod | Release Packages delivered before the cutover to the bucket above | CRDC Submission Portal (before the cutover) | History only; nothing new should arrive (CTDC-2286) |
| `crdc-dev-ctdc-opensearch-snapshot-bucket` | CTDC non-prod | OpenSearch snapshots for Dev and QA. Deliberately **not** synced, so a snapshot reaches the upper tiers only when someone promotes it | Non-prod snapshot flows | Dev and QA restore flows |
| `crdc-nonprod-ctdc-sync` | CTDC non-prod | Snapshots and exports approved for promotion; separate CRDC and CCDI subdirectories | People and non-prod flows, by copying in | The sync |
| `crdc-prod-ctdc-sync` | CTDC prod | The synced copy, updated from the non-prod bucket about every 10 minutes when something changes | The sync only | Upper-tier restore flows |
| `nci-crdc-data-bucket-prod` | CRDC Data Management prod | Object files (BAM, FASTQ, DICOM, PDFs, megazips), in directories shared across studies | CRDC Submission Portal, when a submission is marked Complete; the megazip flow | CRDC Fence, for signed download URLs |

---

## 4. Prefect: flows and work pools

* **Prefect Cloud** workspace `crdc-workspace`. CTDC's data operations deployments are defined in `config/ctdc_ctos_dataops_prefect.yaml` on the `dataops_ctdc_pipelines` branch of `CBIIT/ctos-dataops-pipelines`.
* **Work pools.** `crdc-curation-8gb-*` and `crdc-curation-16gb-*` are the non-prod pools (Dev and QA). `crdc-curation-prod-16gb-*` is the upper-tier pool (Stage and Prod), built by Terraform with the read-only permission set (CTDC-2195 to CTDC-2200).

| What it does | Deployments | Notes |
|---|---|---|
| Load a study into the graph | The Prefect data loading pipeline (`CBIIT/crdc-ctdc-dataloader`) | Runs once per load, on Dev only, through a local Neo4j into Memgraph (Data Loading Task template) |
| Index OpenSearch from Memgraph | `ctdc-ctos-dataops-memgraph-opensearch-loading` | Builds the indexes from the index definitions in `crdc-ctdc-backend` (`es_indices_ctdc.yml`); under review (CTDC-2421) |
| Back up and restore OpenSearch | `ctdc-ctos-dataops-opensearch-backup` / `-restore` (non-prod); `-backup-prod` / `-restore-prod` (upper tiers); `universal-dataops-opensearch-*` | Snapshots are versioned (for example `3.0.2.1`) and rebuilt whenever the backend's index definitions change (CTDC-2176) |
| Export and import Memgraph | `ctdc-dataops-memgraph-asset-generation`, `ctdc-dataops-memgraph-asset-loading` (and `-prod`) | Dumps a Memgraph database to a CypherL file in S3 and replays it into another |
| Back up and restore Memgraph | `ctdc-ctos-dataops-memgraph-backup` / `-restore` | Snapshot copied to S3 under `ctdc/<tier>/`, named from the release tag and date (CTDC-2366) |
| Validate consent groups | `dbgap_validatation_prod` | dbGaP Validation Task; name spelled as deployed |
| Build megazips | The Prefect megazip job | Megazip Creation Task; writes into the object files directory |

IndexD registration is not a CTDC pipeline step: the DCF team registers the GUIDs (IndexD Registration Task).

---

## 5. How a study reaches Prod today

1. **Release.** The Submission Portal writes the Release Package to `nci-cbiit-clinicaltrialdatacommons-metadata-nonprod`.
2. **Gate.** `dbgap_validatation_prod` reconciles the submission's consent groups with dbGaP. In parallel, the DCF team registers the files in IndexD.
3. **Load (Dev only).** The Prefect data loading pipeline loads the Release Package through a local Neo4j into Memgraph.
4. **Index and snapshot.** OpenSearch is indexed from the graph and a new versioned snapshot is taken into the lower-tier snapshot bucket.
5. **Dev and QA.** The snapshot is restored to Dev, then QA, and verified on each.
6. **Promote.** The approved snapshot is copied into `crdc-nonprod-ctdc-sync`, which syncs it to `crdc-prod-ctdc-sync`.
7. **Stage and Prod.** The upper-tier workers restore it to Stage, then Prod, and each is verified. Prod sign-off closes the Data Loading Task.

**A snapshot restores as a whole.** One study cannot be held back from a snapshot: to promote some studies but not another, a new snapshot is built from a graph without that study (CTDC-2420).

---

## 6. What is changing (MEVAL)

The MEVAL epic (CTDC-2277) replaces the validation and graph-loading parts of the legacy loader with MEVAL, the second-generation CRDC loader already used by CCDI.

* **MEVAL loads on Dev only**, as Prefect flows, and checks each Release Package against the data model deployed on Dev before loading. It can delete and reload one study.
* **Memgraph promotion.** QA, Stage, and Prod receive a full copy of Dev: the Dev Memgraph is exported to a CypherL file and replayed into the target tier (target wiped first), with the matching OpenSearch snapshot restored in the same window so graph and indexes agree. QA imports directly; Stage and Prod import through the sync bucket pair (CTDC-2284, CTDC-2292).
* **Memgraph backup and restore** keeps the exact graph behind any ticket tested in QA recoverable (CTDC-2366).
* **Not covered by MEVAL** (decisions recorded on the epic): the OpenSearch indexing step, GraphQL schema generation, file copying and manifests, and derived-node plugins.

---

## 7. Who runs what

| Work | Owner |
|---|---|
| Data loads, indexing, snapshots, Memgraph flows | Backend and data engineers (the engineer named in the Data Loading Task's Developer field) |
| Prefect workers, buckets, syncs, KMS, secrets, ServiceNow requests | DevOps |
| Release Packages, dbGaP validation, megazip file lists, IndexD handoff | Data Concierge |
| Memgraph count checks and Cypher queries | Data engineer |

---

## 8. To confirm with engineering

* Whether the legacy loader's Prefect pipeline indexes OpenSearch itself or through the Memgraph to OpenSearch flow, and when CTDC-2421 makes the latter the standard path.
* The bucket that holds the Memgraph backups (recorded on CTDC-2366).
* Which lower-tier work pool runs the snapshot restore to QA, and whether the `universal-dataops-opensearch-*` deployments replace the CTDC-specific ones.
* The account ID of the CCDI Manager prod account that hosts the upper-tier workers.
* Adam Davenport's original CTDC bucket diagram (CTDC-2203): where its editable source lives, so this page can link it.
