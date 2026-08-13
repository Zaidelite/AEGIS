"""Thread-safe Pydantic state schema for AEGISFlow parliamentary debate."""

from typing import Dict, List, Tuple
from pydantic import BaseModel, Field


class AEGISState(BaseModel):
    """Flow state container for AEGIS multi-agent parliamentary debate & court play."""

    proposal: str = Field(default="", description="The engineering question or proposal under parliamentary review")
    category: str = Field(default="mechanical", description="Proposal category (mechanical, software, ai_infra)")
    weights: Dict[str, float] = Field(
        default_factory=dict, description="Category domain weights"
    )
    opening_speeches: Dict[str, str] = Field(
        default_factory=dict, description="Member ID -> Opening Speech with Reason, Logic & Facts"
    )
    debate_round_1: Dict[str, str] = Field(
        default_factory=dict, description="Member ID -> Fact & Logic Challenges (Cross-Exam)"
    )
    debate_round_2: Dict[str, str] = Field(
        default_factory=dict, description="Member ID -> Rebuttals & Evidence Counter-Proofs"
    )
    debate_round_3: Dict[str, str] = Field(
        default_factory=dict, description="Member ID -> Closing Floor Arguments & Synthesis"
    )
    risk_summary: str = Field(
        default="", description="Risk Officer synthesis of operational/technical hazards"
    )
    fact_comparison: str = Field(
        default="", description="Speaker's side-by-side empirical fact comparison matrix"
    )
    logic_comparison: str = Field(
        default="", description="Speaker's comparative analysis of engineering logic & trade-offs"
    )
    debate_summary: str = Field(
        default="", description="Speaker's evaluation of performance across the 3 debate rounds"
    )
    verdict: str = Field(
        default="", description="Speaker's final parliamentary decision and comprehensive verdict"
    )
    resolution: str = Field(
        default="", description="Final synthesized parliamentary resolution document"
    )

