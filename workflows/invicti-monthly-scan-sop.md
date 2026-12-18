# 🛡️ SOP: Monthly Invicti Security Scan Remediation (CTDC, v1.4, 2026-12-18)

> **Use this SOP every time NCI Security delivers an Invicti Enterprise Detailed Scan Report for a CTDC environment.** It covers intake, reconciliation against the prior month, triage, Jira ticketing, communications, tracking, and verification. The Jira mechanics (two-step create, epic link via `customfield_12350`, Developer field, Jira wiki authoring) are the standard CTDC rules in `claude/SKILL.md` and are not repeated here except where the security workflow adds a rule on top.

> **Companion templates**: [`../jira-templates/invicti-scan-epic-template.md`](../jira-templates/invicti-scan-epic-template.md) (the monthly epic) and [`../jira-templates/invicti-finding-task-template.md`](../jira-templates/invicti-finding-task-template.md) (one task per new finding). The first CTDC cycle is the November 2026 Stage scan (CTDC-2369).

> **Lockstep**: this is the CTDC copy of ICDC's SOP (`CBIIT/icdc-documentation → workflows/invicti-monthly-scan-sop.md`). The version number tracks ICDC's; the two differ only in hosts, roles, channel, cadence, and the disposition register. A process change goes into both.

---

## 1. Why this SOP exists

NCI Security scans CTDC with Invicti Enterprise and expects every finding to be remediated inside a fixed window that depends on severity and on whether the target is public-facing. The window starts when the report is delivered, not when the team gets to it. ICDC learned three ways a monthly cadence goes wrong without a process, and this SOP is built to prevent all three:

1. **Clock reset.** A finding that appears in two consecutive reports is the same finding. If a new epic re-creates it, the new task gets a new due date and the real SLA is silently lost.
2. **Epic sprawl.** Low findings have a 180-day window, so an epic that owns them cannot close for six months. Without a rule for where later findings go, one epic collects every scan.
3. **Perpetual Lows.** Some findings cannot be fixed in code (client-side analytics cookies can never be HttpOnly; Lodash exposes its version by design). Without a disposition path they reappear every month and make the remediation record look worse than it is.

The organizing principle: **the unit of tracking is the finding, not the scan.** The monthly epic is the intake event; the finding task carries the due date and lives until the finding is verified gone or formally dispositioned.

### Cadence

The first CTDC cycle was a Stage scan on 2026-11-24, with the report delivered on 2026-11-30. ICDC's scans run on or about the 20th of each month with reports a few days later; confirm CTDC's regular scan day with NCI Security after the December 2026 report and record it here. Until then:

* A fix meant to be verified by the next report must be on the scanned tier (Stage, Prod) before the next scan date.
* The verification task for each cycle is dated to the expected delivery of the next report (for November 2026: 2026-12-31), not to the scan date.
* If a report has not arrived by the end of the month, ask NCI Security rather than assuming the scan was skipped.

---

## 2. NCI remediation SLA

| Severity | Public-facing | Internally-facing |
|---|---|---|
| Critical | 15 days | 30 days |
| High | 30 days | 60 days |
| Medium | 60 days | 90 days |
| Low | 180 days | 180 days |

Rules the team applies:

* *Clock start*: the **report delivery date**, which is the report generation timestamp printed at the top of page 1 of the Invicti PDF, not the Scan Time.
* *Facing*: `clinical.datacommons.cancer.gov` (Prod) and `clinical-stage.datacommons.cancer.gov` (Stage) are both treated as public-facing: fixes must reach Stage before Prod anyway, so Stage carries the Prod window. Dev and QA are internal.
* *Multiple environments*: when the same finding is observed on more than one environment, the due date follows the most restrictive one.
* *No reset*: a finding first observed in an earlier scan keeps its original due date when it reappears.
* *Display*: every status view shows the due date and days remaining. Inside 14 days is **at risk**; past due is **breached**. Both are flagged without being asked.

### Due date field workaround (CTDC screen scheme)

The Jira `duedate` field is absent from the CTDC Task and Epic edit screens (confirmed 2026-12-18 on CTDC-2369 and CTDC-2371), the same as ICDC. Until a Jira admin adds Due Date to the CTDC screen scheme, the SLA date is carried two ways: in the ticket body's SLA section, and as a label `sla-due-YYYY-MM-DD` on every finding task. JQL for at-risk items is therefore by label, for example `project = CTDC AND labels = invicti-scan AND statusCategory != Done AND labels in (sla-due-2026-12-15)`. When the field is added, backfill `duedate` from the labels and switch the JQL to `duedate <= 14d`.

Worked example (November 2026, Stage report delivered 2026-11-30): Critical due 2026-12-15, Low due 2027-05-29.

---

## 3. Roles

