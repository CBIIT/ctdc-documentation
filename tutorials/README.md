# 🧭 CTDC Tutorial Site

Source for the public CTDC tutorial site at **https://cbiit.github.io/ctdc-documentation/**: tutorials for researchers who want to explore data in the CTDC and analyze it in the Cancer Genomics Cloud (CGC). It is for people outside the team. The team's internal documentation (templates, workflows, data model guides) stays in the rest of this repository and is not published here.

## How it works

| Piece | Where |
|---|---|
| Site settings, theme, and page order | [`mkdocs.yml`](./mkdocs.yml) |
| Pages, images, styles, and scripts | [`docs/`](./docs/) |
| Build tool versions | [`requirements.txt`](./requirements.txt) |
| Build and publish | [`.github/workflows/tutorial-site.yml`](../.github/workflows/tutorial-site.yml) |

The site is built with [MkDocs](https://www.mkdocs.org/) and the [Material](https://squidfunk.github.io/mkdocs-material/) theme.

* A pull request that touches `tutorials/` gets a build check. It fails on broken internal links or pages missing from the navigation, and publishes nothing.
* A merge to `main` that touches `tutorials/` builds the site and publishes it to the `gh-pages` branch, which GitHub Pages serves.
* The workflow can also be run by hand from the Actions tab (**Tutorial site**, **Run workflow**).

Never edit the `gh-pages` branch directly: each publish replaces it.

## Add a tutorial

1. Add a Markdown file under `docs/`, for example `docs/tutorials/find-a-cohort.md`, with its images in `docs/images/`.
2. Add it to `nav:` in `mkdocs.yml`.
3. Preview it locally:

   ```bash
   python3 -m pip install -r tutorials/requirements.txt
   mkdocs serve -f tutorials/mkdocs.yml      # then open http://127.0.0.1:8000
   ```

4. Open a pull request. When it merges, the site updates within a few minutes.

## Writing for this site

* Write for a researcher who is new to the CTDC: say what they will be able to do, then walk through it with screenshots.
* Link to the CTDC portal and the CGC, not to internal tools, SharePoint, or Jira. Readers outside NIH cannot open them.
* Tabs (`=== "Label"`), notes (`!!! note`), and image zoom on click are available; see the [Material reference](https://squidfunk.github.io/mkdocs-material/reference/).
* The colors used to highlight portal elements in text are in `docs/stylesheets/extra.css` (`highlight_text`, `highlight_facet`, `highlight_facetvalue`, `highlight_icon`, `highlight_button`). Use them with inline HTML, for example `<span class="highlight_button">Explore</span>`.

## History

The site was first published in December 2024 and January 2025 from files that were never committed, so its source existed only in the built HTML on `gh-pages`. In December 2026 the three pages, images, styles, and settings were recovered from that HTML into this folder. Changes from the live site: "Anaylysis" corrected to "Analysis", the About page names the site in full and links the help desk address, the footer mail link points to `CTDCHelpDesk@nih.gov` (it was a malformed ICDC address), and a stylesheet link to a file that never existed was dropped.
