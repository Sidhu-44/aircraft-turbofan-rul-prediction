import os
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            super().showPage()
        super().save()

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Times-Roman", 8)
        self.setFillColor(colors.HexColor("#475569"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 11 * inch - 36, "A. N. SUBRAMANYAM: AIRCRAFT TURBOFAN ENGINE RUL PREDICTION USING MACHINE LEARNING")
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.5)
            self.line(54, 11 * inch - 40, 8.5 * inch - 54, 11 * inch - 40)
            
        # Footer
        footer_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 54, 32, footer_text)
        self.drawString(54, 32, "IEEE Predictive Maintenance Technical Report Series | C-MAPSS Benchmark")
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(54, 42, 8.5 * inch - 54, 42)
        self.restoreState()

def build_pdf():
    pdf_path = Path("research_paper/IEEE_RUL_Research_Paper.pdf")
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=20,
        leading=24,
        alignment=1, # Center
        textColor=colors.HexColor('#0f172a'),
        spaceAfter=12
    )

    author_style = ParagraphStyle(
        'AuthorStyle',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=11,
        leading=14,
        alignment=1,
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=3
    )

    affil_style = ParagraphStyle(
        'AffilStyle',
        parent=styles['Normal'],
        fontName='Times-Italic',
        fontSize=9.5,
        leading=13,
        alignment=1,
        textColor=colors.HexColor('#334155'),
        spaceAfter=14
    )

    abstract_style = ParagraphStyle(
        'AbstractBody',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=9,
        leading=12.5,
        alignment=4, # Justify
        textColor=colors.HexColor('#0f172a'),
        spaceAfter=8,
        leftIndent=18,
        rightIndent=18
    )

    h1_style = ParagraphStyle(
        'SecH1',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor('#0f172a'),
        spaceBefore=14,
        spaceAfter=4,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SecH2',
        parent=styles['Normal'],
        fontName='Times-BoldItalic',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor('#1e293b'),
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True
    )

    p_style = ParagraphStyle(
        'BodyP',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=9.5,
        leading=13,
        alignment=4, # Justify
        textColor=colors.HexColor('#1e293b'),
        spaceAfter=5
    )

    eq_style = ParagraphStyle(
        'EqStyle',
        parent=styles['Normal'],
        fontName='Times-Italic',
        fontSize=9.5,
        leading=13,
        alignment=1, # Center
        textColor=colors.HexColor('#090d16'),
        spaceBefore=4,
        spaceAfter=4
    )

    cap_style = ParagraphStyle(
        'CaptionStyle',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=8.5,
        leading=11,
        alignment=1,
        textColor=colors.HexColor('#1e293b'),
        spaceBefore=4,
        spaceAfter=10
    )

    table_title_style = ParagraphStyle(
        'TableTitleStyle',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=8.5,
        leading=11,
        alignment=1,
        textColor=colors.HexColor('#0f172a'),
        spaceBefore=8,
        spaceAfter=4
    )

    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=8,
        leading=10,
        alignment=1
    )

    table_cell_left = ParagraphStyle(
        'TableCellL',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=8,
        leading=10,
        alignment=0
    )

    table_cell_bold = ParagraphStyle(
        'TableCellB',
        parent=styles['Normal'],
        fontName='Times-Bold',
        fontSize=8,
        leading=10,
        alignment=1
    )

    ref_style = ParagraphStyle(
        'RefStyle',
        parent=styles['Normal'],
        fontName='Times-Roman',
        fontSize=8,
        leading=10.5,
        alignment=4,
        leftIndent=16,
        firstLineIndent=-16,
        spaceAfter=3
    )

    story = []

    # Title & Authors
    story.append(Paragraph("Aircraft Turbofan Engine Remaining Useful Life Prediction Using Machine Learning-Based Predictive Maintenance", title_style))
    story.append(Paragraph("Ande Naga Subramanyam", author_style))
    story.append(Paragraph("Department of Computer Science and Engineering<br/>Lovely Professional University, Punjab, India<br/>Email: ande.subramanyam@lpu.in", affil_style))

    # Abstract Box
    abstract_text = (
        "<b><i>Abstract</i>— Continuous physical degradation of commercial turbofan engines under extreme thermodynamic "
        "and mechanical stresses presents significant operational hazards and prohibitive unscheduled maintenance expenditures. "
        "Accurate prognostic estimation of Remaining Useful Life (RUL) enables proactive depot-level maintenance scheduling prior "
        "to functional catastrophic failures. In this work, an end-to-end predictive maintenance architecture is developed and "
        "empirically validated using the benchmark NASA Commercial Modular Aero-Propulsion System Simulation (C-MAPSS) degradation "
        "datasets (FD001 and FD002). To eliminate the ubiquitous risk of temporal data leakage prevalent in row-wise splitting, an "
        "engine-wise group validation strategy is strictly enforced alongside causal rolling-window feature transformations "
        "(window size <i>W</i>=5) capturing progressive sensor drift, variance shifts, and short-term degradation deltas. A piecewise-linear "
        "target degradation profile with a saturation ceiling of 125 cycles is formulated to prevent regression models from fitting "
        "uninformative stochastic noise during initial healthy operating regimes. Four supervised learning algorithms—Ordinary Least "
        "Squares Linear Regression, Random Forest, Gradient Boosting, and Extreme Gradient Boosting (XGBoost)—are systematically "
        "benchmarked using identical cross-validation partitions. On the single-regime FD001 benchmark, the tuned XGBoost regressor attains "
        "the superior validation score (Root Mean Squared Error of 16.03 cycles, Mean Absolute Error of 11.31 cycles, and <i>R</i><sup>2</sup> of 0.8523), "
        "achieving a held-out competition test RMSE of 18.06 cycles, MAE of 13.19 cycles, and an asymmetric NASA PHM08 score of 885.22 across 100 "
        "blind test engines evaluated at their final operational cycles. For the multi-regime FD002 dataset comprising six complex flight conditions "
        "and 259 held-out test engines, regularized linear modeling demonstrated optimal global generalization (test RMSE of 31.07 cycles, MAE of 22.30 cycles). "
        "The trained inference pipelines and explainability drivers are operationalized within an asynchronous FastAPI backend and a responsive "
        "React-based diagnostic dashboard.</b>"
    )
    story.append(Paragraph(abstract_text, abstract_style))
    story.append(Paragraph("<b><i>Keywords</i>— Remaining Useful Life, Predictive Maintenance, Turbofan Engine, NASA C-MAPSS, XGBoost, Gradient Boosting, Machine Learning, Telemetry Prognostics.</b>", abstract_style))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#94a3b8"), spaceAfter=10))

    # Section I: Introduction
    story.append(Paragraph("I. INTRODUCTION", h1_style))
    story.append(Paragraph(
        "Aeronautical propulsion systems represent one of the most critical and capital-intensive assets in civil and defense aviation. "
        "Modern high-bypass commercial turbofan engines operate continuously under hostile operational environments characterized by elevated "
        "gas-path temperatures exceeding 1400°C, high rotational rotor speeds exceeding 10,000 rpm, and substantial aerodynamic pressure gradients [1]. "
        "Under these demanding regimes, core rotating and stationary aerothermal components inevitably undergo continuous physical wear, fatigue crack propagation, "
        "tip clearance erosion, and thermal degradation.", p_style
    ))
    story.append(Paragraph(
        "Traditional aviation maintenance protocols predominantly rely on two conventional paradigms: reactive (corrective) maintenance and scheduled "
        "(preventive) interval-based maintenance. Reactive maintenance, which repairs subsystems following an in-service failure, is inadmissible in "
        "aeronautics due to catastrophic safety risks associated with in-flight shutdowns (IFSD) or uncontained compressor/turbine disk fractures. "
        "Conversely, preventive interval-based overhauls mandate servicing or replacing components at predetermined flight hour or cycle thresholds "
        "regardless of actual internal degradation. While safe, fixed-interval maintenance is economically sub-optimal, discarding components with significant "
        "safe operational life remaining while remaining vulnerable to premature anomalies arising from anomalous operational duty cycles.", p_style
    ))
    story.append(Paragraph(
        "Predictive maintenance (PdM) powered by data-driven machine learning (ML) has emerged as the definitive paradigm to resolve this dichotomy. "
        "By processing high-frequency continuous multivariate telemetry streams captured by onboard Full Authority Digital Engine Control (FADEC) sensors, "
        "predictive algorithms can detect nascent sub-assembly degradation and estimate the Remaining Useful Life (RUL)—defined as the residual operational "
        "flight cycles an engine can safely navigate before crossing critical structural safety margins.", p_style
    ))
    story.append(Paragraph(
        "The primary objective of this research is to design, implement, empirically benchmark, and deploy a robust machine learning system for turbofan "
        "engine RUL estimation using the NASA C-MAPSS simulation datasets. The core contributions of this study are: (1) an engine-wise group partitioning "
        "protocol eliminating cross-cycle temporal data leakage; (2) causal rolling feature engineering generating time-lagged moving averages, variances, "
        "and short-term deltas; (3) systematic multi-algorithm benchmarking across linear and non-linear ensemble paradigms; (4) dual-dataset comparative analysis "
        "contrasting sea-level dynamics (FD001) with multi-regime dynamics (FD002); and (5) end-to-end full-stack integration connecting trained model artifacts "
        "with an asynchronous FastAPI backend and an interactive React diagnostic visualizer.", p_style
    ))

    # Fig 1
    story.append(Spacer(1, 4))
    story.append(Image("research_paper/figures/fig1_system_architecture.png", width=6.8*inch, height=2.5*inch))
    story.append(Paragraph("Fig. 1. Overall end-to-end predictive maintenance system architecture: from raw NASA C-MAPSS multivariate telemetry ingestion, leakage-free feature engineering, and model cross-validation to persistent production deployment via FastAPI and React visualizer.", cap_style))

    # Section II: Related Work
    story.append(Paragraph("II. RELATED WORK", h1_style))
    story.append(Paragraph(
        "Data-driven prognostics and health management (PHM) for aerospace assets has advanced substantially over the past two decades, catalyzed by the "
        "public release of the NASA C-MAPSS benchmark dataset by Saxena and Goebel [1], [2]. Frederick et al. [12] established the foundational aerothermal "
        "simulation model capable of generating synthetic run-to-failure degradation trajectories under variable flight envelopes.", p_style
    ))
    story.append(Paragraph(
        "Early prognostic approaches concentrated on classical statistical filtering, Wiener processes, and Kalman filtering to estimate health indices [8]. "
        "However, these physics-based or statistical state-space techniques often struggle to capture complex non-linear multivariate interactions across "
        "dozens of aerodynamic gas-path sensors without restrictive assumptions regarding degradation dynamics.", p_style
    ))
    story.append(Paragraph(
        "Consequently, research pivoted toward machine learning and deep learning methodologies. Ramasso and Saxena [5] conducted an exhaustive performance "
        "review of prognostic methods across C-MAPSS subsets, establishing that tree ensembles and support vector regressors consistently deliver competitive "
        "accuracy when paired with informed feature engineering. Breiman's Random Forests [10] and Friedman's Gradient Boosting Machines [11] demonstrated "
        "marked resilience against sensor collinearity and noise. Chen and Guestrin [3] introduced XGBoost, an optimized distributed gradient boosting library "
        "implementing second-order Taylor expansion approximations and explicit algorithmic regularization, which has proven exceptionally potent across "
        "prognostic benchmarks. Deep learning networks, such as LSTMs [6] and CNNs [7], achieve competitive scores but often suffer from parameter overhead and "
        "black-box opacity that impedes operational certification.", p_style
    ))

    # Section III: Dataset Description
    story.append(Paragraph("III. DATASET DESCRIPTION", h1_style))
    story.append(Paragraph(
        "The experimental validation in this work is conducted using the NASA C-MAPSS Turbofan Engine Degradation Simulation Dataset [1]. The dataset captures "
        "simulated operational lifecycles of commercial-scale dual-spool turbofan engines operating under standard atmospheric conditions until failure. "
        "The primary dataset under investigation is FD001 (sea-level, single flight condition, high-pressure compressor degradation), and the secondary benchmark "
        "is FD002 (six dynamic operating conditions spanning altitudes from 0 to 42,000 ft, Mach 0.0 to 0.84, and TRA from 20° to 100°).", p_style
    ))

    # Fig 3
    story.append(Spacer(1, 4))
    story.append(Image("research_paper/figures/fig3_dataset_structure.png", width=6.2*inch, height=2.2*inch))
    story.append(Paragraph("Fig. 2. Structural breakdown of the 26 columnar variables comprising the NASA C-MAPSS telemetry files.", cap_style))

    # Table 1
    t1_data = [
        [Paragraph("<b>Dataset Attribute</b>", table_cell_bold), Paragraph("<b>Subset FD001</b>", table_cell_bold), Paragraph("<b>Subset FD002</b>", table_cell_bold)],
        [Paragraph("Operating Regimes", table_cell_left), Paragraph("1 (Sea Level)", table_cell), Paragraph("6 (Multi-Regime)", table_cell)],
        [Paragraph("Fault Modes", table_cell_left), Paragraph("1 (HPC Wear)", table_cell), Paragraph("1 (HPC Wear)", table_cell)],
        [Paragraph("Training Fleet (Engines)", table_cell_left), Paragraph("100", table_cell), Paragraph("260", table_cell)],
        [Paragraph("Training Observations (Cycles)", table_cell_left), Paragraph("20,631", table_cell), Paragraph("53,759", table_cell)],
        [Paragraph("Testing Fleet (Engines)", table_cell_left), Paragraph("100", table_cell), Paragraph("259", table_cell)],
        [Paragraph("Testing Observations (Cycles)", table_cell_left), Paragraph("13,096", table_cell), Paragraph("33,991", table_cell)],
        [Paragraph("Ground Truth RUL Labels", table_cell_left), Paragraph("100 values", table_cell), Paragraph("259 values", table_cell)],
        [Paragraph("Total Columns", table_cell_left), Paragraph("26", table_cell), Paragraph("26", table_cell)]
    ]
    t1 = Table(t1_data, colWidths=[2.2*inch, 2.0*inch, 2.0*inch])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e2e8f0')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(Paragraph("TABLE I: NASA C-MAPSS Benchmark Dataset Specifications", table_title_style))
    story.append(t1)

    # Section IV: Proposed Methodology
    story.append(Paragraph("IV. PROPOSED METHODOLOGY", h1_style))
    story.append(Paragraph(
        "The end-to-end prognostic workflow follows a structured sequence: dataset ingestion, mathematical RUL ground-truth reconstruction, "
        "leakage-free causal feature engineering, engine-wise validation partitioning, multi-model optimization, and test-set benchmarking.", p_style
    ))

    # Fig 2 Flowchart
    story.append(Spacer(1, 4))
    story.append(Image("research_paper/figures/fig2_methodology_flowchart.png", width=6.2*inch, height=3.2*inch))
    story.append(Paragraph("Fig. 3. Methodological flowchart detailing dataset ingestion, piecewise-linear target construction, causal feature extraction, engine-wise validation, and production inference.", cap_style))

    story.append(Paragraph("A. Ground-Truth RUL Formulation", h2_style))
    story.append(Paragraph(
        "In the run-to-failure training fleet, each engine <i>u</i> operates from cycle <i>t</i>=1 until terminal failure at cycle <i>T</i><sub>max</sub>(<i>u</i>). "
        "The uncapped physical ground-truth RUL is formulated as:", p_style
    ))
    story.append(Paragraph("RUL<sub>raw</sub>(<i>u</i>, <i>t</i>) = <i>T</i><sub>max</sub>(<i>u</i>) − <i>t</i>", eq_style))
    story.append(Paragraph(
        "For held-out test engines, sensor histories are truncated at an observed cycle <i>T</i><sub>last</sub>(<i>u</i>). NASA provides a ground-truth vector "
        "in RUL_FD001.txt, enabling cycle-level ground truth reconstruction via:", p_style
    ))
    story.append(Paragraph("RUL<sub>test</sub>(<i>u</i>, <i>t</i>) = <i>T</i><sub>last</sub>(<i>u</i>) − <i>t</i> + RUL<sub>final</sub>(<i>u</i>)", eq_style))

    story.append(Paragraph("B. Piecewise-Linear Target Capping", h2_style))
    story.append(Paragraph(
        "During initial operational cycles, physical wear is negligible. Fitting an unconstrained model to distinguish between 280 cycles and 220 cycles "
        "based on identical healthy sensor readings forces the model to fit sensor noise. To resolve this, a piecewise-linear target profile saturated "
        "at <i>R</i><sub>cap</sub> = 125 cycles is applied:", p_style
    ))
    story.append(Paragraph("<i>y</i>(<i>u</i>, <i>t</i>) = min(RUL<sub>raw</sub>(<i>u</i>, <i>t</i>), 125)", eq_style))

    # Fig 4
    story.append(Spacer(1, 4))
    story.append(Image("research_paper/figures/fig4_rul_distribution.png", width=4.8*inch, height=2.6*inch))
    story.append(Paragraph("Fig. 4. Empirical distribution of raw linear degradation vs. the 125-cycle piecewise-linear capped target in the training fleet.", cap_style))

    story.append(Paragraph("C. Causal Rolling Feature Engineering", h2_style))
    story.append(Paragraph(
        "To filter stochastic sensor noise and capture degradation dynamics without future leakage, a causal sliding window of size <i>W</i>=5 cycles is "
        "applied per engine. Three transformations are extracted per active sensor channel: (1) Rolling Mean representing smoothed central tendency, "
        "(2) Rolling Standard Deviation capturing dynamic instability, and (3) Instantaneous Degradation Delta capturing drift relative to recent baseline. "
        "This yields a final engineered representation of 68 features for FD001.", p_style
    ))

    # Fig 5
    story.append(Spacer(1, 4))
    story.append(Image("research_paper/figures/fig5_sensor_degradation_trends.png", width=6.2*inch, height=3.8*inch))
    story.append(Paragraph("Fig. 5. Multivariate degradation trajectories across operating cycles for representative training engines (Units 1, 2, and 3) across critical gas-path sensors (s2, s4, s7, s11).", cap_style))

    # Section V: Machine Learning Models
    story.append(Paragraph("V. MACHINE LEARNING MODELS", h1_style))
    story.append(Paragraph(
        "Four supervised regression algorithms representing distinct mathematical paradigms were trained and evaluated: (1) Ordinary Least Squares Linear Regression, "
        "(2) Random Forest Regressor (100 bootstrap trees, depth 12), (3) Gradient Boosting Regressor (100 sequential boosting stages, learning rate 0.08), and "
        "(4) Extreme Gradient Boosting (XGBoost) implementing second-order Taylor expansions and explicit leaf regularization.", p_style
    ))

    # Section VI: Experimental Setup
    story.append(Paragraph("VI. EXPERIMENTAL SETUP", h1_style))
    story.append(Paragraph(
        "To eliminate temporal data leakage, an engine-wise group partitioning scheme (80 training engines, 20 validation engines) was enforced using seed 42. "
        "Performance was quantified via Root Mean Squared Error (RMSE), Mean Absolute Error (MAE), Coefficient of Determination (<i>R</i><sup>2</sup>), and the official "
        "NASA PHM08 asymmetric scoring metric which penalizes late predictions (<i>d</i> ≥ 0) exponentially harder than early predictions (<i>d</i> &lt; 0):", p_style
    ))
    story.append(Paragraph("<i>d<sub>i</sub></i> = <i>ŷ<sub>i</sub></i> − <i>y<sub>i</sub></i>, &nbsp;&nbsp; <i>S</i> = Σ <i>s<sub>i</sub></i>, where <i>s<sub>i</sub></i> = exp(−<i>d<sub>i</sub></i>/13) − 1 (if <i>d<sub>i</sub></i> &lt; 0), else exp(<i>d<sub>i</sub></i>/10) − 1", eq_style))

    # Section VII: Results & Performance Evaluation
    story.append(Paragraph("VII. RESULTS AND PERFORMANCE EVALUATION", h1_style))
    
    # Table VI
    t6_data = [
        [Paragraph("<b>Algorithm</b>", table_cell_bold), Paragraph("<b>Val RMSE (Cycles)</b>", table_cell_bold), Paragraph("<b>Val MAE (Cycles)</b>", table_cell_bold), Paragraph("<b>Val R<sup>2</sup></b>", table_cell_bold), Paragraph("<b>PHM08 Score</b>", table_cell_bold)],
        [Paragraph("Linear Regression", table_cell_left), Paragraph("19.6303", table_cell), Paragraph("15.6025", table_cell), Paragraph("0.7786", table_cell), Paragraph("26,257.08", table_cell)],
        [Paragraph("Random Forest", table_cell_left), Paragraph("16.2527", table_cell), Paragraph("11.4115", table_cell), Paragraph("0.8482", table_cell), Paragraph("33,641.71", table_cell)],
        [Paragraph("Gradient Boosting", table_cell_left), Paragraph("16.0545", table_cell), Paragraph("11.3397", table_cell), Paragraph("0.8519", table_cell), Paragraph("31,110.56", table_cell)],
        [Paragraph("<b>XGBoost (Selected)</b>", table_cell_left), Paragraph("<b>16.0299</b>", table_cell), Paragraph("<b>11.3078</b>", table_cell), Paragraph("<b>0.8523</b>", table_cell), Paragraph("<b>31,288.44</b>", table_cell)]
    ]
    t6 = Table(t6_data, colWidths=[1.8*inch, 1.4*inch, 1.4*inch, 1.0*inch, 1.4*inch])
    t6.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e2e8f0')),
        ('BACKGROUND', (0,4), (-1,4), colors.HexColor('#dcfce7')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(Paragraph("TABLE II: Validation Benchmark Performance (20 Held-Out Engines, FD001)", table_title_style))
    story.append(t6)

    # Fig 6
    story.append(Spacer(1, 4))
    story.append(Image("research_paper/figures/fig6_model_comparison.png", width=5.5*inch, height=2.8*inch))
    story.append(Paragraph("Fig. 6. Validation error comparison (RMSE and MAE in operating cycles) across the four evaluated regression algorithms on FD001.", cap_style))

    # Table VII: Held-out Test
    t7_data = [
        [Paragraph("<b>Evaluation Metric</b>", table_cell_bold), Paragraph("<b>XGBoost Production Performance</b>", table_cell_bold)],
        [Paragraph("Test Root Mean Squared Error (RMSE)", table_cell_left), Paragraph("<b>18.0603 cycles</b>", table_cell)],
        [Paragraph("Test Mean Absolute Error (MAE)", table_cell_left), Paragraph("<b>13.1929 cycles</b>", table_cell)],
        [Paragraph("Test Coefficient of Determination (R<sup>2</sup>)", table_cell_left), Paragraph("<b>0.8111</b>", table_cell)],
        [Paragraph("Official NASA PHM08 Asymmetric Score", table_cell_left), Paragraph("<b>885.22</b>", table_cell)],
        [Paragraph("Total Blind Test Engines Evaluated", table_cell_left), Paragraph("100 engines", table_cell)]
    ]
    t7 = Table(t7_data, colWidths=[3.5*inch, 2.5*inch])
    t7.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e2e8f0')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(Paragraph("TABLE III: Official Held-Out Test Evaluation Results (Final Cycle, N=100)", table_title_style))
    story.append(t7)

    # Fig 7 & Fig 8
    story.append(Spacer(1, 4))
    story.append(Image("research_paper/figures/fig7_actual_vs_predicted.png", width=5.0*inch, height=3.2*inch))
    story.append(Paragraph("Fig. 7. Actual ground-truth RUL vs. predicted RUL for all 100 NASA held-out test engines evaluated at their final recorded operating cycle.", cap_style))

    story.append(Spacer(1, 4))
    story.append(Image("research_paper/figures/fig8_residual_analysis.png", width=6.2*inch, height=2.6*inch))
    story.append(Paragraph("Fig. 8. Residual analysis across the 100 held-out test engines: (left) residuals plotted against actual RUL, (right) residual distribution histogram.", cap_style))

    # Fig 9
    story.append(Spacer(1, 4))
    story.append(Image("research_paper/figures/fig9_feature_importance.png", width=5.5*inch, height=3.0*inch))
    story.append(Paragraph("Fig. 9. Top 10 feature drivers ranked by relative importance in the production XGBoost model.", cap_style))

    # Multi-Dataset & Lit Table
    t8_data = [
        [Paragraph("<b>Performance Metric</b>", table_cell_bold), Paragraph("<b>FD001 (Sea Level)</b>", table_cell_bold), Paragraph("<b>FD002 (6 Regimes)</b>", table_cell_bold)],
        [Paragraph("Active Channels", table_cell_left), Paragraph("16 features", table_cell), Paragraph("24 features", table_cell)],
        [Paragraph("Best Model", table_cell_left), Paragraph("XGBoost", table_cell), Paragraph("Linear Regression", table_cell)],
        [Paragraph("Validation RMSE", table_cell_left), Paragraph("16.03 cycles", table_cell), Paragraph("20.08 cycles", table_cell)],
        [Paragraph("Held-Out Test RMSE", table_cell_left), Paragraph("<b>18.06 cycles</b>", table_cell), Paragraph("<b>31.07 cycles</b>", table_cell)],
        [Paragraph("Held-Out Test MAE", table_cell_left), Paragraph("<b>13.19 cycles</b>", table_cell), Paragraph("<b>22.30 cycles</b>", table_cell)],
        [Paragraph("NASA PHM08 Score", table_cell_left), Paragraph("<b>885.22</b>", table_cell), Paragraph("<b>19,320.33</b>", table_cell)]
    ]
    t8 = Table(t8_data, colWidths=[2.4*inch, 2.0*inch, 2.0*inch])
    t8.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e2e8f0')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(Paragraph("TABLE IV: Multi-Dataset Performance Benchmark (FD001 vs. FD002)", table_title_style))
    story.append(t8)

    # Section VIII: System Architecture
    story.append(Paragraph("VIII. SYSTEM ARCHITECTURE AND IMPLEMENTATION", h1_style))
    story.append(Paragraph(
        "The machine learning pipeline is fully operationalized as a decoupled web application. The backend is engineered using FastAPI, "
        "providing asynchronous non-blocking request handling, Pydantic data contract validation, dual-dataset artifact caching, and SQLite "
        "prediction persistence. The frontend is built using React 18, Vite, and Tailwind CSS, rendering responsive fleet health distribution cards, "
        "dual-axis degradation curves, interactive correlation heatmaps, and single/batch inference with live SHAP attribution displays.", p_style
    ))

    # Section IX, X, XI
    story.append(Paragraph("IX. DISCUSSION", h1_style))
    story.append(Paragraph(
        "The experimental results establish that gradient boosted decision trees paired with causal rolling feature engineering achieve predictive fidelity "
        "competitive with deep neural architectures while requiring a fraction of computational training time and offering full explainability. Removing "
        "invariant channels eliminated numerical rank deficiency. On FD002, the performance divergence highlighted the necessity of operating regime "
        "normalization when managing dynamic multi-envelope telemetry.", p_style
    ))

    story.append(Paragraph("X. LIMITATIONS AND FUTURE SCOPE", h1_style))
    story.append(Paragraph(
        "Operational limitations include reliance on simulated C-MAPSS data lacking stochastic environmental debris anomalies and the heuristic selection of "
        "the 125-cycle capping saturation. Future research will explore adaptive thresholding, Bayesian uncertainty quantification, and edge hardware benchmarking.", p_style
    ))

    story.append(Paragraph("XI. CONCLUSION", h1_style))
    story.append(Paragraph(
        "This study developed and validated a full-stack predictive maintenance system for aircraft turbofan RUL estimation. By enforcing engine-wise "
        "group partitioning, temporal leakage was eliminated across 20,631 cycles. The resulting XGBoost model achieved a competition test RMSE of 18.06 cycles "
        "and a PHM08 score of 885.22 across 100 blind test engines. Low-pressure turbine outlet temperature and compressor static pressure were identified "
        "as the primary degradation drivers, establishing a reproducible and transparent framework for aeronautical fleet health monitoring.", p_style
    ))

    # References
    story.append(Paragraph("REFERENCES", h1_style))
    refs = [
        "[1] A. Saxena, K. Goebel, D. Simon, and N. Eklund, 'Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation,' in <i>2008 International Conference on Prognostics and Health Management</i>, IEEE, 2008, pp. 1–9, doi: 10.1109/PHM.2008.4578634.",
        "[2] A. Saxena and K. Goebel, 'PHM08 Challenge Data Set,' NASA Ames Prognostics Data Repository, NASA Ames Research Center, Moffett Field, CA, 2008.",
        "[3] T. Chen and C. Guestrin, 'XGBoost: A Scalable Tree Boosting System,' in <i>Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining</i>, 2016, pp. 785–794, doi: 10.1145/2939672.2939785.",
        "[4] S. M. Lundberg and S.-I. Lee, 'A Unified Approach to Interpreting Model Predictions,' in <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, vol. 30, 2017, pp. 4765–4774.",
        "[5] E. Ramasso and A. Saxena, 'Performance Benchmarking and Analysis of Prognostic Methods for CMAPSS Datasets,' <i>International Journal of Prognostics and Health Management</i>, vol. 5, no. 2, pp. 1–15, 2014.",
        "[6] S. Zheng, K. Ristovski, A. Farahat, and C. Gupta, 'Long Short-Term Memory Network for Remaining Useful Life estimation,' in <i>2017 IEEE International Conference on Prognostics and Health Management (ICPHM)</i>, IEEE, 2017, pp. 88–95, doi: 10.1109/ICPHM.2017.7998311.",
        "[7] X. Li, Q. Ding, and J.-Q. Sun, 'Remaining Useful Life Estimation in Prognostics Using Deep Convolutional Neural Networks,' <i>Reliability Engineering & System Safety</i>, vol. 172, pp. 1–11, 2018, doi: 10.1016/j.ress.2017.11.021.",
        "[8] A. Mosallam, K. Medjaher, and N. Zerhouni, 'Data-driven Prognostic Method Based on Bayesian Approaches for Direct Remaining Useful Life Prediction,' <i>Journal of Intelligent Manufacturing</i>, vol. 27, no. 5, pp. 1037–1048, 2016, doi: 10.1007/s10845-014-0933-4.",
        "[9] F. Pedregosa et al., 'Scikit-learn: Machine Learning in Python,' <i>Journal of Machine Learning Research</i>, vol. 12, pp. 2825–2830, 2011.",
        "[10] L. Breiman, 'Random Forests,' <i>Machine Learning</i>, vol. 45, no. 1, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.",
        "[11] J. H. Friedman, 'Greedy Function Approximation: A Gradient Boosting Machine,' <i>Annals of Statistics</i>, vol. 29, no. 5, pp. 1189–1232, 2001, doi: 10.1214/aos/1013203451.",
        "[12] D. K. Frederick, J. A. DeCastro, and J. S. Litt, 'User\'s Guide for the Commercial Modular Aero-Propulsion System Simulation (C-MAPSS),' NASA Technical Memorandum, NASA/TM-2007-215026, 2007."
    ]
    for r in refs:
        story.append(Paragraph(r, ref_style))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"SUCCESS: Publication-quality PDF compiled to {pdf_path}")

if __name__ == "__main__":
    build_pdf()
