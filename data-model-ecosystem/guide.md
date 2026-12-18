# Guide: The CTDC Data Model, End to End

**For:** new engineers and Data Concierges who will change the model.
**New here?** Do the [tutorial](./tutorial.md) first. It takes about 30 minutes.
**Data Concierge?** This guide covers changing the model. For the whole life of a submission, also read the [Data Submission Process SOP](../workflows/data-submission-workflow.md).
**Last checked against the live systems:** December 16, 2026.

## 1. The big picture

Think of a library.

* *The data model is the blueprint.* It says which records exist (participant, specimen, assay), what each one contains, and which answers are allowed. It is two YAML files in `CBIIT/ctdc-model`.
* *MDB is the library.* The Metamodel Database is a Neo4j graph that stores the blueprints of every CRDC commons, version by version, along with their lists of allowed values.
* *STS is the librarian.* The Simple Terminology Service is the API in front of MDB. Other systems ask it questions such as "what values are allowed for `platform` in CTDC 4.8.0?"
* *The Data Hub is the front desk.* Submitters bring their files to the CRDC Submission Portal, and it checks them against the blueprint and the lists.

The model reaches the front desk by **two separate paths**:

```mermaid
flowchart TD
    M["ctdc-model<br/>the blueprint, in YAML"]
    C["crdc-datahub-models<br/>copies the files every hour"]
    V["caDSR and bento-edps<br/>shared value lists"]
    D["MDB<br/>stores models and values"]
    S["STS<br/>answers questions about MDB"]
    H["Data Hub Submission Portal<br/>shows the model, checks submissions"]
    M -->|"model files: within the hour"| C
    C --> H
    M -->|"allowed values: up to a day"| D
    V --> D
    D --> S
    S --> H
```

**If you remember one thing, remember this:** the file path is fast and the value path is slow. A new version can appear in the Portal before its allowed values do.

## 2. Who owns what

| Piece | Where it lives | Who to ask |
|---|---|---|
| CTDC data model | `CBIIT/ctdc-model` | The CTDC data model owner |
| Hourly file sync and Portal | `CBIIT/crdc-datahub-models`, `CBIIT/crdc-datahub-codebase` | CRDC Data Hub team |
| MDB and STS | `CBIIT/bento-mdb`, `sts.cancer.gov` | MDB team, in Slack `#data-modeling` |
| CRDC value lists (EDPs) | `CBIIT/bento-edps` | MDB team, in Slack `#data-modeling` |
| CDEs and their permissible values | caDSR | Semantic Infrastructure (SI) team, through a caDSR II Help Desk request |

**Access to ask for in your first week:** the NIH VPN (STS does not work without it), write access to `CBIIT/ctdc-model`, the CTDC project in Jira, the Slack channels `#data-modeling` and `#ctdc-data-operations`, and the CTDC SharePoint site, where the CDE Request Workbooks are kept.

## 3. What a property looks like

Almost every change you make will be to a property. This is `platform`, as released in CTDC 4.8.0:

```yaml
  platform:
    Desc: The sequencing technology platform used to generate the sequencing data.
    Term:                      # what the property MEANS
      - Origin: caDSR
        Code: '6347771'
        Value: Sequencing Library Platform Name
        Version: '1'
        useNullCDE: Yes        # also accept the standard null values
    Src: Data Submitter
    Enum:                      # which values are ALLOWED
      - Origin: caDSR
        Code: '6347771'
        Version: '1'
    Req: 'No'                  # is an answer required?
```

A property gets its allowed values in one of these ways:

| You want | Write |
|---|---|
| The values of a caDSR CDE | The CDE in both `Term:` and `Enum:` |
| A shared CRDC list | The EDP in `Enum:`, after reading the warning below |
| A list CTDC keeps itself | The values directly under `Enum:`, after reading the warning below |
| A number, a date, or text with no list | `Type:` instead of `Enum:` |

### Watch out: a CDE in `Term:` can override `Enum:`

`Term:` is meant to describe meaning only. In practice, STS looks at it first when it builds the list of allowed values:

| The CDE in `Term:` | What STS returns |
|---|---|
| Has its own list of values | **That list, even if `Enum:` names something else** |
| Has no list, or there is no CDE in `Term:` | The values in `Enum:` |
| Has no list, and there is no `Enum:` | No list: any value that fits the `Type:` |

This was confirmed in the STS source code and the live service on December 16, 2026. So:

* *A CDE in `Term:` with `Type: string` is not free text* if that CDE has a list of values.
* *The same CDE in both places works*, because both point to the same list.
* *A different list in `Enum:` is ignored* while the CDE in `Term:` has its own. This applies to EDPs and to lists CTDC keeps itself.
* *Do not fix that by deleting the `Term:` block.* Without one, the Data Hub's validator reads `Enum:` straight from the YAML, finds a reference instead of a list, and rejects every value. For lists CTDC keeps itself, we comment out only the `Code:` line inside `Term:`.
* *Adding an EDP?* Ask in `#data-modeling` first, and check the result in Dev before you release.

