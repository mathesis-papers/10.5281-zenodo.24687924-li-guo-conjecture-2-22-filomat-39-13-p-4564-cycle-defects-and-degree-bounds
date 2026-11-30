# Li–Guo Conjecture 2.22 (Filomat 39:13, p. 4564)

The note gives the triangle counterexample, exact formulas for all graphs
of maximum degree two, a degree-defect trace certificate, and a sharp bound
when each nonisolated vertex has degree at least three. It proves that C5
is the unique positive-degree regular exception to Li–Guo Corollary 2.19.
The posing source is Li and Guo, *Filomat* 39:13 (2025), 4551–4564,
DOI `10.2298/FIL2513551L`. The pentagon counterexamples and corrected
component reduction are credited to Kerem Özdemir, October 26, 2026,
DOI `10.5281/zenodo.23669771`.

## Files and reproduction

- `note.tex`: self-contained LaTeX with an embedded bibliography.
- `note.pdf`: typeset note.
- `verify.py`: Python 3 standard-library calculations.
- `checks.json`: expected calculation output.
- `metadata.json`: scientific description, authors, license and declaration link.

Build with **Tectonic 0.17.0**:

```sh
tectonic note.tex
```

Alternatively use `pdflatex note.tex` twice. No external bibliography file or
BibTeX pass is needed. The TeX uses `geometry`, `amsmath`, `amssymb`, `amsthm`,
`booktabs`, `array`, `fontenc`, `lmodern` and `hyperref`.

Run the calculations:

```sh
python3 verify.py > actual-checks.json
```

Compare the exact fields with `checks.json`; the last digits of the binary64
maximum error can depend on the platform's mathematical library.
The characteristic polynomials and rational comparisons use exact arithmetic.
The cycle comparisons use binary64 arithmetic for orders 3 through 200,
and path comparisons for orders 2 through 200, with absolute tolerance
`1e-10`. Every disjoint union of cycles of total order at most 20 is checked
against the top-two bound, together with individual cycles through order 200.
Exact rational calculations check the degree-defect identity on every
nonempty labeled graph through six vertices. These finite comparisons
supplement the written all-orders proofs; they are not their hypotheses.

## Mathematical coverage

The pinned declaration `LiGuoDegreeSequenceRefutation.result` proves the
negation of the universal signless inequality through the triangle values
4 and 3. Its source and the matrix/spectrum definition source are linked in
the PDF. The cycle and sparse-component formulas, degree-defect certificate,
minimum-degree theorem, equality classification, regular-graph exception
classification and sibling consequences are written proofs. The source archive contains
the source and calculation materials listed above, with the PDF supplied
separately.

The source-item table identifies the sibling refutations and corrected component
lemma as reproofs of Özdemir (2026), the path and Laplacian-cycle results as
reproofs of Li–Guo (2025), and the strongly regular and two-eigenvalue results
as reproofs and extensions of Li–Guo (2025). The C5 exception is credited to
Özdemir; the complete positive-degree regular classification is proved here.

## Authors and license

Haobo Ma — ChronoAI Pte Ltd, Singapore.

Wenlin Zhang — National University of Singapore; ChronoAI Pte Ltd, Singapore.

Creative Commons Attribution 4.0 International (CC BY 4.0; `cc-by-4.0`).
