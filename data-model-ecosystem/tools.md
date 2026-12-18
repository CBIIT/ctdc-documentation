# Data Model Tools

The checks we run when the CTDC data model changes: what each one answers, when in the process to run it, what it needs, and how to read what it tells you.

The tools themselves live with the code they check, mostly in [`CBIIT/ctdc-model/data-model-owners/tools/`](https://github.com/CBIIT/ctdc-model/tree/develop/data-model-owners/tools). They are versioned and reviewed with the model there, and that folder's README has the full flag reference. This page is the map: read it to pick the right tool, then follow the link.

All of these tools only read. None of them changes the model, the loaded data, STS, or the Portal.

## At a glance

| Tool | Answers | Run it | Needs |
|---|---|---|---|
| [`test_mdf`](#test_mdf-is-the-yaml-well-formed) | Is the YAML well formed? | After every edit, before you open a pull request | Python, `bento-mdf` |
| [`ctdc_enum_coverage.py`](#ctdc_enum_coveragepy-does-the-data-fit-the-new-list-and-what-version-is-it) | Does the data already loaded fit a new value list? What version bump does this change need? | Before a pull request that adds or changes a value list, and before every release pull request | Python, NIH VPN |
| [`graph_counts.py`](#graph_countspy-counting-what-the-api-cannot-see) | What values does Memgraph hold for the properties the API cannot see? | When the coverage check reports `NOT_IN_API` or pending items | Python, someone with Memgraph access |
| [STS Postman collection](#sts-postman-collection-what-does-sts-serve) | What does STS serve for a model, property, CDE, or EDP? | Any time; especially after a release, to confirm the values arrived | Postman, NIH VPN |
| [UI property map](#ui-property-map-what-on-the-portal-does-this-property-feed) | Which labels on the CTDC portal does this property feed? | When a change renames, retypes, or removes a property | Python, Node.js, the UI and backend repos |

## Where each tool fits

The same flow as [guide Section 4](./guide.md#4-making-a-change-end-to-end), with the tools marked where they run.

```mermaid
flowchart TD
    E["Edit the YAML on a<br/>CTDC-#### branch"] --> V["test_mdf<br/>(form)"]
    V --> Q{"Adds or changes<br/>a value list?"}
    Q -->|"yes"| C["ctdc_enum_coverage.py<br/>(coverage and version)"]
    C --> N{"Pending or<br/>NOT_IN_API?"}
    N -->|"yes"| G["graph_counts.py<br/>(Memgraph counts)"]
    G --> C
    N -->|"no"| U
    Q -->|"no"| U{"Renames, retypes, or<br/>removes a property?"}
    U -->|"yes"| M["UI property map<br/>(what the portal shows)"]
    U -->|"no"| P
    M --> P["Pull request into develop"]
    P --> R["Release pull request into prod:<br/>coverage check against the last tag"]
    R --> S["After the tag: STS Postman<br/>collection to confirm values"]
```

---

## `test_mdf`: is the YAML well formed?

**Answers:** whether the two model files follow the MDF schema: required keys present, `Req:` values allowed, types valid, every property listed under a node also defined.

**Run it:** after every edit, and before you open a pull request. The repository's CI does not validate the model yet (Rulebook open finding 1), so the reviewer runs it too.

**Needs:** Python and the `bento-mdf` package, set up once as in [tutorial Step 6](./tutorial.md#step-6-practice-a-change).

```bash
../mdf-env/bin/test_mdf --schema ../bento-mdf/schema/mdf-schema.yaml \
  model-desc/ctdc_model_file.yaml model-desc/ctdc_model_properties_file.yaml
```

**Reading it:** no `ERROR` lines means the files are well formed. `INFO` lines are normal, including `Ignoring enums by reference`.

**Limits:** it checks form only. It cannot tell you that a value list is wrong, that data already loaded will fail, or that the version number is too low. The next two tools cover that.

> `model-desc/test_val.py` in `ctdc-model` is an older validator that no longer runs: it imports a validator that is not in the pinned `bento-mdf`. Use `test_mdf`.

---

## `ctdc_enum_coverage.py`: does the data fit the new list, and what version is it?

**Answers, for every property a change moves to a value list:**
1. Does CTDC hold any data for it? If not, the change cannot break anything (Rulebook escape hatch 1).
2. If it does, is every value in the data inside the new list? If so, the change is not breaking (Rulebook Section 4.4).

It then classifies every change since the last release tag against the [Versioning Rulebook](https://github.com/CBIIT/ctdc-model/blob/prod/data-model-owners/versioning-rulebook.md) and recommends the version.

**Run it:**
* before opening a pull request that changes `Type:` to `Enum:`, swaps an `Enum:` reference, or moves to a later CDE version;
* before every release pull request into `prod`, against the last release tag, so the version number is checked against the whole release.

**Needs:** Python 3.10 or later with `requests` and `pyyaml`, and the NIH VPN (it reads value lists from STS).

**How it works:**

| Input | From |
|---|---|
| Values in the data | The public CTDC GraphQL API: the same queries the portal uses for the study Clinical Data tab and the Explore tables |
| Value lists | STS: CDE permissible values, or EDP terms |
| Properties the API cannot see | Memgraph, through the queries it writes to `not_in_api.cypher` (see `graph_counts.py`) |

**Reading it:** paste `coverage.md` into the pull request. Each property gets one result:

| Result | Meaning | What to do |
|---|---|---|
| `NO_DATA` | No value in any study | Escape hatch 1 candidate; back it with a Memgraph count, since the API is a partial view |
| `FULL_COVERAGE` | Every value is in the new list | Nothing; not breaking for this property |
| `CASE_ONLY_GAPS` | Values differ only by letter case | Still a failure: matching is exact. Fix the data or the list |
| `GAPS` | Some values are not in the list (`gaps.csv` lists them) | MAJOR, unless the data or the list is fixed first |
| `PVS_UNAVAILABLE` | The list could not be read | Check the VPN and the CDE or EDP reference |
| `NOT_IN_API` | The API does not expose the property | Run `graph_counts.py` |

The recommendation shows two versions: **Recommended now** (every unresolved item counted as MAJOR) and **Best case** (if every pending check passes). When they agree, the pending checks cannot change the answer.

**Limits:** a `Term:` change is classified MINOR; round it up by hand if it redefines the property. Node renames and relationship changes stay pending until someone counts the node's records. The API sees only some properties, so `NO_DATA` from the API alone is strong evidence, not proof.

**Code and full reference:** [`data-model-owners/tools/README.md`](https://github.com/CBIIT/ctdc-model/blob/develop/data-model-owners/tools/README.md).

---

## `graph_counts.py`: counting what the API cannot see

**Answers:** for every property the coverage check marked `NOT_IN_API`, which values Memgraph actually holds and how many records have each.

**Run it:** after the coverage check, when its report lists `NOT_IN_API` properties or pending items.

**Needs:** Python, and someone with Memgraph access to run one query.

```bash
# 1. One query for every property the coverage check could not see
python3 data-model-owners/tools/graph_counts.py cypher coverage-$BRANCH/not_in_api.cypher > combined.cypher

# 2. Run combined.cypher in Memgraph Lab; export the result as JSON or CSV

# 3. Convert the export and feed it back to the coverage check
python3 data-model-owners/tools/graph_counts.py json results.json \
  --props coverage-$BRANCH/not_in_api.cypher > graph.json
python3 data-model-owners/tools/ctdc_enum_coverage.py ... --graph-json graph.json
```

**Why use it instead of transcribing results by hand:** it writes every property (`{}` for one with no records, which the coverage check needs to mark it as no data), and it splits list properties such as `study_age_group` so each item is counted. A hand-built file that leaves a property out keeps it pending; one that keeps a list whole reports it as a gap.

**Code:** [`data-model-owners/tools/graph_counts.py`](https://github.com/CBIIT/ctdc-model/blob/develop/data-model-owners/tools/graph_counts.py).

---

## STS Postman collection: what does STS serve?

**Answers:** what STS, and therefore the Submission Portal, sees for a model version: its nodes and properties, the values a property accepts, a CDE's permissible values, an EDP's terms, and which properties use a given EDP.

**Run it:** any time you need to look something up. It matters most after a release, to confirm the version and its values reached STS before anything is announced ([guide Section 9](./guide.md#9-why-dont-i-see-my-change)), and when a property seems to accept the wrong list ([guide Section 3](./guide.md#watch-out-a-cde-in-term-can-override-enum)).

**Needs:** Postman and the NIH VPN.

**Use it:** import the three files in [`data-model-owners/tools/sts-postman/`](https://github.com/CBIIT/ctdc-model/tree/develop/data-model-owners/tools/sts-postman), pick the **STS Prod** environment, and set the collection variables (`modelHandle`, `versionString`, `nodeHandle`, `propHandle`, `cdeId`, `edpId`, and so on). The defaults are CTDC examples. The three requests you will use most:

| Request | Tells you |
|---|---|
| Get the terms (acceptable values) for specified property | What STS serves for a model property: what the Portal validates against |
| Get PVs for a given CDE id and version | What a caDSR CDE allows |
| Get PV terms for a given EDP origin, id and version | What a CRDC EDP allows |

Comparing the first with the second or third is how you spot the `Term:` override in guide Section 3: if the property's terms match the CDE in `Term:` instead of the list in `Enum:`, the CDE won.

**Limits:** STS reflects what MDB has loaded, which can lag a release by a day.

**Code:** the collection is generated from the STS source by `sts_postman.py`, so it can be rebuilt when STS changes. Every request returned 200 from Prod STS on 2026-12-18.

---

## UI property map: what on the portal does this property feed?

**Answers:** for any property, every label on the CTDC portal it feeds, on which page, and how the value gets there. For any label, the property behind it.

**Run it:** look a property up before a change renames, retypes, or removes it. The Rulebook treats a property that backs a filter, chart, or table column as consumer-sensitive, and the map tells you whether yours does. The map itself is regenerated once per software release.

**Use it:** search [`ui-property-map/ui-property-map.csv`](../ui-property-map/ui-property-map.csv) on GitHub for the property name. Reading it is covered in the [UI Property Map README](../ui-property-map/README.md); regenerating it in [`tools/ui-property-map/`](../tools/ui-property-map/).

**Limits:** the map reflects the deployed frontend and backend versions listed in its README, not branches in progress.

---

## Adding a tool

1. Put the code with what it checks: model tools in `ctdc-model/data-model-owners/tools/`, documented in that folder's README; tools that span the UI and backend in this repo's [`tools/`](../tools/).
2. Make it read only, or say clearly in its first lines what it changes.
3. Add a section here: what it answers, when to run it, what it needs, how to read the result, and its limits. Add it to the table and the diagram above.
4. Record it in [`CHANGELOG.md`](../CHANGELOG.md).
