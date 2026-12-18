# 👋 Getting Started on CTDC

A first-week guide for anyone joining the CTDC team: engineers, QA, DevOps, Data Concierges, designers, and TPMs. It points to where things are rather than repeating them, so it stays short and stays true.

---

## 1. Understand what CTDC is

Read these first, in this order:

1. [`architecture/domain-context.md`](./architecture/domain-context.md): what CTDC is, its repositories and tiers, and the three ways data moves through it.
2. [`GLOSSARY.md`](./GLOSSARY.md): the acronyms and terms you will hear in standup.
3. The public site, `https://clinical.datacommons.cancer.gov`: click through Studies, Explore, a Study Detail page, and a Participant Detail page. [`ui-property-map/`](./ui-property-map/) tells you where every value on those pages comes from.

Then, depending on your role:

| Role | Read next |
|---|---|
| Engineer (frontend, backend) | [`workflows/software-release-playbook.md`](./workflows/software-release-playbook.md), then the `CBIIT/crdc-ctdc-starter-kit` README |
| QA | [`workflows/software-release-playbook.md`](./workflows/software-release-playbook.md) (tiers, sign-off, Final Design QA) and [`jira-templates/bug-template.md`](./jira-templates/bug-template.md) (what a bug report needs; the TPMs create the ticket) |
| DevOps | [`architecture/data-pipeline.md`](./architecture/data-pipeline.md), [`jira-templates/devops-task-template.md`](./jira-templates/devops-task-template.md), [`workflows/software-release-playbook.md`](./workflows/software-release-playbook.md), and [`workflows/invicti-monthly-scan-sop.md`](./workflows/invicti-monthly-scan-sop.md) |
| Data Concierge or data engineer | [`workflows/data-submission-workflow.md`](./workflows/data-submission-workflow.md), [`architecture/data-pipeline.md`](./architecture/data-pipeline.md), then [`data-model-ecosystem/tutorial.md`](./data-model-ecosystem/tutorial.md) and the data management templates in [`jira-templates/`](./jira-templates/) |
| Designer | [`jira-templates/design-task-template.md`](./jira-templates/design-task-template.md) and [`jira-templates/user-story-template.md`](./jira-templates/user-story-template.md) |
| TPM | [`jira-templates/README.md`](./jira-templates/README.md), [`workflows/README.md`](./workflows/README.md), and [`jira-templates/USING-WITH-CLAUDE.md`](./jira-templates/USING-WITH-CLAUDE.md) |

---

## 2. Get access

Ask your TPM how to request each one, and start in week one: some take a while to come through.

- [ ] **Jira** at `https://tracker.nci.nih.gov`, project `CTDC` (every role)
- [ ] **Slack** channels in Section 4 (every role)
- [ ] **GitHub** `CBIIT` organization, with access to the CTDC repositories (engineers, DevOps, data engineers, TPMs)
- [ ] **AWS** accounts for the CTDC and CRDC buckets (DevOps and data engineers)
- [ ] **CRDC Submission Portal** (Data Concierges and data engineers)
- [ ] **Figma**, the shared CTDC workspace (designers, TPMs)
- [ ] **A test account** for signing in to the CTDC site, so you can test controlled-access downloads on lower tiers (QA, engineers)

---

## 3. Know who does what

The team roster, with Jira usernames and Slack IDs, is in [`claude/SKILL.md`](./claude/SKILL.md) Section 8. Release roles (who builds, who signs off, who deploys) are in the [Software Release Playbook](./workflows/software-release-playbook.md). In short:

* *TPMs (Gina Kuffel, Stephanie Singleton)*: run sprints, create and triage every Jira ticket, own releases and NCI Security communications
* *Tech lead*: technical direction, triage of bugs and security findings, assigns engineering work
* *Engineers*: build features and fixes, one pull request per ticket
* *QA*: tests every build on QA and Stage and signs off promotions
* *DevOps*: infrastructure, ServiceNow change requests, Stage and Prod deployments
* *Data Concierge*: guides each study submission from request to release and owns its CDE Request Workbook
* *Data engineer*: runs data loads and graph queries

---

## 4. Know where conversations happen

| Channel | Use it for |
|---|---|
| `#ctdc-discussions` | Team-wide announcements, sprint and release posts |
| `#ctdc-dev` | Engineering discussion |
| `#ctdc-software-releases` | Every software release and hot fix: builds, QA sign-off, Stage and Prod deployments |
| `#ctdc-security` | Invicti and Twistlock scan intake, triage, and dispositions |

---

## 5. Know the rhythm

| Cadence | What happens | Where it is written down |
|---|---|---|
| Every 3 weeks | Sprint: planning, Backlog Refinement, Sprint Review, Retro (Liked · Lacked · Learned) | [`workflows/backlog-refinement-summary-workflow.md`](./workflows/backlog-refinement-summary-workflow.md), [`workflows/post-meeting-sprint-recap-workflow.md`](./workflows/post-meeting-sprint-recap-workflow.md) |
| Quarterly | Software release, Dev → QA → Stage → Prod | [`workflows/software-release-playbook.md`](./workflows/software-release-playbook.md) |
| Monthly | Invicti security scan and remediation | [`workflows/invicti-monthly-scan-sop.md`](./workflows/invicti-monthly-scan-sop.md) |
| Per study submission | Modeling, validation, indexing, and loading | [`workflows/data-submission-workflow.md`](./workflows/data-submission-workflow.md) |

Data releases and software releases are separate tracks: new study data reaching the site is not a software release. [`workflows/data-releases-vs-software-releases.md`](./workflows/data-releases-vs-software-releases.md) explains why.

---

## 6. Know the house rules

* *Every change follows Dev → QA → Stage → Prod.* Nothing skips a tier.
* *Only the TPMs create Jira tickets*: Gina Kuffel and Stephanie Singleton. To get a ticket created (a bug, a task, a story), ask one of them, in the channel or directly, with what you saw or need. The templates in [`jira-templates/`](./jira-templates/) show what each ticket will contain, so you know what to include.
* *Story points are decided by the whole team* at Backlog Refinement. Tickets carry no time boxes or estimates.
* *Ticket bodies never cite other ticket keys*: Jira's links panel holds the relationships.
* *No em dashes* in tickets, docs, or messages. Use colons.
* *This repository changes through pull requests*, which run a link check. See [`CONTRIBUTING.md`](./CONTRIBUTING.md).
* *Never put a secret* (password, token, key) in Jira, Slack, or this repository. It is public.
