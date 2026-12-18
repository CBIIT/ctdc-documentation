# 🗂️ Backlog Refinement Summary Workflow (v1)

> **Use this workflow once per sprint cycle (every three weeks), before each CTDC Backlog Refinement meeting.** It produces the Backlog Refinement Summary email the TPM sends to the CTDC Federal Lead (Emi). Canonical examples: the **Sprint 36 summary** (meeting 2026-11-04: two new epics proposed, both approved) and the **Sprint 37 summary** (sent 2026-11-19 for the 2026-11-25 meeting: one decision, the therapy display work split into its own epic and presented as work already under way).

---

## Why this workflow

### What Backlog Refinement is for

Backlog Refinement is where the Federal Lead reviews and approves the work the team will carve out for the **upcoming** sprint. Sprint Planning, held the following week with the full dev team, only commits to work already aligned on in refinement. The sequence is a hard rule set by the Federal Lead: **refinement first, then Sprint Planning.** If refinement cannot happen first, Sprint Planning moves; the team does not plan unreviewed work.

### What the summary email is for

The email is the TPM's proposal for that sprint, sent ahead so the Federal Lead can come prepared. Her own ask (November 2026, superseding the earlier four-section pre-read):

* Not an extensive pre-read. A **concise summary** of three things: the proposed priorities, any significant changes, and the items where the TPM needs her input.
* Sent **a couple of business days ahead** of the meeting, so she has time to review.
* She may send questions or initial thoughts ahead of the meeting, but **decision items are discussed in the meeting, not resolved by email.**
* If something changes materially between the email and the meeting, it is handled in the meeting.

### Why a workflow

The email is short, but getting it right depends on things that are easy to lose between three-week cycles: the date math, which Jira signals mean what, what was decided last time, and a handful of judgment rules learned the hard way (see Lessons Learned). Writing it down means each cycle starts from the last one instead of from scratch.

---

## Cadence and dates

All dates come from the **active sprint** on board 641. Never assume the sprint number.

| Date | Rule | Sprint 37 example |
|---|---|---|
| Next sprint start (Sprint Planning) | The Thursday after the active sprint ends | Sprint 36 ended Wed 2026-12-02; Sprint 37 Planning Thu 2026-12-03 |
| Backlog Refinement | Wednesday, 8 days before Sprint Planning | Wed 2026-11-25 |
| Summary email due | End of day Monday before refinement (two business days). Federal holiday Monday: end of day the Friday before. The Federal Lead may ask for it earlier: her request wins | Requested by COB Thu 2026-11-19 |

