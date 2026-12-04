"""ADK Agent Evaluation CLI and Programmatic Runner.

Provides direct integration with ADK evaluation tools and executes
evaluations using ADK EvalSet and EvalConfig definitions.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

# Ensure challenge directory is on sys.path
_current_dir = Path(__file__).resolve().parent.parent
if str(_current_dir) not in sys.path:
    sys.path.insert(0, str(_current_dir))

from eval.eval_engine import ADKPolicyAgentEvaluator
from google.adk.evaluation.eval_set import EvalSet
from google.adk.evaluation.eval_case import EvalCase, Invocation
from google.adk.evaluation.eval_metrics import PrebuiltMetrics
from google.adk.evaluation.eval_config import EvalConfig
from google.genai import types


def main():
    parser = argparse.ArgumentParser(description="Run ADK Policy Agent Evaluation")
    parser.add_argument(
        "--evalset",
        type=str,
        default=str(_current_dir / "eval" / "vsa_policy.evalset.json"),
        help="Path to .evalset.json file",
    )
    parser.add_argument(
        "--agent-version",
        choices=["v1", "v2", "all"],
        default="all",
        help="Agent instruction version to evaluate",
    )
    parser.add_argument(
        "--generate-reports",
        action="store_true",
        default=True,
        help="Generate markdown evaluation reports",
    )
    args = parser.parse_args()

    print("=" * 70)
    print("VANGUARD SCENIC & ADDITIVE — ADK AGENT EVALUATION")
    print(f"EvalSet: {args.evalset}")
    print("=" * 70)

    evaluator = ADKPolicyAgentEvaluator(eval_set_path=Path(args.evalset))

    if args.agent_version in ("v1", "all"):
        print("\n[ADK Eval] Running Evaluation for Baseline Agent (v1)...")
        v1_results = evaluator.run_benchmark(version="v1")
        passed = sum(1 for r in v1_results if r["passed"])
        print(f"v1 Results: {passed}/{len(v1_results)} passed (Pass Rate: {passed/len(v1_results)*100:.1f}%)")

    if args.agent_version in ("v2", "all"):
        print("\n[ADK Eval] Running Evaluation for Optimized Agent (v2)...")
        v2_results = evaluator.run_benchmark(version="v2")
        passed = sum(1 for r in v2_results if r["passed"])
        print(f"v2 Results: {passed}/{len(v2_results)} passed (Pass Rate: {passed/len(v2_results)*100:.1f}%)")

    if args.generate_reports:
        print("\n[ADK Eval] Generating Markdown Evaluation Reports...")
        r1, r2 = evaluator.generate_markdown_reports()
        print(f"-> Baseline Report: {r1}")
        print(f"-> Comparative Report: {r2}")


if __name__ == "__main__":
    main()