The MDB team's stated intent is that `Enum:` alone should decide. The owner documents in `CBIIT/ctdc-model` currently describe that intent, so they differ from this section until they are corrected. If STS changes to match the intent, this section needs an update.

## 4. Making a change, end to end

```mermaid
flowchart TD
    A["A need appears:<br/>a submission, or CTDC itself"] --> B["Jira ticket, CDE Request<br/>Workbook, and DHDM review"]
    B --> C{"New CDE or new<br/>permissible value?"}
    C -->|"yes"| D["caDSR II Help Desk request<br/>to the SI team"]
    C -->|"no"| E
    D --> E["Edit the YAML on a<br/>CTDC-#### branch"]
    E --> F["Pull request into develop"]
    F --> G["Check in Dev and QA"]
    G --> H["Release pull request<br/>into prod"]
    H --> I["Push the version tag"]
    I --> J["Check in Stage and Prod"]
```

| Step | What happens | Who usually does it |
|---|---|---|
| 1. Record | Create the Jira ticket and list every term in the CDE Request Workbook. A submission has its own workbook; internal changes use the CTDC internal one | Data Concierge for a submission; CTDC team for internal work |
| 2. Review | The DHDM Jira issue tracks the DM Federal Lead and subject matter review. It is required for every model change | Data Concierge or CTDC team, with the DH Lead |
| 3. Request | If a CDE or value is missing, file a caDSR II Help Desk request. SI records the result in the workbook | Data Concierge |
| 4. Edit | Change the YAML on a branch named for the ticket. A new property goes in both files: defined in the properties file, and listed under its node in the model file | Engineer or Data Concierge |
| 5. Merge to `develop` | Dev and QA pick it up within about an hour | Reviewer approves |
| 6. Release | Merge `develop` into `prod`, then tag the merge commit | Data model owner |
| 7. Verify | Confirm the version **and** its values reached Stage and Prod before announcing anything | Data model owner |

**Data Concierges:** a modeling ticket for a submission stays open until that submission is complete, because one study can need several model changes along the way.