* *TPMs (Gina Kuffel, Stephanie Singleton)*: own intake, reconciliation, ticket creation, NCI Security communications, and the verification task. The verification task is assigned to the TPM running the cycle.
* *ESI tech lead (Nahom Tesfatsion)*: triages root cause and assigns finding tasks to the engineer who owns the affected layer. Epics and tasks are created Unassigned; the tech lead assigns them during triage.
* *Engineers*: fix in Dev, open one PR per ticket, promote through QA, Stage, and Prod via the standard CTDC release pipeline and ServiceNow change requests ([`software-release-playbook.md`](./software-release-playbook.md)).
* *QA (Valentina Epishina)*: verifies the fix on each tier and closes the finding task.
* *NCI Security / ISSO*: delivers the report, adjudicates false-positive and accepted-risk requests, marks dispositions in Invicti.

---

## 4. Monthly workflow

### Step 1: Intake

Read the report PDFs in this order: page 1 (summary card), page 2 (Vulnerability Summary table), then each numbered finding section. Record, per environment:

* Target URL, report delivery date (page 1 header timestamp), Scan Time, Scan Duration, Total Requests, Risk Level
* Counts: Identified, Confirmed, and per severity
* The **vulnerability database date** printed under each version-based finding (this explains why a version that was current last month is flagged this month)
* For each finding: name, severity, method and URL, parameter, CVE if any, identified version and latest version, the remedy text, and whether Invicti marked it Confirmed

Keep the PDFs (they are attached to the epic in Step 4) so next month's diff has a source.

### Step 2: Reconcile against the prior month

Pull every still-open `invicti-scan` task:

```
project = CTDC AND labels = invicti-scan AND statusCategory != Done ORDER BY created ASC
```

Classify every finding in the new report:

* *New*: not present in the prior report for this environment. Gets a task.
* *Carryover*: present in the prior report and still open in Jira. No new task. The task moves under the new epic (Step 4) and is listed by key in the epic's Carryover section.
* *Regression*: present in the new report but its Jira task is Closed. Called out explicitly in the epic and in the Slack post; the closed task is reopened rather than cloned, and a comment records which scan re-observed it and on which environment.
* *Resolved*: present in the prior report, absent from this one. Listed in the epic's Resolved section; used as evidence to close the prior month's verification task.

