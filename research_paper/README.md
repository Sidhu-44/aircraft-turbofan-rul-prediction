# IEEE Research Paper: Aircraft Turbofan Engine RUL Prediction Using Machine Learning

This directory contains the complete publication-quality research paper, LaTeX sources, figures, Word document, and BibTeX citations prepared for the project:

**"Aircraft Turbofan Engine Remaining Useful Life Prediction Using Machine Learning-Based Predictive Maintenance"**

**Author:** Ande Naga Subramanyam  
**Department:** Department of Computer Science and Engineering  
**Institution:** Lovely Professional University, Punjab, India  
**Contact:** `ande.subramanyam@lpu.in`

---

## 1. Directory Structure & Generated Deliverables

```
research_paper/
├── IEEE_RUL_Research_Paper.pdf       # Formatted PDF document
├── IEEE_RUL_Research_Paper.docx      # Microsoft Word version
├── IEEE_RUL_Research_Paper.tex       # Official IEEEtran LaTeX conference source
├── references.bib                    # Verified BibTeX citations with IEEE DOIs
├── README.md                         # Compilation instructions and research audit
└── figures/                          # 9 high-resolution experimental diagrams & plots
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

---

## 2. Compilation Instructions

### Compiling LaTeX to PDF (`IEEE_RUL_Research_Paper.tex`)
If you have a LaTeX distribution installed (such as TeX Live, MiKTeX, or Overleaf):

1. **Local Compilation (pdflatex / bibtex):**
   ```bash
   pdflatex IEEE_RUL_Research_Paper.tex
   bibtex IEEE_RUL_Research_Paper
   pdflatex IEEE_RUL_Research_Paper.tex
   pdflatex IEEE_RUL_Research_Paper.tex
   ```
2. **Overleaf:**
   - Create a new blank project in Overleaf.
   - Upload `IEEE_RUL_Research_Paper.tex`, `references.bib`, and the entire `figures/` folder.
   - Click **Recompile**.

### Re-generating DOCX or PDF via Python Scripts
The root workspace includes two automated generation scripts:
* `build_docx.py`: Generates `IEEE_RUL_Research_Paper.docx` using `python-docx`.
* `build_pdf.py`: Generates `IEEE_RUL_Research_Paper.pdf` using `reportlab`.

Run from workspace root:
```powershell
backend\venv\Scripts\python build_docx.py
backend\venv\Scripts\python build_pdf.py
```

---

## 3. Research Integrity & Originality Audit

* **Genuine Metrics Only:**
  * All validation numbers (LR: 19.63, RF: 16.25, GBR: 16.05, XGBoost: 16.03 cycles) and held-out test results (RMSE: 18.06 cycles, MAE: 13.19 cycles, $R^2$: 0.8111, PHM08: 885.22) were extracted directly from the actual serialized model metadata (`models/model_metadata_FD001.json`).
  * No synthetic or fabricated evaluation metrics were used.
* **Leakage-Free Validation Strategy:**
  * Uses strict engine-wise group splitting (80 training engines, 20 validation engines).
* **Citations & Literature:**
  * All 12 citations in `references.bib` are real, verified academic publications with valid IEEE / ACM / Elsevier DOIs.
