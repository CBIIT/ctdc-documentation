# CTDC File Download & Authorization Stack

**Document Type:** Leadership Overview
**Prepared by:** Gina Kuffel, Senior TPM, BACS/FNL
**Date:** December 18, 2026
**Version:** v2.0
**Project:** Clinical and Translational Data Commons (CTDC)
**Ecosystem:** Cancer Research Data Commons (CRDC) | NCI/CBIIT

> **Revision Note (v2.0):** Rewritten for the NIH Researcher Auth Service (RAS). CTDC's 2026 RAS release, deployed to Production on November 6, 2026, moved login from eRA Commons to RAS at Identity Assurance Level 2 (IAL2) and moved controlled-access file authorization to the user's RAS Passport. **CRDC Fence is still central:** at download time it is the Passport broker inside the CRDC Data Commons Framework (DCF) that reads the Passport's Visas, decides whether they cover the file, and issues the signed URL. Based on source review of the deployed versions (`crdc-ctdc-authn` 1.2.1.2, `crdc-ctdc-files` 1.2.1.2, `crdc-ctdc-ui` 1.7.0.1) and the `ctdc-deployment` service configuration. Sections 3 to 11 are revised; earlier revision notes are summarized in Section 12.

---

## 1. Purpose

This document provides a concise, non-technical overview of how the Clinical and Translational Data Commons (CTDC) lets authorized researchers download research files directly from the application. It describes the flow from the moment a user signs in, through a file request, to receipt of the file, and explains where CTDC connects to NIH's identity service (RAS) and to CRDC's data access services (DCF, Fence, and IndexD).

This document is intended for leadership and program stakeholders. Engineering detail lives in the `crdc-ctdc-authn` repository (`docs/RAS.md`) and in the CTDC engineering knowledge base.

> **Terminology note:** RAS (Researcher Auth Service) is NIH's single sign-on service for controlled-access data. A RAS **Passport** is a signed record, issued at login, of the user's verified identity and their data access approvals; each approval in it is a **Visa** (for example, an approved dbGaP study). DCF (Data Commons Framework) is the CRDC platform that holds file access for the data commons. Two of its services matter here: **Fence**, the Passport broker that understands Passports and Visas, decides whether a user may have a file, and signs the download link; and **IndexD**, the file registry that records where each file is stored and which study (dbGaP accession) it belongs to. Fence and IndexD are NCI CRDC infrastructure, not external services.

---

## 2. Background

CTDC stores scientific research files spanning multiple data types: genomic sequencing files (BAM, FASTQ), radiology images (DICOM), variant call files (VCF), and document-type files (PDFs, study protocols, data supplements). All files registered in CTDC are delivered through the same download workflow, with no file size restriction.

| File Category | Examples | Access Method |
|---|---|---|
| **Genomic Data Files** | BAM, FASTQ | Direct download using a time-limited signed URL issued by CRDC Fence |
| **Radiology Images** | DICOM | Direct download using a time-limited signed URL issued by CRDC Fence |
| **Variant Files** | VCF | Direct download using a time-limited signed URL issued by CRDC Fence |
| **Document Files** | PDF, study protocols, data supplements | Direct download using a time-limited signed URL issued by CRDC Fence |

---

## 3. Identity and Authentication: NIH RAS at IAL2

NIH requires a verified, real-world identity (IAL2, "moderate assurance") for access to controlled-access data repositories. An eRA Commons account alone is IAL1 (self-asserted) and is no longer enough. CTDC therefore signs users in through **NIH RAS**, which accepts only IAL2 identity providers:

* **Login.gov** (identity verified)
* **ID.me**
* **NIH PIV / Smart Card**
* **InCommon** institutions certified at REFEDS IAP High

A researcher links their IAL2 identity to their eRA Commons account once, in the RAS profile settings. RAS then knows both who they are and which dbGaP studies they are approved for.

### What Happens at Login

