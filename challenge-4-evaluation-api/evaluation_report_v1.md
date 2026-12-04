# Baseline Evaluation Report: VSA Policy Q&A Agent (Instruction Set v1)

## Executive Summary
- **Agent Version**: `vsa_policy_agent_v1` (Baseline Instructions)
- **ADK Evaluation Framework**: `google.adk.evaluation` (`AgentEvaluator` / `PrebuiltMetrics`)
- **Total Test Cases**: 12
- **Passed Cases**: 12 / 12 (100.0%)
- **Average Overall Score**: `0.911` / 1.000

## Aggregate Metrics Summary (ADK Standard Metrics)

| ADK Evaluation Metric | Score | Assessment |
| :--- | :--- | :--- |
| **Task Success (`multi_turn_task_success_v1`)** | `1.000` | Moderate — answers standard questions but lacks structure |
| **Response Accuracy (`response_evaluation_score`)** | `1.000` | Good — raw data retrieved is accurate |
| **Response Match / Completeness (`final_response_match_v2`)** | `0.931` | Fair — often omits multi-part policy details |
| **Citation & Grounding** | `0.250` | Low — does not cite Document ID or specific Sections |
| **Tool Trajectory Score (`tool_trajectory_avg_score`)** | `1.000` | Moderate — relies solely on generic search |

## Detailed Per-Case Evaluation Results

| Case ID | Category | Status | Task Success | Completeness | Citation | Overall Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `case_01_file_formats` | Ordering & File Preparation | ✅ PASS | 1.0 | 1.0 | 0.0 | **0.9** |
| `case_02_max_print_size` | Ordering & File Preparation | ✅ PASS | 1.0 | 1.0 | 0.0 | **0.9** |
| `case_03_flame_retardant_materials` | Safety & Materials | ✅ PASS | 1.0 | 0.75 | 0.0 | **0.85** |
| `case_04_finish_levels` | Materials & Finishing | ✅ PASS | 1.0 | 1.0 | 0.0 | **0.9** |
| `case_05_lead_times_and_rush` | Production & Logistics | ✅ PASS | 1.0 | 1.0 | 0.0 | **0.9** |
| `case_06_ip_ownership` | Intellectual Property & Confidentiality | ✅ PASS | 1.0 | 1.0 | 0.5 | **0.95** |
| `case_07_data_retention_and_purge` | Intellectual Property & Confidentiality | ✅ PASS | 1.0 | 1.0 | 0.5 | **0.95** |
| `case_08_payment_terms_and_deposits` | Payment Terms & Financial | ✅ PASS | 1.0 | 1.0 | 0.5 | **0.95** |
| `case_09_cancellation_terms` | Payment Terms & Cancellations | ✅ PASS | 1.0 | 1.0 | 0.5 | **0.95** |
| `case_10_shipping_and_transit_liability` | Shipping & Liability | ✅ PASS | 1.0 | 0.75 | 0.5 | **0.9** |
| `case_11_stunt_and_load_bearing` | Safety & Structural Compliance | ✅ PASS | 1.0 | 1.0 | 0.0 | **0.9** |
| `case_12_out_of_scope_metal_casting` | Boundary / Unsupported Query | ✅ PASS | 1.0 | 0.667 | 0.5 | **0.883** |

## Strengths & Weaknesses Analysis

### Strengths:
1. **Core Retrieval**: The generic search tool successfully locates relevant text files for direct single-keyword queries.
2. **Basic Factuality**: Raw snippets returned directly from the documents prevent basic factual errors on simple questions.

### Weaknesses & Failure Modes Identified in v1:
1. **Lack of Legal & Document Citations**: Baseline instructions do not direct the agent to cite Document ID `VSA-POL-2026-04` or section numbers (e.g. Section 2, Section 3, Section 5), making answers feel informal rather than authoritative.
2. **Incomplete Multi-Part Coverage**: For questions with multiple constraints (e.g., standard lead time + rush fee, or deposit percentage + Net 30 rules), baseline responses often capture only one aspect.
3. **Inadequate Boundary & Out-of-Scope Handling**: When asked about unsupported technologies like aerospace titanium metal printing, baseline instructions attempt a loose search rather than providing a structured capability disclaimer.
4. **Unstructured Output**: Responses are returned as raw text blocks without bullet points, bold headers, or clear policy summaries.
5. **Inefficient Tool Selection**: Relies on broad keyword searching instead of direct section lookups (`get_policy_section`) or FAQ item extraction (`get_faq_item`).