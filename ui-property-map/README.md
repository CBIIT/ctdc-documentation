# 🗺️ UI Property Map

Where every value on the CTDC portal comes from: for each label on each page, the model node and property behind it, and the path the value takes to get there.

**Open [`ui-property-map.csv`](./ui-property-map.csv) on GitHub and use its search box.** Type a label ("Diagnosis"), a property (`ctep_disease_term`), or a page ("Participant Detail") to filter the rows. The file also opens in Excel.

<!-- sources -->
| Source | Version |
|---|---|
| `CBIIT/crdc-ctdc-ui` | `1.7.0.1` |
| `CBIIT/crdc-ctdc-backend` | `3.0.0.8` |
| `CBIIT/ctdc-model` (`prod`) | `v4.10.0` |
| Rows | 182 |
<!-- /sources -->

## How a value reaches the screen

```
ctdc-model property  →  Cypher query in es_indices_ctdc.yml  →  OpenSearch index field  →  GraphQL field  →  page config or component  →  label on screen
   (Model Node,             (crdc-ctdc-backend)                    (OpenSearch Index,        (GraphQL        (UI Source)                  (Display Label)
    Model Property)                                                  Index Field)               Field)
```

The label on screen is chosen by the UI and does not have to match the property name. Diagnosis is the clearest example: it reads `diagnosis.ctep_disease_term` everywhere it appears, including the Participant Detail field labeled "Primary Diagnosis".

## Columns

| Column | Meaning |
|---|---|
| Page, Section, Display Label | Where the value appears and what it is called on screen |
| Shown by Default | `Hidden by default` means the column exists but must be turned on under View Columns |
| Value Source | See below |
| Model Node, Model Property | The `ctdc-model` property the value comes from. Several are listed when the backend combines them |
| Notes | Anything a reader needs to interpret the value, including known issues |
| GraphQL Field | The field the page requests from the backend |
| OpenSearch Index, Index Field | Where the backend reads it |
| UI Source | The file in `crdc-ctdc-ui` that places it on the page |

| Value Source | Meaning |
|---|---|
| Model property | The value of one model property, unchanged |
| Derived from model properties | Built from model properties: reformatted (capitalized, joined), combined across linked records, or picked from several |
| Count | A number counted by the backend: records, or distinct values when Notes says so |
| Computed in the UI | Built by the page itself, not read from the API |
| Not from the model | Requested from the API but not backed by any model property (see Notes) |

## Findings

From the build of this map. Each is a fact about the code at the versions above, not a decision.

1. **Diagnosis is `ctep_disease_term` everywhere**: the Explore filter, chart, and table columns; Study Detail Diagnoses; search result cards; and the Diagnoses counts on Home and the stats bar. Participant Detail labels it **Primary Diagnosis**: `participantDetailController.js` copies `ctep_disease_term` into a field named `primary_diagnosis_disease_group`, so the label and the variable name both suggest a different property.
2. **Pages pick a participant's diagnosis differently.** The Participants tab, Participant Detail, and search show the most recently updated diagnosis record. The Biospecimens tab shows the diagnosis with the highest internal ID. The Files tab shows the first non-empty value. For a participant with more than one diagnosis, these can disagree.
3. **Publication(s) on Studies and Program Details is always 0.** `pages/studies/studyRows.js` sets it to 0; it is not read from the API.
4. **The hidden Biospecimen ID columns are empty if shown** (Explore Biospecimens and Files tabs, Cart). The UI requests `specimen_id`, which no index provides.
5. **The Study Detail Clinical Data CSV reads two properties the model does not have**: `diagnosis.date_of_diagnosis_original` and `diagnosis.date_of_diagnosis_unit`.
6. **The same property appears under different labels:**

| Property | Labels |
|---|---|
| `specimen.assessment_timepoint` | Collection Timepoint (Explore), Assessment Timepoint (Participant Detail) |
| `specimen.anatomical_collection_site` | Anatomical Collection Site (Explore), Collection Site (Participant Detail) |
| `specimen.specimen_record_id` | Specimen Record ID (Explore, Cart), Specimen ID (Participant Detail), Biospecimen ID (search) |
| `specimen.specimen_type` | Specimen Type (Participant Detail), Parent biospecimen (search) |
| `diagnosis.primary_disease_site` | Primary Site (Explore), Primary Disease Site (Participant Detail) |
| `diagnosis.ctep_disease_term` | Diagnosis, Primary Diagnosis (Participant Detail) |
| `study.study_accession` | Study Accession (Explore, Study Detail), Accession ID (Program Details) |

7. **Two page configs are no longer routed**: `src/bento/programData.js` and `src/bento/programDetailData.js` belong to the old Programs pages, which Portfolio and Program Details replaced. They are left out of this map.

## Files

| File | Role |
|---|---|
| [`ui-property-map.csv`](./ui-property-map.csv) | The lookup table. Generated; do not edit by hand |
| [`ui-elements.yaml`](./ui-elements.yaml) | The curated list of what each page shows and the GraphQL field that feeds it. Edit this when the UI changes |

## Keeping it current

Regenerate the map for every software release, after the release tag exists (Software Release Playbook, close-out). The generator is in [`../tools/ui-property-map/`](../tools/ui-property-map/). It fails, and names the row, when:

- a page config has a column, filter, or chart that `ui-elements.yaml` does not list;
- a GraphQL field in `ui-elements.yaml` is no longer requested by the UI or no longer exists in the backend;
- an index field no longer exists, or a model property behind a value is no longer in the model.

Fix `ui-elements.yaml` (or record a `known_issue` on the row), rerun, and commit both files.
