# ADIRE — Agribusiness Diagnostic & Investment Readiness Engine

**Author:** Gillian Ninsiima  
**Student Access No:** B35465 | **Reg No:** S26M19061  
**Course:** CSC8101 – Object-Oriented Programming (MSc. Data Science and Analytics)  
**Institution:** Uganda Christian University (UCU)  

---

## 1. Overview
**ADIRE** is an Object-Oriented Python software system and interactive **Plotly Dash** web dashboard designed for **Ragire Development Consult**. It automates multi-dimensional agribusiness assessments across six core operational and financial pillars to generate a standardized **Investment Readiness Index** ($0\text{–}100$), classify investment tiers, visualize performance gaps via radar charts, and export downloadable PDF executive reports.

### Six Diagnostic Pillars
1. **Financial Health (25%)** — Net profit margin, current liquidity ratio, and Debt Service Coverage Ratio (DSCR).
2. **Operational Performance (20%)** — Polymorphic enterprise productivity against regional benchmarks adjusted for post-harvest/handling losses.
3. **Market Readiness (20%)** — Formal off-take contract security and buyer channel diversification.
4. **Management Capacity (15%)** — Digital record-keeping adoption, staff training rate, and corporate governance score.
5. **Key Risks (10%)** — Climate resilience, price volatility mitigation, and biosecurity compliance.
6. **Growth & Investment Readiness (10%)** — Land/plant expansion capacity and financial audit readiness.

---

## 2. Object-Oriented Programming (OOP) Architecture
ADIRE demonstrates master's-level Python software construction by integrating all four core OOP principles alongside standard design patterns:

* **Abstraction (`src/models.py`, `src/evaluators.py`):** `AgribusinessEntity` and `BaseEvaluator` are implemented as Abstract Base Classes (`abc.ABC`) enforcing standardized evaluation contracts across all enterprise types and diagnostic modules.
* **Inheritance & Polymorphism (`src/models.py`):** `CropEnterprise`, `LivestockEnterprise`, and `ProcessingFacility` inherit shared financial and metadata attributes from `AgribusinessEntity` while overriding `evaluate_operational_efficiency()` with domain-specific agricultural engineering formulas.
* **Encapsulation (`src/models.py`, `src/engine.py`):** Sensitive diagnostic dictionaries, normalized pillar scores, and strategic weights are protected using private/protected attributes (`__pillar_scores`, `__weights`) and `@property` setters with strict boundary validation ($\sum w_i = 1.0$, $S_i \in [0, 100]$).
* **Factory Design Pattern & Exception Handling (`src/engine.py`, `src/exceptions.py`):** `AgribusinessFactory` dynamically instantiates the appropriate enterprise subclass from CSV records, backed by a custom exception hierarchy (`DataValidationError`, `InvalidWeightError`, `UnsupportedEnterpriseError`) and structured `try-except-else-finally` blocks.

---

## 3. Repository Structure

```text
adire-agribusiness-diagnostics/
├── data/
│   └── sample_agribusinesses.csv      # Benchmark Ugandan agribusiness dataset
├── src/
│   ├── __init__.py
│   ├── exceptions.py                  # Custom exception hierarchy
│   ├── models.py                      # Abstract Base Class & polymorphic subclasses
│   ├── evaluators.py                  # Single-responsibility pillar evaluators
│   ├── engine.py                      # AgribusinessFactory & ReadinessEngine
│   └── report_generator.py            # Automated advisory recommendations & FPDF2 export
├── tests/
│   └── test_adire.py                  # Automated pytest unit test suite
├── app.py                             # Interactive Plotly Dash web dashboard
├── requirements.txt                   # Project dependencies
└── README.md                          # Project documentation