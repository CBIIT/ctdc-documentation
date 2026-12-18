# CTDC Documentation

Documentation, ticket templates, operational workflows, and AI workflow knowledge for the **Clinical and Translational Data Commons (CTDC)**, part of NCI's Cancer Research Data Commons (CRDC).

## Repository Layout

| Path | What it holds |
|------|---------------|
| [`jira-templates/`](./jira-templates/) | Jira ticket templates, one file per artifact type, with the inventory and the decision tree for picking one |
| [`workflows/`](./workflows/) | Recurring process SOPs and runbooks: sprint recap, backlog refinement summary, CSP quarterly report, data submission process, software release playbook, Invicti monthly scan |
| [`architecture/`](./architecture/) | Technical architecture references, the source of truth distilled into leadership `.docx` overviews stored in SharePoint |
| [`ui-property-map/`](./ui-property-map/) | Lookup table of every value on the CTDC portal: the label on screen, the model node and property behind it, and the path it takes |
| [`data-model-ecosystem/`](./data-model-ecosystem/) | Tutorial, guide, and tools catalog for new engineers and Data Concierges: how the CTDC data model connects to MDB, STS, and the Data Hub, how it is versioned, and which checks to run |
| [`epic-summaries/`](./epic-summaries/) | Leadership-facing epic summaries, versioned per epic, with a Registered Epics index |
| [`lessons-learned/`](./lessons-learned/) | Dated methodology notes captured while drafting templates and workflows |
| [`tools/`](./tools/) | Scripts: the Sprint Review deck generator shared with ICDC, the UI property map generator, and the link checker |
| [`claude/`](./claude/) | `SKILL.md`, the knowledge base for the Sprint Command Center Claude project |
| [`tutorials/`](./tutorials/) | Source for the public tutorial site for researchers (published to GitHub Pages) |
| [`archive/`](./archive/) | Retired templates and references, kept for history |
| [`CHANGELOG.md`](./CHANGELOG.md) | How the templates, workflows, and repository structure changed over time |
| [`CONTRIBUTING.md`](./CONTRIBUTING.md) | Naming, writing style, and review conventions |
| [`ONBOARDING.md`](./ONBOARDING.md) | First-week guide: what to read, access to request, who does what, channels, cadence |
| [`GLOSSARY.md`](./GLOSSARY.md) | Plain meanings for the terms and acronyms used across CTDC |

## Where to Start

- **New to the team?** Start at [`ONBOARDING.md`](./ONBOARDING.md); acronyms are in [`GLOSSARY.md`](./GLOSSARY.md).
- **New to CTDC itself?** Read [`architecture/domain-context.md`](./architecture/domain-context.md).
- **Writing a Jira ticket?** Start at [`jira-templates/README.md`](./jira-templates/README.md).
- **Drafting tickets with your own Claude?** Start at [`jira-templates/USING-WITH-CLAUDE.md`](./jira-templates/USING-WITH-CLAUDE.md).
- **Running a recurring process?** Start at [`workflows/README.md`](./workflows/README.md).
- **Wondering where a value on the portal comes from?** Search [`ui-property-map/ui-property-map.csv`](./ui-property-map/ui-property-map.csv).
- **New to the data model?** Start at [`data-model-ecosystem/tutorial.md`](./data-model-ecosystem/tutorial.md).

## Tutorial Site

[`tutorials/`](./tutorials/) is the source for the public CTDC tutorial site, **https://cbiit.github.io/ctdc-documentation/**: tutorials for researchers exploring CTDC data and analyzing it in the Cancer Genomics Cloud. It is separate from the internal documentation in this repository and is not a copy of it. A merge to `main` that changes `tutorials/` republishes the site; see [`tutorials/README.md`](./tutorials/README.md).

## Related Repositories

- [`crdc-ctdc-starter-kit`](https://github.com/CBIIT/crdc-ctdc-starter-kit): canonical meta-repo; pins all active CTDC component repos as submodules (source of truth for repo membership)
- [`crdc-ctdc-ui`](https://github.com/CBIIT/crdc-ctdc-ui): React frontend
- [`crdc-ctdc-backend`](https://github.com/CBIIT/crdc-ctdc-backend): GraphQL backend
- [`ctdc-model`](https://github.com/CBIIT/ctdc-model): data model artifacts and data model owner documents
- [`ctdc-deployment`](https://github.com/CBIIT/ctdc-deployment): deployment configurations
- [`bento-ctdc-static-content`](https://github.com/CBIIT/bento-ctdc-static-content): static content

## Maintainers

Managed by the CTDC Technical Project Management team at the Frederick National Laboratory for Cancer Research (FNL/BACS), supporting NCI/CBIIT.
