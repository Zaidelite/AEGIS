"""AEGIS CLI Entry Point: Proposal text + category -> resolution execution."""

import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import argparse
from dotenv import load_dotenv
from aegis.config.categories import validate_category
from aegis.output.minutes import generate_meeting_minutes
from aegis.output.risk_register import extract_risk_register, save_risk_register_json
from aegis.workflow.flow import AEGISFlow

load_dotenv()


def main():
    parser = argparse.ArgumentParser(
        description="AEGIS — Agentic Engineering Services and Intelligence Strategy"
    )
    parser.add_argument(
        "--proposal",
        type=str,
        required=True,
        help="Engineering proposal description to review",
    )
    parser.add_argument(
        "--category",
        type=str,
        default="mechanical",
        help="Proposal category (mechanical, software, ai_infra)",
    )
    args = parser.parse_args()

    try:
        cat = validate_category(args.category)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    print(f"\n=======================================================")
    print(f"  AEGIS Engineering Review Board")
    print(f"  Proposal: {args.proposal}")
    print(f"  Category: {cat}")
    print(f"=======================================================\n")

    flow = AEGISFlow()
    flow.state.proposal = args.proposal
    flow.state.category = cat
    resolution = flow.kickoff()

    # Generate output artifacts
    minutes = generate_meeting_minutes(
        proposal=flow.state.proposal,
        category=flow.state.category,
        opening_speeches=flow.state.opening_speeches,
        debate_round_1=flow.state.debate_round_1,
        debate_round_2=flow.state.debate_round_2,
        debate_round_3=flow.state.debate_round_3,
        risk_summary=flow.state.risk_summary,
        verdict=resolution,
    )

    with open("meeting_minutes.md", "w") as f:
        f.write(minutes)

    risk_data = extract_risk_register(
        flow.state.proposal, flow.state.category, flow.state.risk_summary
    )
    save_risk_register_json(risk_data, "risk_register.json")

    print("\n--- Parliamentary Session Execution Complete ---")
    print(f"Verdict Generated for: {flow.state.proposal}")
    print("Saved meeting_minutes.md (Official Hansard) and risk_register.json.")


if __name__ == "__main__":
    main()

