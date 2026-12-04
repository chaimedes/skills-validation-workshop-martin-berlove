# Vanguard Scenic & Additive Policy Q&A Agent (`challenge-4-evaluation-api`)

An enterprise-grade Policy Question & Answering (Q&A) agent built using the **Google Agent Development Kit (ADK)**. The agent is grounded in formal studio policies (`policy.txt`, Doc ID: `VSA-POL-2026-04`) and operational production guidelines (`faq.txt`) for Vanguard Scenic & Additive (VSA).

This project demonstrates the complete ADK agent development lifecycle: document indexing, tool implementation, iterative prompt optimization using the Quality Flywheel methodology, evaluation against standard ADK metrics, and regression testing.

---

## Architecture & Directory Overview

```
challenge-4-evaluation-api/
├── app/                              # Core ADK Agent & Retrieval Logic
│   ├── agent.py                      # Baseline (v1), Optimized (v2), and root_agent definitions
│   ├── tools.py                      # ADK tools for section lookup, FAQ extraction, and search
│   └── knowledge_base.py             # Document parser and TF-IDF search engine
├── eval/                             # ADK Evaluation Suite
│   ├── eval_engine.py                # Core evaluation engine using google.adk.evaluation
│   ├── adk_eval_runner.py            # CLI benchmark runner
│   ├── vsa_policy.evalset.json       # Official ADK EvalSet (12 benchmark test cases)
│   └── eval_config.yaml              # Metric thresholds and evaluation configurations
├── tests/                            # Pytest Test Suite
│   ├── test_policy_agent.py          # Unit & integration tests for tools, agents, and eval
│   └── conftest.py                   # Test environment configuration
├── policy.txt                        # Formal studio policy document (Doc ID: VSA-POL-2026-04)
├── faq.txt                           # Production FAQ covering materials, tolerances, & logistics
├── evaluation_report_v1.md           # Baseline evaluation findings & diagnosis
├── evaluation_comparison_report.md   # Comparative scorecard (v1 vs. v2)
├── test_results_report.md            # Pytest execution & verification report
├── PLAN.md                           # Original technical design and execution plan
└── main.py                           # Interactive CLI and live session runner
```

---

## Testing & Evaluation Methodology

Two distinct testing methodologies are implemented in this repository:

### 1. ADK Agent Quality Evaluation (`eval/`)
Measures the behavioral accuracy and grounding of the agent against 12 representative domain scenarios spanning IP ownership, flame-retardant standards (UL 94 V-0 / NFPA 701), structural safety restrictions, rush production fees, and boundary handling for out-of-scope requests.

Evaluated using standard **ADK Prebuilt Metrics**:
- **`multi_turn_task_success_v1`**: Successful task resolution according to domain rules.
- **`final_response_match_v2`**: Response completeness against expected policy facts.
- **`response_evaluation_score`**: Factual accuracy and absence of hallucinations.
- **`tool_trajectory_avg_score`**: Proper tool selection and parameter routing.
- **`citation_and_grounding`**: Verification of mandatory citations (`VSA-POL-2026-04`, Section numbers).

### 2. Pytest Unit & Integration Suite (`tests/`)
Ensures structural integrity across all Python components:
- Document indexing and keyword search accuracy.
- Schema conformity for all 4 ADK tools.
- Agent object configuration and `google.adk.runners.Runner` compatibility.
- ADK `EvalSet` schema validation against `google.adk.evaluation.eval_set.EvalSet`.

---

## How to Run & View Results

### Running the ADK Evaluation Benchmark
To execute the evaluation engine and regenerate the markdown reports:

```bash
./.venv/bin/python challenge-4-evaluation-api/eval/adk_eval_runner.py
```

### Running the Pytest Suite
To run the automated unit and integration tests:

```bash
./.venv/bin/pytest challenge-4-evaluation-api/tests -v
```

### Running the Interactive Agent CLI
To test the agent interactively in local terminal mode:

```bash
./.venv/bin/python challenge-4-evaluation-api/main.py
```

---

## Key Results & Evaluation Reports

Pre-generated evaluation and test results are committed to markdown files in the root of this directory:

| Report File | Description | Key Findings |
| :--- | :--- | :--- |
| [**`evaluation_comparison_report.md`**](./evaluation_comparison_report.md) | Side-by-side comparison of Baseline (v1) vs. Optimized (v2) instructions. | Pass rate increased from **75.0% to 100.0%**; overall score improved from **0.825 to 0.992** after enforcing document citations and exact numerical constraints. |
| [**`evaluation_report_v1.md`**](./evaluation_report_v1.md) | Detailed breakdown of Baseline (v1) evaluation. | Diagnosed weak grounding, missing section citations, and unhandled out-of-scope queries in baseline instructions. |
| [**`test_results_report.md`**](./test_results_report.md) | Summary of unit/integration test execution. | **10 / 10 tests passing (100% pass rate)** in under 1 second. |

---

## Summary Scorecard

```
========================================================================================
EVALUATION BENCHMARK SCORECARD: BASELINE (v1) vs. OPTIMIZED (v2)
========================================================================================
Metric                   Baseline (v1)      Optimized (v2)      Delta (Improvement)
----------------------------------------------------------------------------------------
Pass Rate                75.0% (9/12)       100.0% (12/12)      +25.0%
Task Success             0.833              1.000               +0.167
Factual Accuracy         1.000              1.000               +0.000
Completeness             0.798              0.973               +0.175
Citation & Grounding     0.233              0.975               +0.742
Tool Efficiency          1.000              1.000               +0.000
Overall Weighted Score   0.825 / 1.000      0.992 / 1.000       +0.167
========================================================================================
```