The full steps are in the [Contribution SOP](https://github.com/CBIIT/ctdc-model/blob/prod/data-model-owners/contribution-sop.md). Ticket formats are in the [data modeling templates](../jira-templates/). The checks to run along the way, and where each fits in this flow, are in [Data Model Tools](./tools.md).

## 5. Which environment sees what

```mermaid
flowchart LR
    A["develop branch"] -->|"every merge"| B["Dev and QA"]
    C["Release tag<br/>on prod"] -->|"highest tag wins"| D["Stage and Prod"]
```

* *Merging to `develop` is visible right away.* Only merge work that is ready to be tested.
* *Merging to `prod` releases nothing.* **The tag is the release.**
* *Tags are digits only*, for example `4.8.0`. The sync ignores `v4.8.0`.
* *The tag and the `Version:` line must match.* The tag picks the commit; the `Version:` line in the YAML supplies the number people see.
* *Loaded data does not change.* A release changes what new submissions must pass, not records already in CTDC.

MDB follows the same split. The production STS lists tagged versions only. The Dev and QA copies (`sts-dev.cancer.gov` and `sts-qa.cancer.gov`) also hold builds from `develop`, shown with a suffix such as `4.8.0-067b443`.

## 6. When will my change show up?

| What | When |
|---|---|
| Model files in Dev and QA, after a merge to `develop` | At the next hourly sync (minute 29) |
| Model files in Stage and Prod, after a tag | At the next hourly sync (minute 29) |
| MDB notices the new version | Twice a day: 19:00 and 23:30 UTC (1:00 and 5:30 PM Central in winter) |
| Values in production STS | Usually the morning after the tag |

**Plan for this:** if a submission is waiting, tag Monday to Thursday, before about 12:30 PM Central.

MDB reads CDEs from caDSR while it loads a model. If caDSR is down or refuses the connection, the new version or some of its values will not arrive. Values that MDB already holds are not affected.

> **As of December 16, 2026:** caDSR has started requiring credentials, and the MDB team is waiting for theirs. New model versions are not loading into MDB until that is resolved. Check `#data-modeling` for the current status.

## 7. How we version the model

A version number is a **promise to other people**, not a count of our work. It tells a submitter whether the files that passed yesterday will still pass today.

| Number | Meaning | Examples |
|---|---|---|
| **MAJOR** (`4.x.x` to `5.0.0`) | Files that passed before could now fail, or an application needs code changes | Rename or remove a property; make one required; change a `Type`; remove an allowed value |
| **MINOR** (`4.7.0` to `4.8.0`) | The model accepts more than before, and nothing that passed will fail | Add an optional property; add an allowed value |
| **PATCH** (`4.1.0` to `4.1.1`) | No effect on files or applications | Fix a typo in a description |

```mermaid
flowchart TD
    A{"Could a file that<br/>passed before now fail?"} -->|"yes"| MAJ["MAJOR"]
    A -->|"no"| B{"Does an application<br/>or loader need a<br/>code change?"}
    B -->|"yes"| MAJ
    B -->|"no"| C{"Did what the model<br/>accepts or contains<br/>change?"}
    C -->|"yes"| MIN["MINOR"]
    C -->|"no"| PAT["PATCH"]
```

Four rules catch most mistakes:

1. **One release, one bump.** Ten merged tickets still make one new version, set by the most serious change among them.
2. **Intent does not count.** "We only fixed a mistake" is still MAJOR if files can now fail.
3. **Evidence can lower a MAJOR to MINOR.** There are two ways: prove the property holds no data, or prove every value already in CTDC is on the new list. The proof goes in the pull request.
4. **When in doubt, round up.** An unneeded MAJOR costs a submitter a re-check. A missed one costs them a failed submission.

Breaking changes also need approval from outside the CTDC team, so raise a likely MAJOR early.

**A submission stays on the version it started with.** Moving it to a newer version is a deliberate step, and its validations must then be run again.

The complete tables are in the [Versioning Rulebook](https://github.com/CBIIT/ctdc-model/blob/prod/data-model-owners/versioning-rulebook.md).

## 8. How the Portal checks a value

```mermaid
flowchart TD
    A["Submitter uploads a value"] --> B{"Does the property have<br/>a list of allowed values<br/>in this model version?"}
    B -->|"yes"| C{"Is the value<br/>on the list?"}
    C -->|"yes"| P["Passes"]
    C -->|"no"| X["Error. If it is a known synonym,<br/>the message suggests the right value"]
    B -->|"no"| T{"Does it fit the type:<br/>text, number, date?"}
    T -->|"yes"| P
    T -->|"no"| X
```

A synonym is only a suggestion. The submitter still has to change the value.

## 9. Why don't I see my change?

To see exactly what STS serves for a version, property, CDE, or EDP, use the STS Postman collection ([Data Model Tools](./tools.md#sts-postman-collection-what-does-sts-serve)).

| What you see | Likely cause | What to do |
|---|---|---|
| New version missing in Dev or QA | The hourly sync has not run, or `Version:` was not changed | Wait for minute 29, then check `content.json` (tutorial, Step 2) |
| New version missing in Stage or Prod | No tag, or the tag has a `v` or is not the highest number | Check the tag: digits only, matching `Version:` |
| "Permissible values are currently not available" | The files arrived but MDB has not loaded the version | Wait until the next morning, then ask in `#data-modeling` |
| Version is in STS but a property shows a different list than its `Enum:` | The CDE in `Term:` has its own list, which wins (Section 3), or the list was not linked during the load | Compare STS with the model file and report it in `#data-modeling` |
| Bad values pass validation right after a release | The Portal has no list yet for the new version, so it has nothing to check against | Wait until STS has the values, then validate again |
| A value SI just added is still rejected | caDSR adds values without a new CDE version, and the Portal has not picked them up | Plan on the values arriving with the next model release |
| A property is missing from the template | It is defined, but not listed under its node's `Props:` | Add it to the node in `ctdc_model_file.yaml` |
| Submitter's file still fails after the release | The submission is pinned to the older version | The Data Concierge changes the submission's model version in the Portal, then the submitter validates again |

## 10. Glossary

| Term | Plain meaning |
|---|---|
| **caDSR** | NCI's registry of standard data definitions |
| **CDE** (Common Data Element) | One standard definition from caDSR: what a field means and, often, its allowed values |
| **CDE Request Workbook** | The spreadsheet that records every term in a model change and its status |
| **Data Concierge** | The CTDC team member who guides a submitter from request to release |
| **Data Hub / Submission Portal** | The CRDC website where submitters upload and validate data |
| **Data Model Navigator** | The page that displays the model. The Submission Portal and the CTDC site each have one |
| **DHDM** | The Data Hub Jira board that tracks model change reviews |
| **EDP** (Extended Definition Property) | A named, versioned value list held in MDB. CRDC's own lists have codes such as `CRDC0010` |
| **Enum** | The part of a property that says which values are allowed |
| **MDB** | Metamodel Database: stores every commons' model and value lists |
| **MDF** | Model Description Format: the YAML layout the model is written in |
| **Node** | A type of record, such as `participant` or `specimen` |
| **Null values** | Standard "no answer" values, such as `Not Reported`. `useNullCDE: Yes` adds them to a list |
| **Property** | One field on a node, such as `platform` |
| **PV** (Permissible Value) | One allowed answer |
| **SI team** | Semantic Infrastructure: the NCI team that maintains caDSR |
| **STS** | Simple Terminology Service: the API that answers questions from MDB |
| **Term** | The part of a property that says what it means |
