# Springer Nature Submission Compliance Tracker

Reviewed manuscript: `Rajeev_Paper_Swarm_Intelligence_Springer_Final.tex`

Guidance basis: Springer Nature LaTeX Author Support and the Springer Nature
journal article template, version 3.1 (December 2024).

## Continuation memory for future sessions

This section is the authoritative handoff record for any future review of this
project.

- **Authoritative manuscript source:** `Rajeev_Paper_Swarm_Intelligence_Springer_Final.tex`
- **Authoritative compiled manuscript:** `Rajeev_Paper_Swarm_Intelligence_Springer_Final.pdf`
- **Verified BibTeX database:** `Rajeev_Paper_Swarm_Intelligence_Springer_Final_References.bib`
- **Inline-reference backup:** `Rajeev_Paper_Swarm_Intelligence_Springer_Final_References.bbl`
- **Reference verification record:** `Rajeev_Paper_Swarm_Intelligence_Springer_Final_Reference_Audit.tsv`
- **Springer class:** `sn-jnl.cls`
- **Current rendered length:** 20 pages in the verified Prism upload package.
- **Prism upload folder:** `FINAL_PRISM_UPLOAD`
- **Prism upload archive:** `FINAL_PRISM_UPLOAD.zip`
- **Prism compilation dependency:** `sn-jnl.cls` must remain at the top level
  beside the main `.tex` file. The main source imports
  `Rajeev_Paper_Swarm_Intelligence_Springer_Final_References.bbl`, which must
  also remain at the top level.
- **Current status:** The final source compiles successfully and has been
  visually reviewed page by page. It has no undefined citations, undefined
  cross-references, LaTeX errors, or overfull boxes.
- **Bibliography status:** The manuscript contains 30 cited inline references,
  and the `.bib` file contains the same 30 keys and DOI identifiers. Crossref
  verification returned 29 direct title matches and one harmless
  title-normalization flag for `gao2022levy`; its DOI and substantive title
  match.
- **Abstract status:** The expanded abstract reports the problem, proposed
  method, experimental design, 30-run scale, quantitative heavy-load results,
  statistical qualification, and scoped conclusion.
- **Declaration status:** Funding, competing interests, ethics approval,
  consent to participate, consent for publication, data availability,
  materials availability, code availability, and author contributions are
  stated separately. Each non-applicable declaration explains why it does not
  apply.
- **Figure-layout status:** All four result figures are positioned near their
  corresponding discussion paragraphs with flexible `[!htbp]` placement. This
  removed the former large blank area on page 16. Do not move all figures back
  to a block before the Results section.
- **Claim-scope status:** Do not restore claims of universal superiority,
  physical hardware failures, new nodes joining, guaranteed hard feasibility,
  or low-priority starvation avoidance. The simulator models existing nodes
  becoming unavailable and returning; capacity and memory overruns are handled
  through penalties; the primary reported deadline metric is for Class-A
  tasks; and Holm-adjusted tests do not establish a significant latency
  difference from standalone PSO.
- **Originality status:** Targeted public-web phrase searches found no
  meaningful matching manuscript text. This is not a substitute for a licensed
  Turnitin or iThenticate report, so no future reviewer should claim a
  guaranteed zero-percent similarity score.
- **Files to upload:** Upload the final `.tex`, `sn-jnl.cls`, the `images/` and
  `tables/` contents, and the `.bib` file. The final `.tex` already embeds the
  complete `thebibliography` block, which Springer identifies as the most
  reliable reference-submission approach. The `.bbl` is a backup and does not
  need to replace the embedded bibliography.
- **Remaining author/journal checks:** Confirm the exact target journal and its
  required `sn-jnl` option, abstract/length limits, artwork rules, and
  supplementary-file policy. Both authors must approve names, order,
  contributions, acknowledgements, and all declarations before submission.

Future edits must be made in the authoritative `_Final.tex` file above, not in
`Rajeev_Paper_Swarm Intelligence.tex` or
`Rajeev_Paper_Swarm_Intelligence_Springer_Compliant.tex`.

Status key:

- **COVERED** — completed and verified in the manuscript or project.
- **AUTHOR CHECK** — technically complete, but the authors must confirm the statement.
- **JOURNAL CHECK** — depends on the selected journal's Instructions for Authors.
- **SUBMISSION STEP** — completed in the manuscript, but must also be handled in the submission portal.

## Template and compilation

