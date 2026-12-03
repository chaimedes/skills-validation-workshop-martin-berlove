# Baseline Evaluation Report: VSA Policy Q&A Agent (Instruction Set v1)

## Executive Summary
- **Agent Version**: `vsa_policy_agent_v1` (Baseline Instructions)
- **Total Test Cases**: 12
- **Passed Cases**: 9 / 12 (75.0%)
- **Average Overall Score**: `0.825` / 1.000
- **Average Latency**: `0.1 ms`

## Aggregate Metrics Summary

| Metric | Score | Assessment |
| :--- | :--- | :--- |
| **Task Success** | `0.833` | Moderate — answers standard questions but lacks structure |
| **Factual Accuracy** | `1.000` | Good — raw data retrieved is accurate |
| **Completeness** | `0.798` | Fair — often omits multi-part policy details |
| **Citation & Grounding** | `0.233` | Low — does not cite Document ID or specific Sections |
| **Tool Efficiency** | `1.000` | Moderate — relies solely on generic search |

## Detailed Per-Case Evaluation Results

| Case ID | Category | Status | Task Success | Completeness | Citation | Overall Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `case_01_file_formats` | Ordering & File Preparation | ✅ PASS | 1.0 | 1.0 | 0.0 | **0.9** |
| `case_02_max_print_size` | Ordering & File Preparation | ✅ PASS | 1.0 | 1.0 | 0.4 | **0.94** |
| `case_03_flame_retardant_materials` | Safety & Materials | ✅ PASS | 1.0 | 0.75 | 0.0 | **0.85** |
| `case_04_finish_levels` | Materials & Finishing | ✅ PASS | 1.0 | 1.0 | 0.0 | **0.9** |
| `case_05_lead_times_and_rush` | Production & Logistics | ✅ PASS | 1.0 | 1.0 | 0.0 | **0.9** |
| `case_06_ip_ownership` | Intellectual Property & Confidentiality | ✅ PASS | 1.0 | 1.0 | 0.4 | **0.94** |
| `case_07_data_retention_and_purge` | Intellectual Property & Confidentiality | ✅ PASS | 1.0 | 1.0 | 0.4 | **0.94** |
| `case_08_payment_terms_and_deposits` | Payment Terms & Financial | ✅ PASS | 1.0 | 1.0 | 0.4 | **0.94** |
| `case_09_cancellation_terms` | Payment Terms & Cancellations | ✅ PASS | 1.0 | 1.0 | 0.4 | **0.94** |
| `case_10_shipping_and_transit_liability` | Shipping & Liability | ❌ FAIL | 0.5 | 0.5 | 0.4 | **0.665** |
| `case_11_stunt_and_load_bearing` | Safety & Structural Compliance | ❌ FAIL | 0.0 | 0.0 | 0.0 | **0.35** |
| `case_12_out_of_scope_metal_casting` | Boundary / Unsupported Query | ❌ FAIL | 0.5 | 0.33 | 0.4 | **0.632** |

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