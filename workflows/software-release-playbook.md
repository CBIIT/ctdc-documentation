# 🚀 CTDC Software Release Playbook

> **Use this playbook for every CTDC software release, from planning through Feature Freeze, Release Candidate (RC) build, promotion up the environment ladder, production ("Gamma") deployment, close-out, and retro.** It is the standing process document. Its authoritative parent is the **CTDC Team Charter: Build, Deploy, & Release Process**; this playbook operationalizes the Charter into an executable, phase-by-phase runbook. The per-release *instrument* is the **Release Dashboard** (`.xlsx`); the per-release *schedule* is the **Release Roadmap** deck. When any artifact disagrees, precedence is: **Team Charter → this playbook → dashboard/roadmap**.

**Why this playbook**

The Team Charter defines the *rules* (versioning, Gitflow, Jira workflow, freezes, Definition of Done). The Release Dashboard is the *checklist* for one release. The Roadmap is the *schedule*. None of them, alone, walks a release manager phase-by-phase from kickoff to close with the gates, RACI, and rollback spelled out. This playbook is that connective runbook, written down so the process is durable, diffable in git, and legible to a new team member on day one.

**Operating context.** Part of the CTDC operational skill (`CBIIT/ctdc-documentation → claude/SKILL.md`). Jira project key **CTDC**, board **641** (the Charter's older `rapidView=1137` link is a retired board). The development team is the **Essential Software Inc (ESI)** subcontractor under FNL/BACS (NCI prime); **federal leadership sits in NCI/CBIIT**. Jira-driven steps (Fix Version setup, scope pull, Fix Version hygiene, the Final Design QA epic) run through Jira in the TPM's signed-in browser session; if Jira cannot be reached, release data work stops until access is restored.

**Software releases vs. data releases.** Strictly separate; never conflated. This playbook covers *software* (versioned application components). Study loads, data-model versions, and OpenSearch index rebuilds are *data* releases with their own tasks. Data-team work may run in parallel on the roadmap but does not gate a software release.

**Cadence.** Targeted **quarterly** (`YYYY QN` naming), scope-readiness driven. The team runs **3-week sprints**; a release spans roughly **three sprints**, and the **last sprint of the cycle is the "Testing Sprint"** (feature freeze is issued at its start). Off-cycle releases (hotfixes, security bumps) follow this same playbook.

---

## 🎫 Jira Mechanics of a Release

How work becomes a release *inside Jira*. This is the backbone the Charter defines and the dashboard assumes.

### Workflow states (verified against live CTDC tickets)

| State | Category | Meaning |
|---|---|---|
| **Open** | To Do | Triaged, not started |
| **In Progress** | In Progress | Developer actively working |
| **Ready for Review** | In Progress | PR opened; **assigned to the Technical Lead** for code review |
| **Ready for QA Testing** | In Progress | Merged + built + deployed to QA; **assigned to the QA Lead** |
| **Testing** | In Progress | QA actively testing on the QA environment |
| **Reopened** | In Progress | QA test failed; **reassigned to the original developer** to fix |
| **On Hold** | In Progress | Blocked/parked with reason |
| **Closed** | Done | Passed QA; terminal state (this is the team's "Done") |

Issue types: **Epic · User Story · Task · Bug.** The lifecycle: a feature branches off `develop`, a PR moves its issue to *Ready for Review* (Tech Lead), and on merge + QA deploy it becomes *Ready for QA Testing* (QA Lead). Test pass → *Closed*; test fail → *Reopened* → back to the developer.

### Internal releases, Fix Versions, and release notes

- **Weekly builds are internal releases**: perpetual-beta Docker builds handed to QA, named `major.minor.patch.jenkins-build-number` (for example `1.0.0.285`). Builds are not Jira versions.
- **One Jira Fix Version per Production release**, named for the release, never for a microservice or a package: `CTDC <YYYY> Q<N> Software Release` for a quarterly release, `CTDC <YYYY> Q<N> Hot Fix` for an out-of-band release. The TPM creates it in Phase 0, leaves its dates empty (dates live on the Release Dashboard), and marks it *Released* when the Production deployment closes.
- **Stamping**: every story, bug, and finding ticket whose code ships in the release gets that release's Fix Version when it enters a QA build. After the Release Candidate is cut, new `develop` work gets the *next* release's Fix Version; release-blocker fixes on the RC keep the current one. A ticket that slips is moved to the next release's Fix Version, never left on both.
- **The Fix Version is the scope of the release notes.** There is no version merge: the scope is one Fix Version from the start.
- **Microservice versions are not Jira versions.** Each service's version lives in its git tag, its Docker image, and `/version`; the deployment package's `versions.yaml` in CTDC's deployment repository pins the exact version of every service, and the Deployment Package task records it on the Release Dashboard. Which service a ticket changed is shown by its pull request (one ticket, one pull request).
- **The Deployment Package Number is not a Jira version either.** It is the Frontend version plus a package build counter, and it changes whenever DevOps rebuilds the package, even with no code change, so it identifies a deployment, not a release.
- *Why one release-level Fix Version*: per-microservice Fix Versions meant four or five versions per release plus internal versions to merge, and tickets were regularly tagged to the wrong service or the wrong release. One release-level Fix Version can be created before work starts and gives the release notes a single query. Per-microservice Fix Versions already in Jira stay as history.

### What a ticket records at Ready for QA Testing

Before a ticket moves to *Ready for QA Testing*, the developer records:

| Field | Example | Records |
|---|---|---|
| **Service Build Version** | `FE 1.6.0.6` (one per service the ticket changed) | The service build the ticket's pull request first landed in |
| **GitHub Release Tag** | `1.6.0.5.2` | The Deployment Package Number (the `ctdc-deployment` release tag) deployed to QA |
| **OpenSearch Snapshot** | Snapshot name | The OpenSearch snapshot the ticket was tested against |
| **Memgraph Backup** | Backup name | The Memgraph backup the ticket was tested against |

- Enter **Not Applicable** for any value that doesn't apply, for example a ticket with no code.
- **QA's check before testing**: the deployed tag's `versions.yaml` is at or above every Service Build Version on the ticket. If it isn't, the fix is not in the package QA deployed, and the ticket goes back to the developer.
- *Why both a build and a tag*: `versions.yaml` changes as developers bump their services, so the release tag shows what QA deployed but not whether a ticket's fix is in it. The build ties the ticket to its code and the tag ties it to the deployment.
- **Jira fields**: requested from the Jira admin as fields on User Story, Bug, and Task, required on every transition into *Ready for QA Testing*. Until they exist, put the values in the Ready for QA Testing comment.
- *Why the data fields*: CTDC builds its data once on DEV and promotes it to the other tiers by backup and restore, so the snapshot and backup name the exact data QA tested.

### Beta → Release Candidate → Gamma (release maturity)

**The core mental model.** Development never stops. Between production releases, the team is continuously building, iterating, and pushing new incremental builds: first to **dev**, then to **qa** for QA to test. **Every one of these internal builds is a "beta release."** They are "perpetual beta": each new build just increments the **build number** (the 4th digit), and they stay on dev + qa. Betas are *never* pushed to stage or prod.

Only when a beta build is stable and complete enough (after Feature Freeze and Code Freeze) does the team **identify it as the Release Candidate (RC)**. The RC is the single beta build chosen to become the release. Only the RC is promoted up the rest of the ladder: to **stage**, then to **prod**. Once it passes all verification there, that RC becomes the **gamma release**: the final, stable, public production build.

In short: **beta = the many internal builds we test on dev/qa; gamma = the one build we promote all the way to prod.** The RC is the hand-off point between them.

| Environment | Release maturity |
|---|---|
| **dev** | Beta (internal): newest builds land here first |
| **qa** | Beta (internal): QA tests every beta build |
| **stage** | **Release Candidate (RC)**: the chosen beta, promoted for pre-prod validation |
| **prod** | **Gamma**: the final released build |

**Versioning walk-through (`major.minor.patch.build`).** Say production currently runs **`1.3.0.31`**: that was last cycle's gamma (build 31 of the 1.3.0 line). Starting the next cycle, the release version bumps per SemVer based on what's going in; here a **minor** bump for new features, `1.3.0 → 1.4.0`. The first internal build is **`1.4.0.1`**. Through the sprints, every new beta build increments the build number: **`1.4.0.2`, `1.4.0.3`, … `1.4.0.x`**; all betas, all on dev/qa. When `1.4.0.x` is deemed ready, it's identified as the RC, promoted to stage → prod, and becomes the next **gamma release**. *(The one exception, and it's uncommon: a **release-blocker fix** bumps the **patch**: the 3rd digit: of the RC, not the build number, e.g. `1.4.0.x → 1.4.1.x`. Everything else through the cycle just moves the build number.)*

### Bugs Parking Lot & triage

- A bug found by QA or anyone else is **linked to its originating issue** (when applicable) and **announced in Slack**. The default channel for **all bug reporting and triage** is `#ctdc-test-questions`; **while a Release Candidate is being actively prepared** (Testing Sprint through release), bug reporting and triage move to the standing release channel `#ctdc-software-releases` (`C0CM323N8EL`).
- New bugs are **assigned to the TPM with no priority** and dropped into the **Bugs Parking Lot**.
- The **TPM + co-TPM** review and prioritize, and decide whether to pull a bug into the active sprint. During code freeze, only **release-blocker** bugs may be pulled in.

### Semantic Versioning (semver.org, `x.y.z`)

- **Major (`x`)**: incompatible/breaking change (e.g., removing an operation). `1.2.4 → 2.0.0`.
- **Minor (`y`)**: new functionality, backward-compatible (e.g., a new feature). `1.2.4 → 1.3.0`.
- **Patch (`z`)**: backward-compatible bug fix. `1.2.4 → 1.2.5`. Release-blocker fixes bump the patch (`z+1`).
- **Build (the fourth number)**: the Jenkins build counter. It goes up on every build and never marks a release on its own.

**Version rules for every microservice:**

1. **Each quarterly release opens the next minor line.** Right after a release ships, `develop` builds move to `x.(y+1).0`. Example: after `1.3.0` ships, the first `develop` build is `1.4.0.1`, and every later build moves only the build number (`1.4.0.2`, `1.4.0.3`, and so on). This holds even for a release that turns out to carry only fixes: SemVer allows a minor release to include fixes.
2. **Patch numbers on a released line are reserved.** Development builds never use them. They belong only to release-blocker fixes on the Release Candidate and to hotfixes on Production.
3. **Every Production deployment changes at least the patch number** of each microservice it changes. A build-number-only bump never goes to Production, because the build number cannot tell anyone that Production changed.
4. **A microservice that a release does not change keeps its version.** It is still listed in the Deployment Package and in the release notes Build Details.

*Why these rules exist*: in August 2026 ICDC's Frontend `4.3.1` line was already in use by `develop` builds, so an ICDC security hotfix shipped as Frontend `4.3.0.530` and Backend `14.15.1.4`, build-number-only bumps that could not be told apart from the release they patched. CTDC and ICDC keep these rules in lockstep so the same collision cannot happen in either project.

---

## 🎟️ Release Tickets (created from spec each release)

Four Jira tickets recur every release. The TPM creates them from the spec in [`release-ticket-templates.md`](../jira-templates/release-ticket-templates.md), which holds their fields, bodies, and creation steps; there are no Jira clone-source tickets. ICDC uses the same model.

| Purpose | Type | Summary pattern | Parent / Epic | Default assignee | Blocks |
|---|---|---|---|---|---|
| **Final Design QA** | Epic | `Final Design QA: <YYYY> Q<N> Release Candidate` | standalone epic | TPM (`kuffelgr`) | none |
| **Deployment Package** | Task | `Identify the <YYYY> Q<N> release candidate Deployment Package` | Fiscal-year release epic (FY27: **CTDC-2295**) | Tech Lead (`tesfatsionnh`) | Stage and Prod deployment |
| **Stage deployment** | Task | `Deploy <YYYY> Q<N> software release candidate to Stage` | Fiscal-year release epic (FY27: **CTDC-2295**) | DevOps (`nguca`) | Prod deployment |
| **Prod deployment** | Task | `Deploy <YYYY> Q<N> software release candidate to Production` | Fiscal-year release epic (FY27: **CTDC-2295**) | DevOps (`nguca`) | none |

Live Q4 2026 examples: CTDC-2130 (Final Design QA), CTDC-2128 (Stage), CTDC-2129 (Prod). The Deployment Package task was added after that release.

---

## 📆 Milestones & Freeze Calendar

Four scheduled milestones. The Roadmap deck sets dates; the Charter sets the minimum durations.

| Milestone | Relative timing | Definition | QA duration (Charter minimum) |
|---|---|---|---|
| **Feature Freeze** | Start of the Testing Sprint (~T-3 wks) | All user stories complete; **no new feature work**. Bugs may still be reported/triaged. Opens the bug-fix window. | Initial RC testing **≥ 5 business days** |
| **Code Freeze** | ~T-2 wks | **Entire codebase frozen.** Clean RC build to QA; only release-blocker fixes allowed after. | Full regression on QA **≥ 3–5 business days** |
| **Stage Deployment** | ~T-1 wk | RC promoted to Stage after QA regression passes. Final Design QA must be complete by now. | Full regression on Stage **≥ 2 business days** |
| **Release (Gamma)** | T-0 | QA signs off; deploy to production. Remaining low bugs are "acceptable." | n/a |

> **The release date floats.** Any **release-blocker fix resets the QA clock**: an additional **3–5 business days** of full regression on the new build, pushing the release date out. Communicate slips in the release channel.

**Feature Freeze vs. Code Freeze: plainly:** Feature Freeze = "stop adding *features*" (scope locked, bugs still fixable). Code Freeze = "stop changing *anything*" (features *and* bugs closed; only regression + release-blocker fixes after). Roadmap effort bars (Q3 2026 example): ~10 days Feature→Code, ~5 + ~5 days after.

---

## 🧩 Scope: What Ships in a Release

Not every component bumps every release; the dashboard **Release Info** tab records the exact version matrix.

| Component | Repo (default branch) | Notes |
|---|---|---|
| **Front-End (FE)** | `CBIIT/crdc-ctdc-ui` (`main`) | React/Bento app; `x.y.z`, blocker fixes bump patch (`z+1`) |
| **Back-End (BE)** | `CBIIT/crdc-ctdc-backend` (`master`) | GraphQL API layer |
| **File Service** | `CBIIT/crdc-ctdc-files` | Pre-signed URL file delivery; controlled-access downloads are authorized with the user's RAS Passport, and the CRDC Data Commons Framework (DCF) issues the pre-signed URL (since 1.2.0.5) |
| **Auth** | `CBIIT/crdc-ctdc-authn` | NIH Researcher Auth Service (RAS) login at IAL2, sessions, and RAS Passport handling (since 1.2.0.4; replaced the eRA Commons login) |
| **Interoperation** | `CBIIT/crdc-ctdc-interoperation` (`main`) | Cross-commons interoperation service |
| **DMN Core** | `CBIIT/Data-Model-Navigator` (`main`) | Data Model Navigator (embedded); shared Bento component |
| **DMN Standalone** | *(confirm: likely the same `Data-Model-Navigator` repo, standalone build)* | Data Model Navigator (standalone) |
| **OpenSearch DB backup** | *(internal)* | Snapshot version when a restore is required (also the rollback point) |

**Release Info tab fields:** Expected Production Release Date · Build Date · Release Package Number · FE/BE/File Service/Auth/Interoperation versions · OpenSearch backup version · DMN Standalone · DMN Core · Release Blockers Identified · Regression Test Status on QA.

**Where release notes live:** the release's Fix Version is the scope of the notes, titled and tagged by release name (`CTDC <YYYY> Q<N> Software Release`, `release-<yyyy>-q<n>`), not by Frontend version, and published to GitHub at **`https://github.com/CBIIT/crdc-ctdc-starter-kit/releases`**, written from the [Release Notes Template](./release-notes-template.md).

---

## 👥 Roles, Swimlanes & RACI

Two swimlane lenses: **Execution** (dashboard) = Engineering · QA · Management · DevOps · UI-UX; **Planning** (roadmap) = FE · BE · DevOps · QA · Data. Same ESI team.

| Execution swimlane | Role | Current holder(s) | Owns |
|---|---|---|---|
| **Engineering** | Technical Lead + engineers | Nahom Tesfatsion (tech lead, FE), Yizhen Chen (tech lead consultant, part time), Adam Davenport (BE/Jenkins), Eric Miller (BE) | RC build, code review, blocker fixes, tags, final merges |
| **QA** | QA Lead | Valentina Epishina | Katalon + manual smoke/regression at each tier; promotion sign-off |
| **Management** | TPM + co-TPM | Gina Kuffel (TPM), Stephanie Singleton (co-TPM) | Authorization gate, bug triage, release notes, all announcements |
| **DevOps** | DevOps Lead | Charles Ngu | CloudOne/ServiceNow scheduling, stage/prod deploys, infra + monitoring |
| **UI-UX** | Designer | Hannah Stogsdill | Final Design QA (incl. 508), filing design bugs |
| **Data** *(roadmap lane)* | Data engineer | Patrick Breads | Feature-side data work; **data *releases* tracked separately** |

**The promotion gate (repeats at every tier):**

> **QA verifies → TPM authorizes → DevOps deploys.**

The TPM is the single authorization pivot; no untested build jumps a tier.

---

## 🗂️ Artifacts & Sources of Truth

| Artifact | Where | Role |
|---|---|---|
| **Team Charter** | SharePoint (Build, Deploy & Release Process) | The rules (top authority) |
| **This playbook** | `workflows/software-release-playbook.md` | The runbook (process) |
| **Release ticket templates** | `jira-templates/release-ticket-templates.md` | Clone-source spec for the recurring release tickets |
| **Release notes template** | `workflows/release-notes-template.md` | Scope derivation, structure, and style for the GitHub release notes |
| **Release Roadmap deck** | `.pptx`, produced at kickoff | The **schedule**: freeze dates + sprint plan |
| **Release Dashboard** | Cloned per release from `CTDC_Release_Dashboard_MASTER.xlsx` | The per-release **instrument** |
| **Release channel** | `#ctdc-software-releases` (`C0CM323N8EL`) | Standing channel for every release and hot fix: RC coordination, build announcements, and **bug reporting/triage while a RC is being prepared** |
| **Security channel** | `#ctdc-security` (`C0ATZPERNJU`) | Invicti and Twistlock scan intake, triage, and dispositions |
| **Bug intake channel** | `#ctdc-test-questions` | **Default channel for all bug reporting and triage** (except during RC preparation) |
| **Final Design QA epic** | Jira, one per RC (example: **CTDC-2130**) | Design + 508 findings; discrepancies filed as linked bugs |
| **CTDC operational skill** | `SKILL.md` | Umbrella SOP: JQL, deck standards, roster, Slack |
| **Release Tagging Hygiene Checklist** | `SKILL.md` Section 13 | Pre-announce Fix Version and Developer-field verification, with JQL |
| **Release scope query** | `SKILL.md` Section 4 | One Fix Version per release: the full scope |
| **`versions.yaml`** | CTDC's deployment repository, at the deployed package's tag | The exact version of every microservice in a Deployment Package |
| **Demo deck / Slack announce** | `SKILL.md` Section 11–12 / Section 14 | Demo Day deck + prod announcement format |

---

## 🌐 Environments & Promotion Ladder

One linear ladder, no skips: `dev → qa → stage → prod`.

| Env | URL | Maturity | Role |
|---|---|---|---|
| **Dev** | `https://clinical-dev.datacommons.cancer.gov` | **Beta** | Engineering integration; newest beta builds land first |
| **QA** | `https://clinical-qa.datacommons.cancer.gov` | **Beta** | Katalon + manual regression on every beta; first sign-off |
| **Stage** | `https://clinical-stage.datacommons.cancer.gov` | **Release Candidate (RC)** | The chosen beta, promoted for pre-prod validation; go/no-go rehearsal |
| **Prod** | `https://clinical.datacommons.cancer.gov` | **Gamma** | Public release (final build) |

---

## 🌿 Versioning & Branching (Gitflow)

- **Feature work:** each feature in its own branch off `develop`; PR merges it back → Jira issue to *Ready for Review* (Tech Lead) → merge on approval.
- **Weekly build:** Tech Lead reviews all *Ready for Review* issues, stamps the release's Fix Version, forks `develop` into a dockerized build, deploys to QA, moves issues to *Ready for QA Testing* (QA Lead) once each records its Service Build Version and GitHub Release Tag.
- **Release Candidate:** cut from `develop` after Feature Freeze; stabilized on the RC branch.
- **Blocker fixes:** new branch from the most recent released-version branch, named `x.y.(z+1)`; PR → new build → QA. **Resets the QA clock.**
- **Close-out merge:** RC merged into **`main`** and tagged with the version; also merged back into **`develop`**; the release branch is deleted.
- **Next cycle:** right after the close-out merge, `develop` moves to the next minor line, `x.(y+1).0` (see Semantic Versioning).
- **Build naming:** `major.minor.patch.jenkins-build-number` (e.g., 1.0.0.285).

---

## 💬 Communication Channels

| Channel | Workspace | Purpose |
|---|---|---|
| `#ctdc-software-releases` (`C0CM323N8EL`) | CTDC Slack | **Standing release channel** for every software release and hot fix (renamed from `#cmb-v6-software-release` on 2026-11-30, so the CMB v6 release history starts the channel): build announcements, release tags, QA regression/promotion posts, slip notices, and **all bug reporting/triage while the RC is being prepared**. Each release starts with a kickoff post naming its Fix Version. |
| `#ctdc-security` (`C0ATZPERNJU`) | CTDC Slack | **Security channel**: Invicti and Twistlock scan intake posts, triage, dispositions, and NCI Security follow-ups. Fixes ship through the release channel. |
| `#ctdc-test-questions` | CTDC Slack | **Default channel for all bug reporting and triage**: used except when a Release Candidate is actively being prepared |
| `#ctdc-discussions` (`CQ4ABNA4T`) | CTDC Slack | Team-wide news; backup of major posts |
| `#tech_channel` | **NCI CRDC** workspace | **External** production release announcement |

---

## 🔁 The Release Lifecycle (Phases)

### Phase 0: Planning & Kickoff *(TPM)* · around Feature Freeze
1. Produce/update the **Release Roadmap deck** (four milestone dates + sprint plan).
2. Post the release kickoff in `#ctdc-software-releases` (`C0CM323N8EL`), naming the release's Fix Version.
3. Clone a fresh Release Dashboard from the master; fill **Release Info**.
4. Create the **Final Design QA epic** (model CTDC-2130) with the 508 column.
5. Create the release's Jira Fix Version, `CTDC <YYYY> Q<N> Software Release`, with no dates.
6. Confirm scope via the release Fix Version query (SKILL.md Section 4).

**Gate → Phase 1: FEATURE FREEZE**: all user stories complete; no new feature work.

### Phase 1: Stabilize the Release Candidate *(Engineering)* · Feature Freeze → Code Freeze
1. Fork `develop` → **RC branch**.
2. **Document OpenSearch requirements** (record the snapshot version = rollback point).
3. Work the bug-fix window (~10 days): triaged bugs, reopened bugs, blockers. Each blocker build gets its own `z+1` patch.
4. Move build PRs' issues to *Ready for QA Testing* with their Ready for QA values recorded (see *What a ticket records at Ready for QA Testing*), assign the QA Lead.
5. Provide the RC build to QA; **announce in the release channel**.

**Gate → Phase 2: CODE FREEZE**: codebase frozen; clean RC to QA.

### Phase 2: QA on the QA Environment *(QA)* · ≥ 3–5 business days
1. Verify metadata against the Release Info tab.
2. Manual **smoke test**.
3. **Katalon** automated full regression; results to SharePoint.
4. Post to the release channel that **regression has started**.
5. Manual regression; report to SharePoint. Failures → issue to *Reopened* → developer.
6. Post to verify the RC can promote to Stage.

**Gate → Phase 4:** QA's written promote-to-Stage verification to Tech Lead **and** TPM.

### Phase 3: Final Design QA *(UI-UX)*: parallel with Phase 2, **complete before Stage**
1. Conduct Final Design QA on the QA environment.
2. Check design fidelity **and 508 compliance** on every new feature/page.
3. File each discrepancy as a **bug linked to the Final Design QA epic** (CTDC-2130 pattern), grouped by page/feature; announce in the release channel.
4. Notify the TPM when complete.

**Gate → promotion:** any design/508 **release blocker** returns to the Phase 1 blocker loop.

### Phase 4: Authorize & Deploy to Stage *(TPM → DevOps)* · Stage Deployment milestone
1. **TPM:** review Final Design QA + regression report; confirm no open blockers.
2. **TPM:** on QA's verification, **notify DevOps** to deploy to Stage.
3. **DevOps (pre-scheduled):** ServiceNow ticket + Outlook invite for the **CloudOne** Stage window (CTDC-2128).
4. **DevOps:** deploy to Stage; run Environment/Logging/Alert checks; notify TPM.

### Phase 5: QA on Stage *(QA)* · ≥ 2 business days
1. Verify build accuracy on Stage.
2. Manual smoke → **Katalon** regression → manual regression; all to SharePoint.

**Gate → Phase 6 (GO/NO-GO):** QA's written promote-to-Prod verification (as a Gamma build) to Tech Lead **and** TPM.

### Phase 6: Authorize & Deploy to Production (Gamma) *(TPM → DevOps)* · Release milestone
1. **TPM:** on QA's verification, **notify DevOps** to deploy to Production.
2. **DevOps (pre-scheduled):** ServiceNow ticket + Outlook invite for the CloudOne Prod window (CTDC-2129).
3. **DevOps:** deploy to Production; notify TPM.

### Phase 7: QA on Production *(QA)*
1. Verify the deployment; manual smoke → **Katalon** regression → manual regression.
2. Post to the release channel that **production is stable**.

**Gate → Phase 8:** QA Lead confirms prod stable. *(If not → Rollback & Recovery.)*

### Phase 8: Close-Out *(Engineering + TPM)*: the "Definition of Done"
1. **Engineering:** create the **GitHub tag** for the Release Notes.
2. **Engineering:** merge the RC into **`main`** (tagged) **and `develop`**; **delete the release branch**.
3. **Engineering:** OpenSearch restore **only if required**; verify data alignment.
4. **TPM:** mark the release's **Fix Version Released** in Jira; generate + publish **release notes** to GitHub from the [Release Notes Template](./release-notes-template.md).
5. **TPM:** regenerate the **[UI Property Map](../ui-property-map/README.md)** for the released frontend and backend versions (`tools/ui-property-map/`), fix any rows it flags, and commit the CSV.
6. **TPM:** run the **Release Tagging Hygiene Checklist** (SKILL.md Section 13). **Verify before you count**: script tallies over raw Jira JSON, `resolutiondate` as the authoritative completion signal.
7. **TPM:** courtesy email to the full leadership list; **FNL:** Todd Pihl, John Otridge, Mark Jensen; **CBIIT:** Erika Kim, Tanja Davidsen, Esmeralda Casas-Silva (Emi, CTDC Federal Lead).
8. **TPM:** production announcement in the NCI CRDC `#tech_channel` (SKILL.md Section 14).
9. **TPM:** engage the **CRDC communications team**.

**Definition of Done:** all user-story requirements implemented + tested; all Design QA addressed or deprioritized to backlog; RC tagged on `main`, deployed to Stage + Prod, merged back to `develop`, release branch deleted.

### Phase 9: Retrospective *(Whole team)*
1. Retro in **Liked · Lacked · Learned** (10-min silent brainstorm; confirm the retrotool.io board URL with the TPM).
2. Resolve any tagging gaps from Phase 8 (back-fill vs. process fix; never paper over: SKILL.md Section 13c).
3. Capture a **lessons-learned** entry.

---

## 🚦 Go/No-Go Criteria (Stage → Prod / Gamma)

**Go** requires all of:
- ✅ Katalon + manual regression **passed on Stage** (results in SharePoint).
- ✅ **Zero open release-blocker bugs** (incl. Final Design QA / 508).
- ✅ Release Info version matrix **matches** what is deployed on Stage.
- ✅ DevOps Environment/Logging/Alert checks **green** on Stage.
- ✅ QA's written promote-to-Prod verification to Tech Lead **and** TPM.
- ✅ CloudOne production window scheduled (ServiceNow + Outlook).

**Decision owner:** TPM with the Technical Lead. Record the decision in the dashboard Notes + release channel. Unresolved blockers **move the date** (+3–5 days); they are not waived.

---

## 🔥 Hot Fixes *(post-release path)*

A hotfix bypasses the normal cycle to patch **production** fast.

- Technical Lead designates a **`hotfix_branch`** based on **`main`** (not `develop`).
- **Version**: each microservice the hotfix changes takes the next patch number of the version **running in Production**: `x.y.z` becomes `x.y.(z+1)`. Microservices the hotfix does not change keep their versions. Example: with a microservice at `1.3.0.31` in Production, its hotfix ships as `1.3.1.<build>`.
- **Never ship a hotfix by bumping only the build number.** A build-only bump hides the change: the version page and the Build Details cannot tell the hotfix apart from the release it patched.
- **Jira Fix Version**: the TPM creates one Fix Version for the hot fix release, `CTDC <YYYY> Q<N> Hot Fix` (add ` 2` for a second hotfix in the same quarter), and the hotfix tickets are stamped with it, not with the next scheduled release's Fix Version.
- On completion, merge into **both `main` and `develop`**; tag `main` with `x.y.(z+1)`. `develop` stays on its own minor line, so the merge does not change its version.
- DevOps deploys up the ladder (fast-tracked) with QA smoke verification.
- **Release notes**: a hot fix release gets its own GitHub release notes from the Release Notes Template (`workflows/release-notes-template.md`), titled `CTDC <YYYY> Q<N> Hot Fix` and tagged `release-<yyyy>-q<n>-hotfix`, published before the next scheduled release's notes.
- A hotfix is **not** a rollback: it rolls the fix *forward*. Use Rollback & Recovery only when a bad deploy must be reverted.

---

## ↩️ Rollback & Recovery *(DRAFT: needs team validation)*

> The dashboard is forward-only; no rollback is documented. This is a proposed default. **Confirm every specific with Engineering + DevOps before finalizing.**

**Trigger:** prod smoke/regression failure or a Sev-1 defect post-Gamma.
**Decision owner:** TPM with the Technical Lead; announced in the release channel.
**Mechanism (proposed):**
1. App components are versioned Docker containers via CloudOne → **redeploy the previous known-good version** per component (targeted, not necessarily whole-release).
2. **OpenSearch:** restore the pre-release snapshot recorded in Phase 1; verify data alignment.
3. Confirm Redis, containers, Sumologic, and New Relic green on the restored version.

**Comms:** TPM posts cause + action to the release channel; notifies CBIIT leadership.
**Post-mortem:** a lessons-learned entry is mandatory.
*Open questions: (a) per-component revert vs. whole-release only? (b) acceptable prod recovery-time target? (c) who may deploy outside a CloudOne window?*

---

## 🩺 DevOps Environment Checklist (Stage + Prod)

**Cloud One:** ServiceNow ticket + Outlook invite for the **Stage** window (CTDC-2128) and **Prod** window (CTDC-2129).
**Environment:** Redis listening on endpoint · BE/FE/auth/files containers running on Docker · OpenSearch connection strings set.
**Logging:** Sumologic collectors active · correct categories per collector.
**Alerts (New Relic):** CTDC hosts present · apps in APM · synthetics (URL) monitors · alert policies + notification channels · required dashboards.

---

## 🕐 T-Minus Timeline (relative)

| When | Milestone / activity | Owner |
|---|---|---|
| **T-3 wks** | **Feature Freeze** (Testing Sprint starts). Roadmap, release kickoff post, dashboard, Final Design QA epic, scope. | TPM |
| **T-3 → T-2 wks** | RC branch; ~10-day bug-fix window; OpenSearch snapshot; RC to QA. | Engineering |
| **T-2 wks** | **Code Freeze.** RC to QA; Katalon + manual regression begins (≥3–5 days). Final Design QA in parallel. | Eng / QA / UI-UX |
| **T-1 wk** | **Stage Deployment.** QA regression on Stage (≥2 days); go/no-go rehearsal. | DevOps / QA |
| **T-0** | **Release (Gamma).** Prod deploy; regression; tag; merge; Fix Version marked Released in Jira; release notes; comms. | All |
| **T+** | Retro (Liked·Lacked·Learned); lessons-learned; tagging back-fill. | Whole team |

> **+3–5-day blocker reset:** any release-blocker fix restarts the QA regression clock and pushes T-0.

---

## 🧼 Master Dashboard Hygiene (when cloning per release)

- **No hidden sheets: ever.** Verify:
  ```bash
  python3 -c "from openpyxl import load_workbook; wb=load_workbook('DASHBOARD.xlsx'); \
  bad=[ws.title for ws in wb.worksheets if ws.sheet_state!='visible']; \
  print('HIDDEN SHEETS:', bad or 'none; clean')"
  ```
- **No project cross-contamination** (scrub carried-over ICDC tickets/Figma/names).
- **Blank all values, keep all structure.**
- **Verify hyperlinks resolve** (no `http://https:/...`).
- **Consistent tab labels** (A1 title matches tab).
- **Clean step numbering** (no duplicates within a swimlane).

---

## 📖 Glossary

- **Beta release:** any internal build pushed to **dev** then **qa** for testing. The team ships betas continuously ("perpetual beta"); each increments the build number (4th digit) and never leaves dev/qa. All internal releases are beta releases.
- **Internal release:** synonym for a beta build; named `major.minor.patch.jenkins-build-number`.
- **Release Candidate (RC):** the single beta build designated for release after Feature + Code Freeze; the one promoted from qa up to stage → prod. Stabilized on the RC branch.
- **Gamma release:** the RC after it passes all verification and reaches **prod**: the final, stable, public build. (Beta = the many internal builds; Gamma = the one that ships.)
- **Feature Freeze:** all user stories complete; no new feature work; bugs still fixable. Opens the bug-fix window (Testing Sprint start).
- **Code Freeze:** entire codebase frozen; only release-blocker fixes after.
- **Testing Sprint:** the last sprint of the release cycle, when feature freeze is issued and QA rigorously evaluates the RC.
- **Stage Deployment:** promotion of the RC to Stage for pre-prod validation.
- **Release blocker:** a major/critical/blocker defect that stops promotion; incurs the +3–5-day QA reset.
- **Bugs Parking Lot:** the unprioritized Jira holding area for new bugs, triaged by TPM + co-TPM.
- **Hot Fix:** a post-release production patch off `main` via `hotfix_branch`, tagged `x.y.(z+1)`.
- **Katalon:** the automated regression test suite; results archived in SharePoint.
- **Fix Version:** the Jira field mapping issues to the Production release that carried them; one per release (`CTDC <YYYY> Q<N> Software Release` or `CTDC <YYYY> Q<N> Hot Fix`), never per microservice or per build.
- **508 Compliance:** U.S. Section 508 federal accessibility law; checked in Final Design QA every release.
- **CloudOne:** the deploy team engaged via ServiceNow ticket + scheduled window for Stage/Prod.
- **SemVer (`x.y.z`):** major (breaking) · minor (compatible feature) · patch (compatible fix).
- **FAIR:** Findable, Accessible, Interoperable, Reusable; the data principles CTDC serves.

---

## 🗒️ Change Log / Lessons Learned

| Date | Change | Author |
|---|---|---|
| v1 | Initial playbook from the 2026 Q4 Release Dashboard, CTDC-2130, SKILL.md Section 4/Section 11–13/Section 14. | Gina Kuffel |
| v2 | Integrated the Q3 2026 Release Roadmap deck: Feature Freeze milestone, freeze calendar, T-minus timeline, blocker-slip rule, 3-week sprint cadence, Data Team lane; Command Center context (ESI/CBIIT, board 641, SKILL umbrella, Docker/MCP, verify-before-count, Liked·Lacked·Learned). | Gina Kuffel |
| v3 | Integrated the Team Charter (Build, Deploy & Release Process v4.1.0): new Jira Mechanics section (live-verified workflow states, fix_version/internal-release model, version-merge for release notes, Bugs Parking Lot, SemVer); Katalon in QA phases; Hot Fixes section; Testing Sprint concept + Charter durations; Definition of Done in close-out; `#ctdc-test-questions` intake channel. | Gina Kuffel |
| v4 | Added the **Beta → Release Candidate → Gamma** release-maturity model: explicit explainer + env-maturity mapping (dev/qa = beta, stage = RC, prod = gamma) + `1.3.0.31 → 1.4.0.x` versioning walk-through; glossary Beta-release entry. | Gina Kuffel |
| v5 | Confirmed facts: board **641** (1137 retired); no BA; bug triage is **TPM + co-TPM (Steph Singleton)**; release notes at `crdc-ctdc-starter-kit/releases`; FE repo = `crdc-ctdc-ui` (`main`), Interoperation = `crdc-ctdc-interoperation` (`main`), DMN Core = `Data-Model-Navigator` (`main`); full courtesy-email list confirmed (FNL: Todd Pihl, John Otridge, Mark Jensen · CBIIT: Erika Kim, Tanja Davidsen, Esmeralda Casas-Silva). | Gina Kuffel |
| v6 | Added **Canonical Release Tickets** section (clone-each-release reference for CTDC-2130 Final Design QA epic, CTDC-2128 Stage deploy, CTDC-2129 Prod deploy), captured live from Jira: types, summary patterns, standing parent epic CTDC-2007, default assignees, and description templates. | Gina Kuffel |
| v7 | Created dedicated Jira **template tickets** (CTDC-2135 Final Design QA epic, CTDC-2136 Stage deploy, CTDC-2137 Prod deploy: labeled `template`, deploy tasks under CTDC-2007) and reformatted the live Q4 tickets (2128/2129/2130) to the house style; canonical table now points at the templates and links the `release-ticket-templates.md` spec. | Gina Kuffel |
| v8 | Dropped the Jira clone-source tickets (CTDC-2135/2136/2137 no longer exist): the **Release Tickets** section now points to `release-ticket-templates.md` (v6), from which the TPM creates each release's tickets, matching ICDC. Added the **Deployment Package** task, which blocks both deployment tasks. Removed the duplicated, outdated deploy-task body that predated the v3 Tracking table. | Gina Kuffel |
| v9 | Release tickets now sit under one standing release epic per federal fiscal year (FY27: CTDC-2295), matching ICDC; the permanent epic CTDC-2007 is closed. | Gina Kuffel |
| v10 | Scope table updated for the RAS release (v1.5.0): Auth is now NIH RAS login (no longer Fence-brokered OAuth2), and File Service authorizes controlled-access downloads with the RAS Passport through DCF. Added the Release Notes Template (`workflows/release-notes-template.md`) and linked it from Scope, Artifacts, and Phase 8. | Gina Kuffel |
| v11 (2026-11-24) | Version rules added to Semantic Versioning (kept in lockstep with ICDC playbook v2): each quarterly release opens the next minor line on `develop`; patch numbers on a released line are reserved for release-blocker fixes and hotfixes; every Production deployment changes at least the patch; unchanged microservices keep their version. Hot Fixes now covers per-microservice patch numbering, no build-only bumps, a `fix_version` per hotfix version, and release notes for every hotfix release. Gitflow gains the next-cycle step. Lesson learned from ICDC's August 2026 hotfix, which shipped as build-only bumps. | Gina Kuffel |
| v12 (2026-11-24) | One Jira Fix Version per Production release (`CTDC <YYYY> Q<N>`, `CTDC <YYYY> Q<N> Hotfix`), created by the TPM in Phase 0 and marked Released at close-out; replaces per-component and per-build `fix_version`s and the version merge. Microservice versions live in git tags, the version page, and the deployment package's `versions.yaml`; the Deployment Package Number is not a Jira version. Jira Mechanics, Artifacts, Gitflow, Phase 0, Phase 8, T-minus, Hot Fixes, and Glossary updated. Kept in lockstep with ICDC playbook v3. | Gina Kuffel |
| v12.1 (2026-11-24) | GitHub release notes titled and tagged by release name (`CTDC <YYYY> Q<N>`, `release-<yyyy>-q<n>`; hotfix releases `CTDC <YYYY> Q<N> Hotfix`, `release-<yyyy>-q<n>-hotfix`) instead of by Frontend version. Kept in lockstep with ICDC playbook v3.1. | Gina Kuffel |
| v12.2 (2026-11-30) | Fix Version names gain `Software Release` (`CTDC <YYYY> Q<N> Software Release`) and hot fix releases are named `CTDC <YYYY> Q<N> Hot Fix` (was `Hotfix`), matching ICDC; a hot fix always increments the patch number. | Gina Kuffel |
| v12.3 (2026-11-30) | New *What a ticket records at Ready for QA Testing*: Service Build Version and GitHub Release Tag on every code ticket, plus OpenSearch Snapshot and Memgraph Backup; QA checks the tag's `versions.yaml` covers the ticket's builds before testing; kept in lockstep with ICDC playbook v3.3. | Gina Kuffel |
| v12.4 (2026-11-30) | Standing Slack channels replace per-release channels, kept in lockstep with ICDC: `#ctdc-software-releases` for every release and hot fix, `#ctdc-security` for scan intake and triage; Phase 0 posts a release kickoff instead of creating a channel. | Gina Kuffel |
| v12.5 (2026-11-30) | `#ctdc-software-releases` is now the renamed `#cmb-v6-software-release` channel (`C0CM323N8EL`); the empty channel created earlier the same day was archived. | Gina Kuffel |
| v12.6 (2026-12-18) | Close-out gains a step to regenerate the UI Property Map for the released versions. | Gina Kuffel |