| Requirement | Status | Evidence or action |
|---|---|---|
| Current Springer Nature journal class | **COVERED** | Uses `\documentclass[pdflatex,sn-mathphys-num]{sn-jnl}`. |
| `pdflatex`-compatible source | **COVERED** | Compiled successfully with the official December 2024 `sn-jnl.cls`. |
| No custom fonts | **COVERED** | Only template and standard LaTeX packages are used. |
| Single principal `.tex` manuscript | **COVERED** | The complete manuscript and bibliography are contained in one `.tex` file. |
| Citation and cross-reference resolution | **COVERED** | 30 unique citation keys, 30 cited bibliography entries, no undefined or unused entries. |
| Layout inspection | **COVERED** | All 21 PDF pages were rendered and visually inspected; no clipping, overlap, overfull boxes, or figures after the references. |
| Target-journal reference option | **JOURNAL CHECK** | `sn-mathphys-num` is appropriate for a numbered technical manuscript, but the selected journal may require another `sn-jnl` option. |

## Front matter

| Requirement | Status | Evidence or action |
|---|---|---|
| Full title and short title | **COVERED** | Both are defined with the Springer `\title[short]{full}` form. |
| Structured author metadata | **COVERED** | Uses `\fnm`, `\sur`, `\email`, and numbered affiliations. |
| Corresponding author | **COVERED** | Rajeev Ranjan Pandey is marked with `\author*`. |
| Affiliation | **COVERED** | Canadian University Dubai, Dubai, United Arab Emirates. |
| Abstract | **COVERED** | Uses the Springer `\abstract{}` form, contains no citations, and now reports the problem, method, experimental scale, principal numerical outcomes, statistical qualification, and scoped conclusion. |
| Keywords | **COVERED** | Six comma-separated keywords. |
| Author order, names, emails, and affiliation | **AUTHOR CHECK** | Both authors must confirm spelling, order, corresponding-author status, and email addresses before submission. |

## Research reporting

| Requirement | Status | Evidence or action |
|---|---|---|
| Experimental configuration | **COVERED** | Nodes, arrival rates, run count, time steps, iteration count, baselines, objectives, constraints, and metrics are stated. |
| Reproducibility | **COVERED** | `reproduce.sh`, simulator code, result generation, plots, and table generation are present. |
| Thirty-run results | **COVERED** | Full experiments rerun successfully and `code/results.json` regenerated. |
| Wilcoxon tests | **COVERED** | Statistics, raw p-values, Holm-adjusted p-values, and matched-pairs rank-biserial effects are saved. |
| Friedman tests | **COVERED** | Omnibus statistics, p-values, and mean ranks are saved for every topology/load scenario. |
| Multiple-comparison control | **COVERED** | Holm family-wise correction is applied across five pairwise tests per scenario. |
| Statistical results in manuscript | **COVERED** | Heavy-load results are reported in Table `tab:statistics` without claiming significance against PSO. |
| Ablation interpretation | **COVERED** | The manuscript now states that V3 has the lowest aggregate mean latency and convergence count and does not claim that Full is faster without a recovery-specific experiment. |
| Model-to-text consistency | **COVERED** | Node churn, processing variation, penalty handling, metric count, complexity, reported deadline scope, and conclusion claims were cross-checked against the simulator and corrected where required. |
| Scope of claims | **COVERED** | Abstract, discussion, and conclusion distinguish larger tested configurations, simulator evidence, statistical non-significance against PSO, and inferred rather than directly observed mechanisms. |

## References

| Requirement | Status | Evidence or action |
|---|---|---|
| All cited keys defined | **COVERED** | No undefined citations. |
| All bibliography entries cited | **COVERED** | The unused `edgegeneticaco2026` entry was removed. |
| Previously unverified references | **COVERED** | Replaced with DOI-backed publications on metaheuristic scheduling, distributed PSO, hybrid ACO-PSO, edge scheduling, and many-objective task offloading. |
| Incorrect venue/page metadata | **COVERED** | Corrected the Kennedy, Chen, Barbarossa, Yang/Chen, Pirozmand, Sharma, Hussein, You, Dong, Gao, Wang, and Kishor entries. |
| DOI information | **COVERED** | All 30 entries have DOI identifiers and were queried against Crossref metadata. |
| Standalone BibTeX database | **COVERED** | `Rajeev_Paper_Swarm_Intelligence_Springer_Final_References.bib` contains 30 DOI-backed entries keyed to the manuscript. |
| Standalone reference block | **COVERED** | `Rajeev_Paper_Swarm_Intelligence_Springer_Final_References.bbl` preserves the reliable inline bibliography used by the final manuscript. |
| Machine-readable DOI audit | **COVERED** | `Rajeev_Paper_Swarm_Intelligence_Springer_Final_Reference_Audit.tsv` records each key, DOI, verification status, and registered title. One harmless title-normalization flag remains for the Lévy-flight paper; its DOI and substantive title match. |

