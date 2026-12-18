# UI Property Map Generator

Builds [`ui-property-map/ui-property-map.csv`](../../ui-property-map/ui-property-map.csv) from [`ui-property-map/ui-elements.yaml`](../../ui-property-map/ui-elements.yaml) and the deployed code.

## What it does

For each row of `ui-elements.yaml` (a label on a page and the GraphQL field that feeds it):

1. **GraphQL field to index field.** Looks the field up in the backend's query specs (`facet_search_es.yml`, `single_search_es.yml`, `global_search_es.yml`). `publicationInfo` is resolved in Java, so it is mapped in `JAVA_RESOLVERS` in `generate.py`.
2. **Index field to model property.** `trace_backend.py` reads the index's Cypher query in `es_indices_ctdc.yml`, follows each `... AS field` back through `WITH` aliases, list comprehensions, and node variables to `node.property`, and classifies the value as a direct property, derived, or a count. It also notes when one record is picked from several.
3. **Checks.** Each property must exist in the model; each GraphQL field must be requested by a UI query (`extract_ui.mjs` parses the page configs with Babel and the queries with `graphql`); and every column, filter, and chart in a routed page config must be listed in `ui-elements.yaml`.

## Run it

```bash
# check out the versions in the deployment package's versions.yaml (CBIIT/ctdc-deployment)
git clone --depth 1 --branch <frontend version> https://github.com/CBIIT/crdc-ctdc-ui
git clone --depth 1 --branch <backend version>  https://github.com/CBIIT/crdc-ctdc-backend
git clone --depth 1 --branch prod               https://github.com/CBIIT/ctdc-model

cd ctdc-documentation/tools/ui-property-map && npm install && cd ../..
pip install pyyaml
python3 tools/ui-property-map/generate.py \
  --ui ../crdc-ctdc-ui --backend ../crdc-ctdc-backend --model ../ctdc-model \
  --ui-version <frontend version> --backend-version <backend version>
```

It rewrites the CSV and the versions table in `ui-property-map/README.md`, prints any problems, and exits 1 if there are any.

## Editing `ui-elements.yaml`

| Key | Required | Meaning |
|---|---|---|
| `page`, `section`, `label` | yes | Where the value appears and its label on screen |
| `graphql` | yes, or `null` | The GraphQL field path, for example `participantOverview.ctep_disease_term` or `searchParticipants.filterParticipantCountByCtepDiseaseTerm` |
| `ui` | yes | The `crdc-ctdc-ui` file (and line) that places it |
| `shown` | no | `Hidden by default` for columns that start hidden |
| `ui_computed` | no | Set when the page builds the value itself; describes how |
| `note` | no | Shown in the Notes column |
| `known_issue` | no | A known problem; shown in Notes and not treated as a failure |
| `auto_notes` | no | `false` to drop the generator's own notes for the row |

Find the GraphQL field by reading the page's config in `src/bento/` or its component in `src/pages/`. Check how the component uses the response before trusting a field's name: Participant Detail, for example, copies `ctep_disease_term` into a field named `primary_diagnosis_disease_group`.