A finding is "the same finding" when the vulnerability name, the environment, and the affected endpoint match. A new CVE against the same component (for example a Lodash CVE published after last month's upgrade) is a **new** finding, because the remedy is different.

### Step 3: Triage each new finding

Check prior dispositions first (Section 5). A finding NCI Security has already accepted is not re-triaged; if it still appears, the Invicti mark was not applied and the action is to raise it with NCI Security.

For each New finding decide:

* *Severity and environments affected*
* *Root cause*: which layer (nginx, Tomcat, Spring Boot config, React bundle, third-party script, AWS) and which repo
* *Remedy*: the concrete change, and whether a durable control exists that stops the finding class from recurring (see Section 7)
* *Disposition candidate*: whether this is a false positive or a risk to accept rather than a defect to fix. If so, it still gets a task; the task's work is the disposition request.
* *Due date*: delivery date of the report that first observed it, plus the SLA for severity and facing

### Step 4: Create the Jira records

In this order:

1. The **epic**, from the epic template. Two-step create (placeholder, then full body). Labels `invicti-scan`, `security`, `vulnerability-remediation`, plus `prod-environment` and/or `stage-environment`. Left Unassigned at creation. Attach the report PDFs to the epic.
2. One **task per New finding**, from the finding task template. Two-step create with the epic set in `customfield_12350`, then a `PUT /rest/api/2/issue/<KEY>` with the full body, `priority` (Critical or High severity maps to Jira Critical; Medium to Major; Low to Minor), and labels including `sla-due-YYYY-MM-DD`. Leave Assignee and Developer empty at creation; the tech lead fills both during triage.
3. **Move every task still open under the prior epic** to the new one, the prior verification task included: set `customfield_12350` to the new epic key and comment which epic it came from. Then post the closing summary on the prior epic (Shipped with Fix Version, Closed Won't Fix, Moved; format in the epic template) and close it. Only one Invicti epic is open at a time.
4. One **verification task**: summary `Confirm <Month YYYY> findings absent from <next month> Invicti scan`, assigned to the TPM running the cycle, due the expected delivery date of the next report, linked to the epic via `customfield_12350`.
5. Confirm every task under the epic carries its SLA date (body plus `sla-due-YYYY-MM-DD` label) before reporting the epic as built.

### Step 5: Communicate

* *Slack*: post the intake summary to `#ctdc-security` (`C0ATZPERNJU`) (format in Section 6). Never to `#ctdc-discussions`.
* *NCI Security*: acknowledge receipt, state the plan and target dates against the SLA dates, and submit any disposition requests. Outlook-compatible HTML tables. Status updates follow the same shape with tier promotion status.
* **No internal tracking references in NCI Security communications.** Jira is internal to FNL. Emails to the ISSO and NCI Security carry findings, evidence, reasoning, dates, and tier status (Dev / QA / Stage / Prod) only: no Jira keys, epic names, GitHub PR links, or repository names. The Jira comment is the internal cross-walk between what was sent and which ticket owns it.

### Step 6: Track

On request, or weekly during an open High or Critical, produce the status table: key, finding, severity, environment, due date, days remaining, status, tier reached (Dev / QA / Stage / Prod), PR. At-risk and breached rows first. This is the internal view; strip keys and PRs before anything goes to NCI Security.

### Step 7: Verify and close

When the next month's report arrives, run Step 2. For each finding absent from the new report, close its task (if not already closed by QA) with a comment naming the report that confirmed it. Close the verification task with the same evidence. The epic itself closes when the next month's epic is created and its open tasks move there (Step 4); a finding that is never re-observed simply closes on its task.

---

## 5. Dispositions: false positives and accepted risks

A finding that will not be fixed in code still needs a closed loop that an auditor can follow.

1. Create the finding task as normal so the finding has a home and a due date.
2. The task's work is the disposition request: write the evidence (what Invicti matched, why it is not exploitable or not fixable), the reasoning, and the ask (mark as False Positive or Accepted Risk in Invicti so it stops appearing).
3. Send the request to NCI Security as part of the acknowledgement or status email. The email names the finding, the environments, when it was first observed, the evidence, the reasoning, and the ask. It does not name the Jira ticket.
4. When NCI Security agrees, close the task with resolution **Won't Fix**, add the label `false-positive` or `risk-accepted`, and paste the justification exactly as sent into a comment. That comment is the audit trail.
5. Record the disposition in the epic's Dispositions section.

**Register.** CTDC has no standing disposition register yet (ICDC keeps one in its Security Center Claude project). Until one exists, the record is the closed task and its comment; find them with `project = CTDC AND labels in (false-positive, risk-accepted)`. Several CTDC findings match ICDC dispositions already submitted to NCI Security (Lodash version disclosure, the internal IP address match in the JavaScript bundle, analytics cookies); reuse ICDC's evidence and reasoning where the cause is the same, after confirming it on CTDC.

---

## 6. Slack conventions for `#ctdc-security`

* Intake post: scan date and target per environment, risk level, counts by severity, New / Carryover / Resolved / Regression lists by finding name, nearest due date with days remaining, epic key. Emoji headers, short lines.
* Status post: the at-risk and breached rows first, then everything else in due-date order.
* Never post exploit payloads, request or response bodies, cookie values, internal IP addresses, or file paths. The evidence lives on the Jira task.
* One draft per channel at a time; a new draft replaces the prior one.

---

## 7. Standing technical knowledge

Findings from the November 2026 Stage report that are likely to recur, with what ICDC has already learned about the same finding classes:

* *Lodash and other npm dependencies*: a dependency that was a Low version-disclosure note can become Critical the month a new CVE is published against it (Lodash CVE-2026-4800, the Critical in November 2026). Check `npm audit` against the frontend bundle before each intake so the team is not surprised by the report.
* *Possible internal IP address disclosure in the JavaScript bundle*: on ICDC the match was SVG path coordinate data in an icon, not an address. Check the characters around the match in CTDC's bundle before triaging; if it is the same pattern, it is a disposition candidate, and it will reappear under a new chunk filename after every build.
* *Internal Server Error and Access-Control-Allow-Origin on `/v1/graphql/`*: the GraphQL endpoint should return a handled error instead of HTTP 500 for malformed input (reject non-JSON content types), and its CORS header should be scoped to the CTDC origin.
* *Cookies (Secure, SameSite, HttpOnly)*: server-set cookies can carry all three flags; cookies set client-side by analytics JavaScript cannot be HttpOnly and are disposition candidates.
* *Header best practices (Content Security Policy, Referrer-Policy, Subresource Integrity)*: one durable control (headers set at the web server or CDN for every tier) clears the finding class rather than one page at a time.
* *Tomcat version fingerprint*: if a Tomcat version finding appears, ICDC's SOP Section 7 explains how Invicti reads the version and the two controls (keep the 10.1.x patch current every cycle, and suppress the version banner).

---

## 8. Change log

| Date | Change |
|---|---|
| 2026-12-18 | First CTDC copy, ported from ICDC's v1.4 with CTDC hosts, roles, Slack channel, cadence, and the November 2026 worked example. Due Date field confirmed absent from CTDC screens; label workaround applies. No CTDC disposition register yet. ICDC history: v1 (2026-09-15) through v1.4 (2026-11-30, one open Invicti epic at a time). |