## Originality screening

| Requirement | Status | Evidence or action |
|---|---|---|
| Citation completeness | **COVERED** | All 30 bibliography entries are cited and all citation keys resolve. |
| Targeted public-web phrase screening | **COVERED** | Searches of the manuscript title and distinctive method/result phrases found no matching copy of the manuscript or meaningful verbatim overlap in publicly indexed results. |
| Publisher-grade similarity report | **AUTHOR CHECK** | A definitive plagiarism percentage requires Turnitin, iThenticate, Crossref Similarity Check, or the publisher's licensed database. Public-web screening cannot certify zero overlap. |

## Statements and declarations

| Requirement | Status | Evidence or action |
|---|---|---|
| Acknowledgements | **COVERED** | Present in the back matter. |
| Funding | **COVERED** | No external support declared. |
| Competing interests | **COVERED** | No relevant financial or non-financial interests declared. |
| Ethics approval and consent to participate | **COVERED** | Explicitly marked not applicable with the reason. |
| Consent for publication | **COVERED** | Explicitly marked not applicable. |
| Data availability | **COVERED** | Simulator-generated data and reproduction workflow are described. |
| Materials availability | **COVERED** | Explicitly marked not applicable. |
| Code availability | **COVERED** | Availability from the corresponding author upon reasonable request is stated. A public archived DOI remains recommended but is not claimed. |
| Author contributions | **AUTHOR CHECK** | R.R.P. and M.I. contributions are stated; both authors must approve the wording. |
| Accuracy of declarations | **AUTHOR CHECK** | Both authors must confirm funding, interests, ethics, data/code availability, and acknowledgements. |

## Figures, tables, and submission files

| Requirement | Status | Evidence or action |
|---|---|---|
| Figure files exist | **COVERED** | All four referenced PNG files exist and render correctly. |
| Figures cited and captioned | **COVERED** | All figures have captions, labels, and in-text references. |
| Tables cited and captioned | **COVERED** | All nine tables have captions, labels, and in-text references. |
| Generated statistics table | **COVERED** | `tables/table_statistics.tex` is reproducible from `code/results.json`. |
| Figure placement | **COVERED** | A float barrier keeps figures before back matter and references. |
| Final PDF rebuild | **COVERED** | The final source compiles to a 21-page PDF with no undefined citations, undefined references, LaTeX errors, or overfull boxes. All pages were rendered and visually reviewed after the final abstract, declaration, and figure-placement corrections. |
| Figure proximity and page balance | **COVERED** | All four result figures are declared beside the paragraphs that interpret them and use flexible Springer-compatible float placement. This removed the large page-16 gap and reduced the final manuscript from 22 to 21 pages without shrinking the artwork. |
| Flat upload layout | **SUBMISSION STEP** | Springer warns that some submission systems do not resolve subfolders. If the portal fails to find images, place the four PNG files beside the main `.tex` file and remove `images/` from the four paths. |
| Official class file | **SUBMISSION STEP** | Upload `sn-jnl.cls` if the destination does not already supply the Springer Nature class. |
| Supporting code/data | **SUBMISSION STEP** | If permitted, upload `code/`, `code/results.json`, `requirements.txt`, and `reproduce.sh` as supplementary/reproducibility files. |
| Cover letter and portal metadata | **SUBMISSION STEP** | Complete title, article type, author declarations, suggested reviewers, and other journal-specific fields in the submission portal. |

## Items that cannot be finalized without the target journal or authors

1. Confirm the exact Springer Nature journal and article type.
2. Check that journal's required `sn-jnl` reference-style option, abstract limit,
   manuscript-length limit, artwork rules, and supplementary-file policy.
3. Obtain both authors' approval of author order, contributions, declarations,
   and the final manuscript.
4. Optionally archive the code and result data in Zenodo or another repository
   and replace the reasonable-request statement with a permanent DOI.

## Overall status

**Technically ready for journal-specific alignment.** The general Springer
Nature template, compilation, statistics, references, declarations, and visual
layout are covered. Final submission readiness depends on the selected
journal's Instructions for Authors and both authors' confirmation of the
authorship and declaration statements.
