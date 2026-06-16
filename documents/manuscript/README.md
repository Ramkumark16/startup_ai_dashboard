Manuscript helper files

1) Generate figures

Run this from the project root (activate your virtualenv first):

```bash
python manuscript/generate_figures.py
```

This will create PNG files under `manuscript/figures/` used by `ieee_manuscript.tex`.

2) Overleaf

To upload to Overleaf, create a new project and upload:
- `ieee_manuscript.tex`
- `references.bib`
- the files in `manuscript/figures/` (after generating them)

3) PDF generation locally

If you have a LaTeX toolchain installed (TeX Live, MikTeX), run:

```bash
cd manuscript
pdflatex ieee_manuscript.tex
bibtex ieee_manuscript
pdflatex ieee_manuscript.tex
pdflatex ieee_manuscript.tex
```

Adjust commands if using `latexmk` or Overleaf.
