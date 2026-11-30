# Overleaf IEEE Conference LaTeX Project

This folder is a complete, self-contained **IEEEtran** two-column conference LaTeX project ready for direct upload and compilation in **Overleaf**.

## Project Contents

```text
Overleaf_IEEE_RUL_Paper/
├── main.tex           # Complete IEEE two-column research paper source
├── references.bib     # Verified BibTeX bibliography (12 references)
├── README.md          # Overleaf upload & compilation instructions
└── figures/           # All 300-DPI PNG experimental plots
    ├── fig1_system_architecture.png
    ├── fig2_methodology_flowchart.png
    ├── fig3_dataset_structure.png
    ├── fig4_rul_distribution.png
    ├── fig5_sensor_degradation_trends.png
    ├── fig6_model_comparison.png
    ├── fig7_actual_vs_predicted.png
    ├── fig8_residual_analysis.png
    └── fig9_feature_importance.png
```

*(Note: Figures 1 and 2 are rendered natively as crisp vector diagrams inside `main.tex` using **TikZ**, while Figures 3–9 use the genuine experimental PNG charts in `figures/`.)*

## How to Upload & Compile in Overleaf

1. Open [Overleaf](https://www.overleaf.com/) and sign in.
2. Click **New Project** → **Upload Project** (or create a **Blank Project** and upload the files).
3. Upload `main.tex`, `references.bib`, and the `figures/` folder (keeping `figures/` as a subfolder so `figures/*.png` paths resolve).
4. Open **Menu** (top-left) in Overleaf and verify:
   - **Compiler:** `pdfLaTeX`
   - **Main document:** `main.tex`
5. Click **Recompile**. Overleaf automatically runs `pdflatex` + `bibtex` + `pdflatex` to generate the two-column IEEE conference PDF.

## Formatting Details

- Document class: `\documentclass[conference]{IEEEtran}` (official two-column IEEE conference layout).
- First page layout: Centered Title → Author (`Ande Naga Subramanyam`) → Department (`Department of Computer Science and Engineering`) → Institution (`Lovely Professional University, Punjab, India`) → Email → Abstract → Index Terms → Section I (Introduction).
- Running headers and footers: Disabled (`\pagestyle{empty}` and `\thispagestyle{empty}`).
