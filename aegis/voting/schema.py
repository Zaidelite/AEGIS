"""Typed Pydantic vote model for AEGIS agents."""

from typing import List, Literal
from pydantic import BaseModel, Field


class Vote(BaseModel):
    """Structured vote emitted by voting engineers."""

    agent_id: str = Field(description="Unique ID of the voting engineer")
    decision: Literal["APPROVE", "REJECT", "CONDITIONAL"] = Field(
        description="Structured decision outcome"
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Agent self-reported certainty between 0.0 and 1.0",
    )
    rationale: str = Field(
        description="1-3 sentences referencing evidence raised during debate"
    )
    conditions: List[str] = Field(
        default_factory=list,
        description="Required condition statements if decision == CONDITIONAL",
    )
