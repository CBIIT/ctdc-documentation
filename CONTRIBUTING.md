# Contributing

## Where things go

| You are adding | Put it in | Name it |
|---|---|---|
| A Jira ticket template | `jira-templates/` | `<artifact-type>-template.md` |
| A recurring workflow or SOP | `workflows/` | `<cadence>-<artifact-type>-workflow.md`, or a plain descriptive name for a reference page |
| An architecture reference | `architecture/` | `<topic>.md` |
| A lessons-learned note | `lessons-learned/` | `YYYY-MM-DD-<short-name>.md` |
| An epic summary | `epic-summaries/CTDC-####-<short-name>/` | see [`epic-summaries/README.md`](./epic-summaries/README.md) |
| A change to what the portal shows | `ui-property-map/ui-elements.yaml`, then regenerate | see [`tools/ui-property-map/README.md`](./tools/ui-property-map/README.md) |
| A script | `tools/<tool-name>/` with its own `README.md` | lowercase, hyphenated |
| A tutorial for researchers | `tutorials/docs/`, and its `nav:` entry in `tutorials/mkdocs.yml` | see [`tutorials/README.md`](./tutorials/README.md) |
| A retired template or reference | `archive/` | keep the original file name |

File and folder names are lowercase and hyphenated. Every new file gets a row in its folder's `README.md`.

## Writing style

- **No em dashes.** Use a colon, a comma, or two sentences. Labeled bullets use a colon: `* *Label*: content`.
- **No section sign.** Write "Section 6.5", not the symbol.
- Templates keep version notes at the top of the file, newest first. Folder indexes show only the current version; history goes in [`CHANGELOG.md`](./CHANGELOG.md).
- Template files describe the Jira wiki markup the ticket uses; the files themselves are Markdown.
- Link to other files in this repo with relative links so they survive moves.

## Changing paths

`claude/SKILL.md` is loaded by the Sprint Command Center project on claude.ai, which points at that path. Do not move it without updating the project instructions. Before moving any other file, search the repo for its old path and update every reference, then add the move to the path map in `CHANGELOG.md`.

## Pull requests

- Branch from `main`; one topic per pull request.
- Note template and workflow changes in `CHANGELOG.md`.
- The link check workflow must pass.