1. The user clicks **Login** in CTDC and is redirected to RAS.
2. The user chooses an IAL2 identity provider, signs in, and completes multi-factor authentication.
3. RAS returns the user to CTDC with a one-time authorization code.
4. The CTDC authentication service exchanges the code for RAS tokens, then retrieves the user's profile and **Passport** from RAS.
5. The authentication service asks RAS to validate the Passport. **If the Passport is not valid, login fails.**
6. The authentication service stores the session (profile, tokens, and Passport) in a secure MySQL database and sets a session cookie in the user's browser.

> **What changed from v1.6:** the login itself now goes to RAS rather than through Fence, and Login.gov is an identity provider the user chooses at RAS rather than something routed invisibly inside NIH login. Fence has not gone away: its role moved from login to download authorization (Section 4). The old login code paths (NIH, Google, DCF) remain in the authentication service, but the CTDC application uses RAS only.

> ⚠️ **Known issue:** Some users who choose Login.gov are returned to the RAS identity provider page and must choose Login.gov a second time before reaching CTDC. This is tracked as an open defect.

---

## 4. How RAS and Fence Are Involved in Every Download

NIH and CRDC services take part in every controlled-access download, not just at login:

* **NIH RAS** issues the Passport at login and validates it each time CTDC uses it.
* **CRDC Fence**, part of DCF, is the **Passport broker**. CTDC hands Fence the user's Passport and the file's GUID. Fence verifies that the Passport and its Visas were really signed by NIH RAS, translates the Visas (the user's dbGaP approvals) into permissions, and checks them against the study the file belongs to, which it looks up in **CRDC IndexD**. If the user is authorized, Fence issues a **signed URL**: a secure, time-limited link directly to the file in cloud storage.

Think of the Passport as a library card that lists which collections you may borrow from, IndexD as the catalog that says which collection a book is in, and Fence as the librarian who checks the card against the catalog before handing you a temporary key.

This means that if RAS, Fence, or IndexD is unavailable, controlled-access downloads fail, even for users who are already signed in.

---

## 5. How a File Download Works: Step by Step

| Step | What Happens |
|---|---|
| **1** | The user clicks the download icon next to a file. The browser asks the CTDC file service for the file, naming the study (its dbGaP accession) and the file's GUID, and sends the session cookie. |
| **2** | The file service looks up the user's session in MySQL and retrieves the stored RAS Passport. If there is no valid session or Passport, the request is refused. |
| **3** | The file service asks RAS to validate the Passport. If RAS says it is not valid, the request is refused. |
| **4** | The file service sends the Passport to DCF's data access endpoint for that file, which is served by CRDC Fence. Fence verifies the Passport's signatures, looks up the file's study in IndexD, and checks the user's Visas (dbGaP approvals) against it. |
| **5** | If the user is authorized, Fence returns a signed URL. The file service passes it to the browser, and the file transfers directly from cloud storage to the user's machine. The CTDC application server does not stream the file. |
| **6** | The file service writes an audit log entry for the attempt, whether it succeeded or failed (see Section 8a). |

> **What changed from v1.6:** CTDC no longer compares access lists itself, and it no longer sends Fence a Fence login token. It sends the RAS Passport, and Fence makes the authorization decision from the approvals the Passport carries.

---

## 6. Architecture Boundary: What Each Service Is Responsible For

A common question for this architecture is: *which service actually decides who can download what?* The answer spans three CTDC services and two NIH and CRDC services.

| Service | Owner | Role in Access Control |
|---|---|---|
| **Authentication Service** (`crdc-ctdc-authn`) | CTDC | Runs the RAS login, validates the Passport at login, and stores sessions in MySQL. Answers "is this user signed in?" for the other CTDC services, re-checking the Passport with RAS each time. |
| **File Delivery Service** (`crdc-ctdc-files`) | CTDC | Retrieves and re-validates the user's Passport, sends it to Fence for each file, and returns the signed URL. Writes the download audit log. |
| **Backend (GraphQL API)** (`crdc-ctdc-backend`) | CTDC | Serves data queries on the private API. Does not make access decisions: it forwards the session cookie to the authentication service and refuses the request unless the user is signed in. |
| **NIH RAS** | NIH | Verifies identity at IAL2, issues the Passport and Visas, and validates them on request. |
| **CRDC Fence** (in DCF) | NCI CRDC | The Passport broker: verifies the Passport and Visas, decides whether they cover the requested file, and issues the signed URL. |
| **CRDC IndexD** (in DCF) | NCI CRDC | The file registry: where each file is stored and which study it belongs to. |

**What this means:** CTDC holds no list of who is approved for which study. Approvals live in dbGaP, travel in the RAS Passport, and are enforced by CRDC Fence. This keeps CTDC aligned with NIH's controlled-access requirements and means an approval granted or revoked in dbGaP takes effect without any change in CTDC.

---

## 7. Access Control Summary

| Situation | Outcome |
|---|---|
| **Not signed in** | The user can browse public metadata but cannot download files. |
| **Signed in, approved for the study** | The Passport carries a Visa for the study's dbGaP accession; Fence issues a signed URL and the file downloads. |
| **Signed in, not approved for the study** | Fence refuses the request and the user sees a message that they are not authorized for the file. |
| **Passport no longer valid** (expired or revoked) | Validation fails at RAS, the download is refused, and the user signs in again to get a fresh Passport. |

---

## 8. Audit, Compliance, and Session Configuration

### 8a. Audit Logging

> ✅ **Improved in the RAS release.** Both the authentication service and the file service now write **NIH CADR-format** audit log entries, the structured record NIH requires of controlled-access data repositories. The file service writes one for every download attempt by a RAS user, successful or not.

Each download audit entry records:

| Field | Detail |
|---|---|
| **User** | RAS user ID, name, email, organization, and eRA Commons ID |
| **Identity provider** | The IAL2 provider the user signed in with |
| **Transaction** | The RAS transaction ID, session ID, time, source IP address, and browser |
| **Data accessed** | The file GUID, the study's dbGaP accession, and the repository (`dcf`) |
| **Outcome** | The response status and the request duration |

These entries go to the services' application logs.

> ⚠️ **Still disabled:** the older download-event record written to the **Memgraph** graph database (`storeDownloadEvent` in the file service) remains commented out at its call site. The CADR log entries above now provide the download audit trail; engineering should confirm whether the Memgraph record is still wanted or can be removed.

### 8b. Session Timeout Configuration

| Setting | Value | Where it is set |
|---|---|---|
| Authentication service session | **30 minutes** of inactivity (code default) | `config.js` in `crdc-ctdc-authn`; not overridden in the deployment configuration |
| File and interoperation services' session setting | **20 minutes** (`SESSION_TIMEOUT=1200` seconds) | `ctdc-deployment` service configuration, the same for every tier |
| RAS access token | 30 minutes, per the RAS documentation | Issued by RAS |

**What this means in practice:** a user who is inactive for about 20 to 30 minutes is asked to sign in again. The authentication and file services read the same MySQL session store with different timeout settings, so engineering should confirm which value governs a user's session in practice and align the two.

---

## 9. Key Notes for Leadership

- **Login is through NIH RAS at IAL2.** Users choose Login.gov, ID.me, NIH PIV, or an InCommon institution, complete multi-factor authentication, and must have linked that identity to their eRA Commons account. CRDC Fence and the eRA Commons-only login are no longer used.
- **Authorization lives in the RAS Passport and is enforced by CRDC Fence**, the Passport broker in DCF. CTDC stores no access list, so a dbGaP approval or revocation needs no change in CTDC.
- **RAS, Fence, and IndexD are involved in every controlled-access download, not just login.** Their availability is a dependency for downloads.
- **Files are delivered directly from cloud storage** through a time-limited signed URL. There is no file size restriction.
- **Downloads are now audited in NIH CADR format.** The older Memgraph download record is still disabled and needs a keep-or-remove decision.
- **Sessions last 20 to 30 minutes of inactivity.** The two timeout settings should be aligned.
- **One login defect is open:** some Login.gov users must choose Login.gov twice.

---

## 10. Open Items Requiring Engineering Confirmation

| # | Question | Why It Matters | Status |
|---|---|---|---|
| 1 | Should the Memgraph download-event record (`storeDownloadEvent`) be re-enabled or removed, now that CADR audit logs are written? | Avoids two audit trails, one of them silently off | ⚠️ Open: reframed in v2.0 (CADR logging now provides the audit trail) |
| 2 | ~~Is the Google IDP active in any CTDC environment?~~ | ~~User identity classification~~ | ✅ Resolved in v1.2; moot since RAS |
| 3 | Which session timeout governs a user's session: the authentication service's 30-minute default or the file and interoperation services' 20 minutes? | User experience and security policy alignment | ⚠️ Open: values confirmed from configuration in v2.0; alignment decision needed |
| 4 | ~~Has the backend ACL resolution logic been reviewed?~~ | ~~Full access control picture~~ | ✅ Resolved in v1.2: the backend delegates to the authentication service |
| 5 | Fix the Login.gov double-selection defect | First-time user experience for the most common identity provider | ⚠️ Open: tracked as a defect |

---

## 11. Relationship to ICDC

CTDC and ICDC build on the same Bento platform services, but they differ in access control:

| | CTDC | ICDC |
|---|---|---|
| **Login required to download** | Yes: NIH RAS at IAL2 | No: all files are open access |
| **File access control** | Controlled access through RAS Passport Visas (dbGaP) | Open access only |
| **NIH and CRDC services involved** | RAS (login and Passport validation), Fence (Passport broker: authorization and signed URLs), IndexD (file registry) | CRDC IndexD for file lookup only; no login |
| **File size restriction** | None | None |
| **Identity providers** | Login.gov, ID.me, NIH PIV, InCommon (through RAS) | N/A |

---

## 12. Document History

| Version | Date | Author | Summary of Changes |
|---|---|---|---|
| v1.0 | March 2026 | Gina Kuffel, FNL | Initial publication |
| v1.1 | April 3, 2026 | Gina Kuffel, FNL | Revised from source review of `crdc-ctdc-authn`, `crdc-ctdc-files`, `crdc-ctdc-backend`; corrected file size restriction and CRDC service involvement carried over from ICDC docs |
| v1.2 | April 3, 2026 | Gina Kuffel, FNL | Confirmed Google IDP not active; backend delegates authentication to the auth service via `AuthenticationInterceptor`. Added Architecture Boundary section. |
| v1.3 | April 3, 2026 | Gina Kuffel, FNL | Audit logging characterized (`storeDownloadEvent` implemented but commented out); session timeout default confirmed as 30 minutes. |
| v1.4 | April 6, 2026 | Gina Kuffel, FNL | Fence and IndexD described as NCI CRDC infrastructure services, not external NIH services. |
| v1.5 | April 6, 2026 | Gina Kuffel, FNL | Login.gov described as a federated option within NIH login, not a separate entry point. |
| v1.6 | June 17, 2026 | Gina Kuffel, FNL | Download-event audit trail corrected to Memgraph (Neo4j migration complete). |
| v2.0 | December 18, 2026 | Gina Kuffel, FNL | Rewritten for NIH RAS: IAL2 login; Passport and Visa authorization by CRDC Fence as the Passport broker, with IndexD as the file registry; NIH CADR audit logging; current session settings; and the open Login.gov defect. The eRA Commons login and CTDC-side access list checks removed. Open items 1 and 3 reframed; item 5 added. |

---

*CTDC is a project of the National Cancer Institute's Cancer Research Data Commons (CRDC) | Managed by BACS/FNL under NCI/CBIIT*
*Prepared by Gina Kuffel, Senior TPM, BACS/FNL: December 2026*
*v2.0: NIH RAS login and Passport-based authorization; three engineering items remain open*