* **Check holidays every cycle.** Refinement or Sprint Planning landing on or next to a federal holiday (Thanksgiving week, Christmas Eve, New Year's) usually moves. Confirm the meeting date and time with the TPM before writing it into the email.
* **The sprint being proposed is N+1**, where N is the active sprint. The email's subject and opening name sprint N+1.

---

## Inputs

1. **The Refinement Log**: the claude.ai project doc `claude/refinement/CTDC_Refinement_Log.md`. One entry per cycle: what was sent, what the Federal Lead decided, what stayed open, and the priority order at that time. This is the baseline for "significant changes." Read the latest entry before anything else.
2. **Jira** (live, through Claude in Chrome on `tracker.nci.nih.gov`; see SKILL.md for access and quirks):
   * Board **1833**: CTDC Engineering Priorities (engineering epics)
   * Board **1834**: CTDC Data Submission Priorities (one epic per study submission)
   * Board **641**: the CTDC Scrum board (sprints)
3. **The TPM**: anything Jira does not show (stakeholder feedback, meeting outcomes, external dependencies, what she wants to ask for). Always ask; never fill these from Jira alone.

### How the priorities boards map to the email

Both priorities boards use the same columns. The status of each **epic** is the signal:

| Board column | Epic statuses | Meaning for the email |
|---|---|---|
| Needs Refinement | Needs Refinement, On Hold | Not ready to propose. Mention only if it changed (paused, unblocked) |
| **Needs Decision** | Needs Decision, Open | **The TPM wants the Federal Lead's input.** Each one becomes an item in "Decisions requested" |
| Upcoming | Selected for Development | Approved and queued. An epic that moved here since the last refinement is reported as "approved and queued" |
| In Progress | In Progress | Current priorities |
| Done | Closed | Delivered. An epic closed since the last refinement is a significant change |

* **Approval is recorded by moving the epic** from Needs Decision to Selected for Development after the meeting. Moving it back to Needs Refinement records "not now."
* **Each epic's card line** (the first line of its description, one plain sentence written for Federal Leadership) is the starting text for the "Why now" line. See `jira-templates/epic-templates.md`, item 0.
* **Open** sits in the Needs Decision column. An epic left in Open by accident will look like a decision request; confirm with the TPM.

---

## Workflow (10 steps)

1. **Confirm the sprints and dates.** `GET /rest/agile/1.0/board/641/sprint?state=active`. Record sprint N, its end date, and compute Sprint Planning, refinement, and send-by dates with the table above. Flag holidays. Confirm the meeting date and time with the TPM.

2. **Read the last Refinement Log entry.** Note the previous refinement date (the baseline for "since"), what was decided, what stayed open, and the priority order recorded then.

3. **Pull both priorities boards.** For boards 1833 and 1834, pull every epic that is not Closed, with `summary,status,description` (the card line is the description's first line). Pull epics closed since the baseline date separately (`status changed to Closed after "<baseline>"`).

4. **Pull what changed since the baseline.** Search epics with `status changed after "<baseline>" OR created >= "<baseline>"` and `expand=changelog`, and keep only the status transitions dated after the baseline.
   * **Filter sprint-rollover noise.** Epics often move In Progress to Selected for Development and back within a day or two around sprint boundaries. A round trip that ends where it started is not a change.

5. **Check the children of every epic you plan to mention.** `"Epic Link" = <epic>` with `status,sprint`. The epic's status alone can mislead (see Lessons Learned 1 and 2):
   * An epic marked **On Hold** whose tasks are In Progress or in QA is not on hold. Ask the TPM; do not write "on hold."
   * An epic in **Needs Decision** whose children are already in the active sprint is not a new proposal. Present it as work already under way and ask the Federal Lead to **confirm it continues**.

6. **Tally with a script.** Counts by board, column, and change type come from a short script over the raw JSON, never from reading the dump (SKILL.md, "Verify Before You Count").

7. **Ask the TPM** (one round, multiple choice where possible):
   * Which items go in "Decisions requested"? If Needs Decision is empty, say so and offer the likely candidates.
   * What changed that Jira does not show? (stakeholder feedback, external dates, meeting outcomes)
   * Is anything in Jira wording that should not go to the Federal Lead? (internal detail, unconfirmed facts)
   * Meeting date and time.
   * For each "Significant changes" line, show the TPM the status phrase drafted from Jira and ask her to confirm it. Jira lags reality: in the Sprint 38 cycle she corrected four of four lines (designs "in review" to "in place", MEVAL "under way" to "almost completed", NCTN "loaded" to "released", and the CMB v6 wrap-up to the controlled-access file deletion).

8. **Draft the email** using the template and rules below.

9. **Build the Outlook draft** (`.eml`, see "Delivery") and send it to the TPM with a one-line summary. The TPM sends it from her NIH Outlook; Claude has no access to it.

10. **After the meeting: record it.** Add the cycle's entry to the Refinement Log: date, what was sent, what the Federal Lead decided per item, open items, and the priority order. Then move each decided epic in Jira (Selected for Development or back to Needs Refinement), with the TPM's go. If the workflow itself changed this cycle, update this file and add a lessons-learned note.

---

## Email template

**Subject:** `CTDC Backlog Refinement Summary: Sprint <N+1> (<Weekday>, <Month> <D>)`

```
Hi Emi,

Ahead of the CTDC Sprint <N+1> Backlog Refinement meeting on <Weekday>, <Month> <D> at <time> ET, here is a short summary of the proposed priorities, what has changed, and where we need your input.

Current priorities
<One or two sentences. "CTDC priorities are unchanged." plus what is at the top and why, when nothing moved. The ordered list only when the order changed.>

Significant changes since <previous refinement date>
* <Epic name, linked>: <what changed, in one line>.
* ...

Decisions requested
Please confirm whether you approve the following as upcoming CTDC development priorities:
1. <Epic name, linked> (new)
Why now: <one to three sentences, starting from the epic's card line>.
2. ...

Happy to discuss more on the call.

Thanks,
Gina
```

* **No changes:** write `No significant changes since <date>.` rather than dropping the section.
* **No decisions:** write `No decisions needed this cycle; please confirm the priorities above.`
* **Work already under way** (Lessons Learned 2): replace the approval ask for that item with: `This work began in Sprint <N> under <the approved effort>. We are now tracking it separately because <reason>. Please confirm it continues as a CTDC priority.`

### Content rules

* **Roadmap level, not Jira level.** Jira is the team's internal tooling. Name work by its epic name (linked to the epic), describe progress in plain language ("loaded to DEV and QA", "designs in review"), and leave out ticket keys, status names, and ticket or point counts. A count is fine only when it is the point.
* **Concise.** One line per change. "Why now" is one to three sentences. Detail (counting rules, tooltips, design choices) stays for the meeting.
* **"Significant" means it affects what she is deciding or what the team will work on.** Routine mandated upkeep (CBIIT-required infrastructure maintenance), internal Jira reorganization, and sprint-rollover moves are not significant unless they change priorities or capacity.
* **Label interim work as interim.** When something shipping now will be replaced later, say so in the same email that proposes the replacement (Lessons Learned 3).
* **Use the team's terms for data artifacts.** Say "study-level megazip files", not "study download files" or "zip downloads" (TPM correction, 2026-12-11).
* **Software releases and data releases are separate events.** Never conflate them (see `data-releases-vs-software-releases.md`).
* **Never use em dashes.** Use colons.

---

## Delivery

* The TPM's NIH Outlook is not connected to Claude, so the email is delivered as an **Outlook draft file (`.eml`)** with an HTML body (so the epic links render) and a plain-text alternative.
* Build it with Python's `email.message.EmailMessage`: set `Subject`, `From: Gina Kuffel <gina.kuffel@nih.gov>`, leave `To` empty unless the TPM gives the address, add the header `X-Unsent: 1` (opens as a draft in Outlook for Windows; on Outlook for Mac it may open as a received message: use Forward or copy the body), then `set_content(text)` and `add_alternative(html, subtype="html")`.
* Assert there are no em dashes in either body before writing the file.
* File name: `CTDC_Sprint<N+1>_BacklogRefinement_Summary.eml`.

---

## REST recipes (Claude in Chrome, from any signed-in tracker.nci.nih.gov page)

```
// Active sprint
GET /rest/agile/1.0/board/641/sprint?state=active

// Epics on a priorities board, not Closed
GET /rest/agile/1.0/board/1833/issue?jql=status != Closed&fields=summary,status,description&maxResults=200
GET /rest/agile/1.0/board/1834/issue?jql=status != Closed&fields=summary,status,description&maxResults=200

// Epics changed, created, or closed since the baseline, with history
GET /rest/api/2/search?jql=project = CTDC AND issuetype = Epic AND (status changed after "<baseline>" OR created >= "<baseline>")&fields=summary,status,created&expand=changelog&maxResults=100

// Children of an epic, with sprint
GET /rest/agile/1.0/board/641/issue?jql="Epic Link" = <EPIC>&fields=summary,status,sprint&maxResults=100
```

URL-encode the JQL. Run `fetch` from a normal Jira page, not from a raw `/rest/...` URL tab (in-page fetch fails there).

---

## Lessons learned

1. **An epic's status can lag its work (2026-11-19).** CTDC Infrastructure Maintenance FY27 was On Hold while its database upgrade was in QA and its routing-rule task was in progress. The first draft called it "on hold pending prioritization," which would have told the Federal Lead it was waiting on her. Step 5 now checks children before describing any epic.
2. **"Please approve" for work already in the sprint undermines the approval rule (2026-11-19).** The therapy display work had six tickets already in Sprint 36 when it was split into its own epic. Presenting it as a new proposal would have read as approval after the fact. It was presented as "began in Sprint 36 under the approved Therapy node effort; please confirm it continues," and the Federal Lead confirmed it continues.
3. **Interim versions need to be named as interim (2026-11-19).** The first Best Response facet and Participants column shipped with CMB v6 and are replaced by the therapy display work. The email, the new epic, and a Slack note to the team all said so, so the redesign is not read as rework or logged as defects.
4. **Needs Decision is the input signal, but it can be empty (2026-11-19).** The column was empty while a real decision was pending. Always ask the TPM rather than reporting "no decisions."
5. **Jira status phrasing lags the real state (2026-12-11).** Every progress line drafted from Jira for the Sprint 38 summary was corrected by the TPM before sending. Step 7 now asks her to confirm each status phrase.
6. **Record the email as sent, not as drafted (2026-12-11).** The TPM edits the draft; the Refinement Log entry is written from her final text, because the next cycle's "since" comparison starts from what the Federal Lead actually read.

---

*Created 2026-12-11 (v1) from the Sprint 36 and Sprint 37 cycles. Supersedes the four-section pre-read in the claude.ai project doc `claude/backlog-refinement-preread-template.md` (September 2026), which predates the Federal Lead's request for a concise summary.*
