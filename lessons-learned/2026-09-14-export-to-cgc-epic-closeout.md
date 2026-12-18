# Lessons Learned: 2026-09-14 (CTDC-1802 Export to CGC Epic Close-Out)

*Moved from `claude/SKILL.md` Section 9g on 2026-12-18. Dated history: see the note at the top of [`README.md`](./README.md).*


Two convention changes came out of writing the CTDC-1802 description against the 7b-3 Features template, both now recorded in 7b-shared:

- **Epics are not evergreen.** CTDC-1802 had five Closed children (four Tasks, one Bug; three tagged to CTDC 1.1.0.322) and an epic still sitting In Progress with a "TBD" description. The template's standing-epic language would have kept it Open forever. The rule is now: an epic scopes one phase, closes with resolution `Completed` when its child work ships, and later work gets a new phase epic. On this tracker the `Close` transition rejects resolution `Done`; use `Completed`.
- **No ticket keys in ticket bodies.** Related work is named in prose; Jira links are reserved for parent/child (superseded 2026-12-03: user stories, tasks, and bugs now carry `Relates` links; only epics are limited to their children. See 7b-shared, "Cross-ticket references"). The description was drafted with zero inline keys and read fine: "the Cart page", "the RAS-enabled object file download initiative", and "the per-submission IndexD registration work" carry the meaning without a key.

Method notes worth repeating:

- **Ground the description in code, not ticket titles.** The child ticket summaries said "Export to CGC button" and "Redirection to SBG-CGC"; the actual mechanism (frontend builds a DRS-URI manifest from `filesInList`, posts it to the Interoperation service, which writes to S3 and returns a CloudFront signed URL, then the browser opens CGC's DRS CSV import-redirect) only became clear from `crdc-ctdc-ui` and `crdc-ctdc-interoperation`. That mechanism is what explains why a DevOps secrets ticket and a "manifest imported but files did not" bug both belong to the same epic.
- **Wrap underscored identifiers in backticks in prose** (`drs_uri`, `SIGNED_URL_EXPIRY_SECONDS`, `REACT_APP_INTEROP_SERVICE_URL`). The Markdown-to-wiki converter turns them into `{{monospace}}`, which sidesteps the bare-underscore italic-span hazard.
- **Code review surfaces risks the tickets never mention.** The Interoperation endpoint's error path returns a "signed URL" built from an error string instead of a 4xx/5xx, so the frontend can open CGC with a broken URL. That was recorded in the first (long-form) draft's risk table and is preserved in the ticket history; a fix would be a bug under a new phase epic, not the closed one.
- **The long-form templates were retired the same day.** The first CTDC-1802 draft followed the 18-section Features template and came out at 3,424 words. Gina's reaction ("it is sooooo long") led to the v2 lean template in 7b: the same epic at under 600 words and five sections, which is what the Agile Alliance definition of an epic actually calls for. Lesson: template length should be set by who reads the ticket in Jira, not by how much is knowable about the feature. Depth belongs in the `.docx` epic summary.
- **An epic statement is a goal, not a user story.** The first lean draft opened with an As a / I want / So that paragraph; Gina corrected it the same day: that form belongs to child stories, and the epic should state the overall goal, its objectives, and why. The 7b template now says so explicitly.
